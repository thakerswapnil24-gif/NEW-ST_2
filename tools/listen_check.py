"""Listen check: voice every line of a dialogue episode, transcribe each clip back with
Whisper, and list the words that were not heard as written.

A word Whisper mishears is a word a viewer may mishear too. It is evidence, not proof:
Whisper also errs, so listen to the flagged lines. Priya's lines use her test voice.

    python3 tools/listen_check.py episodes/2027-01-03-month-end-close-1 [more folders...]
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from pipeline import dialogue, hinglish, script  # noqa: E402
from pipeline.script import norm  # noqa: E402

_MODEL = None


def hear(wav: Path, lang: str, prompt: str) -> list[str]:
    global _MODEL
    if _MODEL is None:
        from faster_whisper import WhisperModel
        _MODEL = WhisperModel("small", device="cpu", compute_type="int8")
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    segs, _ = _MODEL.transcribe(np.frombuffer(pcm, dtype=np.float32), language=lang, beam_size=5,
                                initial_prompt=prompt, word_timestamps=True)
    return [w.word.strip() for s in segs for w in (s.words or [])]


def check(folder: str) -> int:
    ep = script.load(folder)
    chars = ep.series["characters"]
    key = hinglish.fold if hinglish.is_hinglish(ep.series) else (lambda w: w)
    prompt, lang = dialogue.whisper_prompt(ep), dialogue.whisper_lang(ep)
    bad = 0
    print(f"\n# {ep.slug}")
    with tempfile.TemporaryDirectory() as td:
        for l in ep.lines:
            c = chars[l["speaker"]]
            v = c["test_voice"] if c["voice"] == "me" else c["voice"]
            wav = Path(td) / f"{l['idx']}.wav"
            dialogue.synth_line(l["text"], v, wav, ep.series)
            heard = hear(wav, "en" if l["speaker"] == "sheet" else lang, prompt)
            split = lambda ws: [p for w in ws for p in re.split(r"[-_\s]+", w) if norm(p)]
            want = split(l["text"].split())
            got = {key(norm(w)) for w in split(heard)}
            missed = [w for w in want if key(norm(w)) not in got]
            mark = "ok " if not missed else "CHK"
            bad += bool(missed)
            print(f"{mark} {c['label']:6} {l['text']}")
            if missed:
                print(f"       heard: {' '.join(heard)}\n       not heard as written: {', '.join(missed)}")
    return bad


if __name__ == "__main__":
    total = sum(check(f) for f in sys.argv[1:])
    print(f"\n{total} line(s) to listen to")
