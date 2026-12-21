"""Build one episode end to end: audio -> transcript -> timing -> visuals -> captions
-> music -> render -> thumbnails -> QA -> upload pack. Raw recordings are only read."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from pathlib import Path

import yaml

from . import audio, dialogue, finance, qa, script, sfx, thumbnail, upload_pack
from . import captions as cap
from .draw import set_brand
from .render import render_video, scene_manifest
from .transcribe import align, transcribe

ROOT = Path(__file__).resolve().parent.parent


def load_env():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def load_all(folder: Path):
    brand = yaml.safe_load((ROOT / "brand.yaml").read_text())
    set_brand(brand)
    ep = script.load(folder)
    facts = finance.compute(ep.meta["facts"])
    return ep, facts, brand, ep.meta["facts"]["model"]


def assumption_rules(model: str):
    return finance.RETURN_DEPENDENT.get(model, set()), finance.ASSUMPTION_LABEL.get(model, "")


def timeline_from(ep, starts: dict, total: float, fps: int) -> list[dict]:
    t = []
    prev = -1.0
    for i, sid in enumerate(ep.scenes):
        s = 0.0 if i == 0 else starts.get(sid)
        if s is None or s <= prev:          # skipped scene: QA fails it; keep frames ordered
            s = prev + 0.5
        t.append({"id": sid, "start": s})
        prev = s
    for i, sc in enumerate(t):
        sc["end"] = t[i + 1]["start"] if i + 1 < len(t) else total
        sc["f0"] = int(round(sc["start"] * fps))
        sc["f1"] = int(round(sc["end"] * fps))
    return t


def recent_tracks(ep_folder: Path, n: int = 6) -> set[str]:
    used = []
    for d in sorted(ep_folder.parent.iterdir()):
        bj = d / "out" / "build.json"
        if d != ep_folder and bj.exists() and d.name < ep_folder.name:
            used.append(json.loads(bj.read_text()).get("music", {}).get("track"))
    return {u for u in used[-n:] if u}


def is_test_voice(path: Path) -> bool:
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags=comment",
                        "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True)
    return "synthetic-test-voice" in p.stdout


def _dialogue_audio(ep, out: Path, work: Path, f: dict, fps: int):
    """Multi-character episode: assemble the track, then time words, scenes and lines."""
    asm = dialogue.assemble(ep, work)
    log = {"episode": ep.slug, "raw_voice": asm["recording"], "test_voice": asm["test_voice"],
           "spans": asm["spans"]}
    clean = out / "voice_clean.wav"
    audio.normalize(asm["track"], clean)          # no pause trimming: comic timing stays
    total = asm["total"]
    words = transcribe(clean, out / "transcript.json", dialogue.whisper_prompt(ep), dialogue.whisper_lang(ep))
    cap_words = dialogue.caption_words(ep, asm["spans"], words)
    my = asm["my_alignment"] or {}
    sentences = list(my.get("sentences", []))
    for l, sp in zip(ep.lines, asm["spans"]):
        if sp["start"] is None:
            sentences.append({"text": l["text"], "scene": l["scene"], "line": l["idx"],
                              "match": 0.0, "status": "skipped"})
    starts = {}
    for l, sp in zip(ep.lines, asm["spans"]):
        if sp["start"] is not None and l["scene"] not in starts:
            starts[l["scene"]] = max(0.0, sp["start"] - 0.3)
    al = {"sentences": sentences, "scene_starts": {s: starts.get(s) for s in ep.scenes},
          "extras": my.get("extras", []), "substitutions": my.get("substitutions", []),
          "captions": cap_words}
    (out / "alignment.json").write_text(json.dumps(al, indent=1, ensure_ascii=False))
    tl = timeline_from(ep, al["scene_starts"], total, fps)
    cues = cap.build_cues(cap_words, tuple(f["caption_box"]), f["caption_size"])
    by_line = {}
    for w in cap_words:
        by_line.setdefault(w["line"], []).append(w)
    lines = [{**l, "start": sp["start"], "end": sp["end"], "words": by_line.get(l["idx"], [])}
             for l, sp in zip(ep.lines, asm["spans"]) if sp["start"] is not None]
    ov = dict(ep.series.get("overlay", {}), **(ep.meta.get("overlay") or {}))
    extras = {sc["id"]: {"lines": lines, "characters": ep.series["characters"],
                         "caption_box": f["caption_box"], "scene_start": sc["start"],
                         "scene_end": sc["end"], "overlay": ov, "tag": ep.series.get("tag", ""),
                         "disclaimer": ep.series.get("disclaimer_on_screen", "")} for sc in tl}
    return clean, total, words, al, cues, cap_words, tl, extras, log


def sfx_cues(ep, facts, brand, extras) -> list[dict]:
    """Sound cues from every full-screen (toon) scene, using the layouts' own shot plans."""
    from .layouts import REGISTRY
    fmt_name = ep.meta["format"]
    box = tuple(brand["formats"][fmt_name]["visual_box"])
    cues = []
    for sid, cfg in ep.meta["scenes"].items():
        cls = REGISTRY[cfg["layout"]]
        if not getattr(cls, "full_bleed", False) or sid not in extras:
            continue
        lay = cls(sid, cfg, facts, box, fmt_name, extras[sid])
        cues += lay.plan.get("sfx", [])
        if lay.stamp:
            ex = extras[sid]
            t = ex["scene_start"] + (0.05 if not cfg.get("end") else max(0.0, ex["scene_end"] - ex["scene_start"] - 2.6))
            cues.append({"t": t, "kind": "pop"})
    return cues


def build(folder: str | Path, workers: int = 4) -> dict:
    load_env()
    t0 = time.time()
    folder = Path(folder).resolve()
    ep, facts, brand, model = load_all(folder)
    out = ep.out
    work = out / "work"
    work.mkdir(parents=True, exist_ok=True)
    fmt_name = ep.meta["format"]
    fps = brand["fps"]
    f = brand["formats"][fmt_name]

    if ep.is_dialogue:
        clean, total, words, al, cues, cap_words, tl, extras, log = _dialogue_audio(ep, out, work, f, fps)
    else:
        raw = ep.voice_file()
        if raw is None:
            raise FileNotFoundError(f"{folder}: no voice.m4a / voice.wav yet")
        log = {"episode": ep.slug, "raw_voice": raw.name, "test_voice": is_test_voice(raw)}

        # 1. audio clean-up (raw file is only read)
        clean = out / "voice_clean.wav"
        audio.clean_voice(raw, clean)
        voice_dur = audio.duration(clean)
        total = round(voice_dur + 0.5, 3)

        # 2. transcription + alignment
        words = transcribe(clean, out / "transcript.json")
        al = align(ep, words)
        (out / "alignment.json").write_text(json.dumps(al, indent=1, ensure_ascii=False))

        # 3. scene timing
        tl = timeline_from(ep, al["scene_starts"], total, fps)

        # 5. captions
        cap_words = al["captions"]
        cues = cap.build_cues(cap_words, tuple(f["caption_box"]), f["caption_size"])
        extras = None
    (out / f"{ep.slug}.srt").write_text(cap.to_srt(cues), encoding="utf-8")

    # 5b. comedy sound effects, timed by the same director that cuts the picture
    if extras:
        cues_sfx = sfx_cues(ep, facts, brand, extras)
        if cues_sfx:
            with_fx = work / "voice_sfx.wav"
            sfx.overlay(clean, sfx.track(cues_sfx, total, work / "sfx.wav"), with_fx)
            clean = with_fx
            log["sfx"] = sorted({c["kind"] for c in cues_sfx})

    # 6. music
    music_dir = ROOT / os.getenv("MUSIC_DIR", "music")
    track = audio.pick_track(music_dir, ep.meta.get("music_mood", "calm"), ep.slug, recent_tracks(folder))
    mix = out / "audio_mix.m4a"
    log["music"] = audio.mix(clean, track, cap_words, total, mix)

    # 4. visuals
    ret_keys, label = assumption_rules(model)
    manifest, assumption = scene_manifest(ep.meta, facts, brand, model, ret_keys, label, extras)
    video = out / f"{ep.slug}.mp4"
    render_video(ep, facts, brand, tl, cues, assumption, mix, video, work, workers, extras)

    # 8. thumbnails
    thumbs = thumbnail.make(ep, facts, brand, out)
    manifest += thumbs["manifest"]
    (out / "onscreen.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))

    # 9. QA, 10. upload pack
    channel = yaml.safe_load((ROOT / "channel.yaml").read_text())
    pack = upload_pack.compose(ep, facts, channel, tl)
    report = qa.run(ep, facts, model, manifest, al, cues, video, brand, log, tl, pack)
    upload_pack.write(ep, pack, report, out)
    log.update(status=report["status"], seconds=round(time.time() - t0, 1),
               video=video.name, timeline=tl)
    (out / "build.json").write_text(json.dumps(log, indent=1, ensure_ascii=False))
    shutil.rmtree(work, ignore_errors=True)
    return log
