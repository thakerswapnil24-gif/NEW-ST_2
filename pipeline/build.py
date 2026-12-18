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

from . import audio, finance, qa, script, thumbnail, upload_pack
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
    cues = cap.build_cues(al["captions"], tuple(f["caption_box"]), f["caption_size"])
    (out / f"{ep.slug}.srt").write_text(cap.to_srt(cues), encoding="utf-8")

    # 6. music
    music_dir = ROOT / os.getenv("MUSIC_DIR", "music")
    track = audio.pick_track(music_dir, ep.meta.get("music_mood", "calm"), ep.slug, recent_tracks(folder))
    mix = out / "audio_mix.m4a"
    log["music"] = audio.mix(clean, track, words, total, mix)

    # 4. visuals
    ret_keys, label = assumption_rules(model)
    manifest, assumption = scene_manifest(ep.meta, facts, brand, model, ret_keys, label)
    video = out / f"{ep.slug}.mp4"
    render_video(ep, facts, brand, tl, cues, assumption, mix, video, work, workers)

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
