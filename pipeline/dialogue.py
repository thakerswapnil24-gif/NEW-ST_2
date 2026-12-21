"""Dialogue episodes: build one voice track from several characters.

* Characters with `voice: me` come from your recording. voice.m4a holds only
  those lines, in script order; they are found by transcribing and aligning it.
* Other characters are read by local TTS (Kokoro, Indian accent; or Piper) with their own pitch and pace,
  and each line is said in its mood (pipeline/delivery.py): speed, pitch, pitch range and energy.
* Clips are levelled, then joined with conversational gaps and [beat] pauses.
Returns each line's exact start/end in the assembled track.
"""
from __future__ import annotations

import dataclasses
import re
import subprocess
from pathlib import Path

from . import audio, delivery, hinglish, tts
from .transcribe import align, transcribe

LEAD_IN = 0.7       # title card on screen before the first line
GAP = 0.4           # between lines
QUICK_GAP = 0.3     # a comeback to a question or an exclamation
SAME_GAP = 0.25     # the same speaker carrying on
SCENE_GAP = 0.35    # extra at a scene change
TAIL = 1.4          # end card hold after the last line


def say(text: str, series: dict) -> str:
    for k, v in (series.get("pronounce") or {}).items():
        text = re.sub(re.escape(k), v, text, flags=re.I)
    text = tts.speakable(text)
    if hinglish.is_hinglish(series):
        text = hinglish.to_tts(text, hinglish.lexicon(series))
    return text


def _ff(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def synth_line(text: str, v: dict, out: Path, series: dict, mood: str = "neutral") -> dict:
    """Voice one line in its mood; returns the delivery settings used (gain goes to level())."""
    d = delivery.settings(v, mood)
    raw = out.with_suffix(".raw.wav")
    shaped = out.with_suffix(".shaped.wav")
    tts.raw_synth(say(text, series), v["model"], raw, d["pace"])
    delivery.shape(raw, shaped, d["pitch"], d["range"], d["formant"])
    _ff("-i", str(shaped), "-af", "aresample=48000", "-ac", "1", str(out))
    raw.unlink()
    shaped.unlink()
    return d


def gap_before(prev: dict | None, line: dict) -> float:
    """Turn-taking: people answer a question or an exclamation quickly, and a speaker who
    carries on pauses less than one who hands over."""
    if prev is None:
        return 0.0
    if prev["speaker"] == line["speaker"]:
        return SAME_GAP
    return QUICK_GAP if prev["text"].rstrip().endswith(("?", "!")) else GAP


def level(src: Path, dst: Path, target_mean_db: float = -21.0, gain: float = 0.0) -> None:
    """Even out loudness between clips (mean RMS), with gentle clean-up."""
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    mean = float(re.search(r"mean_volume:\s*(-?[\d.]+) dB", p.stderr).group(1))
    _ff("-i", str(src), "-af", f"highpass=f=80,volume={target_mean_db + gain - mean:.2f}dB", "-ar", "48000",
        "-ac", "1", str(dst))


def whisper_prompt(ep) -> str:
    """Prime the transcriber with the series' names and Hindi phrases.

    Hinglish: the episode's Hindi words in Roman script, which steers Whisper to write
    Roman Hinglish. Only vocabulary, not the lines, so it is not handed the answer."""
    names = [c["label"].title() for c in ep.series["characters"].values() if c.get("label") != "SHEET"]
    if hinglish.is_hinglish(ep.series):
        lex = hinglish.lexicon(ep.series)
        words = dict.fromkeys(w.lower() for l in ep.lines for w in hinglish.hindi_words(l["text"], lex))
        return "Hinglish office comedy. " + ", ".join(names) + ". " + " ".join(list(words)[:90]) + "."
    return ", ".join(list(ep.series.get("pronounce", {})) + names) + "."


def whisper_lang(ep) -> str:
    return "hi" if hinglish.is_hinglish(ep.series) else "en"


def speech_bounds(wav: Path, s: float, e: float, frag: float = 0.3) -> tuple[float, float]:
    """Tighten [s, e] to this line's speech. Whisper's word times stretch across pauses, so a
    cut can begin with the tail of the previous line, then silence, then the line itself
    (or end with the start of the next). Short speech fragments cut off by silence at either
    end are dropped; pauses inside the line are kept."""
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af",
                        f"atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,silencedetect=n=-40dB:d=0.25",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", p)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", p)]
    dur = e - s
    sil = [(max(0.0, a), ends[k] if k < len(ends) else dur) for k, a in enumerate(starts)]
    speech, t = [], 0.0
    for a, b in sil:
        if a > t:
            speech.append([t, a])
        t = b
    if t < dur:
        speech.append([t, dur])
    while len(speech) > 1 and speech[0][1] - speech[0][0] < frag:
        speech.pop(0)
    while len(speech) > 1 and speech[-1][1] - speech[-1][0] < frag:
        speech.pop()
    if not speech:
        return s, e
    return s + max(0.0, speech[0][0] - 0.05), s + min(dur, speech[-1][1] + 0.1)


def my_lines(ep) -> list[dict]:
    chars = ep.series["characters"]
    return [l for l in ep.lines if chars[l["speaker"]]["voice"] == "me"]


def cut_my_lines(ep, recording: Path, work: Path) -> tuple[dict[int, Path], dict]:
    """Find each of your lines in the recording; returns clips and the alignment report."""
    clean = work / "my_voice_clean.wav"
    audio.run(["ffmpeg", "-hide_banner", "-y", "-i", str(recording), "-af",
               "aresample=48000,aformat=channel_layouts=mono,highpass=f=80,afftdn=nr=12:nf=-45:tn=1,"
               "deesser=i=0.4,acompressor=threshold=-20dB:ratio=3:attack=10:release=150:makeup=2",
               str(clean)])
    mine = {l["idx"] for l in my_lines(ep)}
    toks = [t for t in ep.tokens if t.line in mine]
    sub = dataclasses.replace(ep, tokens=toks)
    words = transcribe(clean, ep.out / "my_transcript.json", whisper_prompt(ep), whisper_lang(ep))
    al = align(sub, words)
    clips = {}
    for li in sorted(mine):
        times = [tt for t, tt in zip(toks, al["token_times"]) if t.line == li and tt]
        if not times:
            continue
        s = max(0.0, min(a for a, _ in times) - 0.08)
        e = max(b for _, b in times) + 0.15
        s, e = speech_bounds(clean, s, e)
        clip = work / f"line_{li:03d}.wav"
        # word timings can run into the pause after a line: trim silence at both ends
        trim = "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.05"
        _ff("-i", str(clean), "-af", f"atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,{trim},areverse,{trim},areverse",
            str(clip))
        clips[li] = clip
    # only your lines count for skipped/changed checks
    al["sentences"] = [s for s in al["sentences"] if s.get("line") in mine]
    return clips, al


def assemble(ep, work: Path) -> dict:
    series = ep.series
    chars = series["characters"]
    recording = ep.voice_file()
    my_clips, my_al, test_voice = {}, None, False
    if my_lines(ep):
        if recording is not None:
            my_clips, my_al = cut_my_lines(ep, recording, work)
            from .build import is_test_voice
            test_voice = is_test_voice(recording)
        else:
            test_voice = True    # no recording yet: read your lines with the test voice
    clips = []
    for l in ep.lines:
        c = chars[l["speaker"]]
        raw = work / f"line_{l['idx']:03d}.tts.wav"
        m = delivery.mood(l.get("tags"), c)
        gain = 0.0
        if c["voice"] == "me":
            if l["idx"] in my_clips:
                raw = my_clips[l["idx"]]
            elif recording is None:
                gain = synth_line(l["text"], c["test_voice"], raw, series, m)["gain"]
            else:
                clips.append(None)      # missing from your recording: QA fails it
                continue
        else:
            gain = synth_line(l["text"], c["voice"], raw, series, m)["gain"]
        lv = work / f"line_{l['idx']:03d}.lvl.wav"
        level(raw, lv, gain=gain)
        clips.append(lv)

    # place clips on a timeline
    spans, t, inputs, chain = [], LEAD_IN, [], []
    prev_scene, prev = None, None
    for l, clip in zip(ep.lines, clips):
        if prev_scene and l["scene"] != prev_scene:
            t += SCENE_GAP
        prev_scene = l["scene"]
        t += gap_before(prev, l)
        prev = l
        if clip is None:
            spans.append({"line": l["idx"], "start": None, "end": None})
            continue
        d = audio.duration(clip)
        spans.append({"line": l["idx"], "start": round(t, 3), "end": round(t + d, 3)})
        inputs += ["-i", str(clip)]
        chain.append(f"[{len(inputs)//2 - 1}:a]adelay={int(t * 1000)}:all=1[a{len(chain)}]")
        t += d + l["pause_after"]
    total = round(t + TAIL, 3)
    track = work / "dialogue.wav"
    fc = ";".join(chain) + ";" + "".join(f"[a{k}]" for k in range(len(chain))) + \
        f"amix=inputs={len(chain)}:duration=longest:normalize=0,apad=whole_dur={total}[out]"
    _ff(*inputs, "-filter_complex", fc, "-map", "[out]", "-t", f"{total}", "-ar", "48000", "-ac", "1",
        str(track))
    return {"track": track, "spans": spans, "total": total, "my_alignment": my_al,
            "test_voice": test_voice, "recording": recording.name if recording else None}


def caption_words(ep, spans: list[dict], words: list[dict]) -> list[dict]:
    """Script words with times: from the transcript where it matched, otherwise spread
    evenly across the line (AI lines are read exactly as written)."""
    full = align(ep, words)
    out = []
    for l, sp in zip(ep.lines, spans):
        if sp["start"] is None:
            continue
        idx = [i for i, t in enumerate(ep.tokens) if t.line == l["idx"]]
        n = len(idx)
        dur = sp["end"] - sp["start"]
        for k, i in enumerate(idx):
            tt = full["token_times"][i]
            if tt and sp["start"] - 0.2 <= tt[0] <= sp["end"] + 0.2:
                s, e = tt
            else:
                s = sp["start"] + dur * k / n
                e = sp["start"] + dur * (k + 1) / n
            out.append({"text": ep.tokens[i].text, "start": round(s, 3), "end": round(e, 3),
                        "verified": True, "scene": l["scene"], "line": l["idx"], "speaker": l["speaker"]})
    # keep words monotonic inside each line
    for a, b in zip(out, out[1:]):
        if b["line"] == a["line"] and b["start"] < a["end"]:
            b["start"] = a["end"]
            b["end"] = max(b["end"], b["start"] + 0.05)
    return out
