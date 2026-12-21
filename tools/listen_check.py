"""Listen check: voice every line of a dialogue episode with its real voice settings,
transcribe each clip back with Whisper (no script prompt, so it cannot just echo the
script), and list the words that were not heard as written.

Each clip is transcribed twice: Hindi mode (Hindi words; output may be Devanagari or Roman)
and English mode (English words). A word passes if either transcript contains it, compared
with hinglish.fold, which ignores spelling differences (woh/wo, Devanagari/Roman).

A word Whisper mishears is a word a viewer may mishear too. It is evidence, not proof:
Whisper also errs, so listen to the flagged lines. Priya's lines use her test voice.

    python3 tools/listen_check.py [--json out.json] episodes/<folder> [more folders...]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from pipeline import delivery, dialogue, hinglish, script  # noqa: E402
from pipeline.script import norm  # noqa: E402

_MODEL = None


def hear(wav: Path, lang: str) -> list[str]:
    global _MODEL
    if _MODEL is None:
        from faster_whisper import WhisperModel
        _MODEL = WhisperModel("small", device="cpu", compute_type="int8")
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    segs, _ = _MODEL.transcribe(np.frombuffer(pcm, dtype=np.float32), language=lang, beam_size=5)
    return [w for s in segs for w in s.text.split()]


def words(ws) -> list[str]:
    return [p for w in ws for p in re.split(r"[-_\s]+", w) if norm(p)]


def keys(ws, key) -> set[str]:
    """Folded words, plus each pair joined (Whisper sometimes writes two words as one)."""
    k = [key(norm(w)) for w in words(ws)]
    return set(k) | {a + b for a, b in zip(k, k[1:])}


def check(folder: str, report: list) -> int:
    ep = script.load(folder)
    chars = ep.series["characters"]
    key = hinglish.fold if hinglish.is_hinglish(ep.series) else (lambda w: w)
    bad = 0
    print(f"\n# {ep.slug}")
    with tempfile.TemporaryDirectory() as td:
        for l in ep.lines:
            c = chars[l["speaker"]]
            v = c["test_voice"] if c["voice"] == "me" else c["voice"]
            wav = Path(td) / f"{l['idx']}.wav"
            dialogue.synth_line(l["text"], v, wav, ep.series, delivery.mood(l.get("tags"), c))
            hi, en = hear(wav, "hi"), hear(wav, "en")
            got = keys(hi, key) | keys(en, key)
            got |= {g[:-1] for g in got if g.endswith("s")}           # minutes / minute
            lex = hinglish.lexicon(ep.series)
            ws = words(l["text"].split())

            def heard(i):
                w = norm(ws[i]).replace("'", "")
                alts = {key(w), key(lex.get(w, "")), key(hinglish.EN_IN.get(w, ""))} - {""}
                pairs = ([key(w + norm(ws[i + 1]))] if i + 1 < len(ws) else []) + \
                        ([key(norm(ws[i - 1]) + w)] if i else [])     # "ho gayi" heard as "hogai"
                return bool(alts & got) or any(p in got for p in pairs)
            missed = [ws[i] for i in range(len(ws)) if not heard(i)]
            bad += bool(missed)
            print(f"{'CHK' if missed else 'ok '} {c['label']:6} {l['text']}")
            if missed:
                print(f"       hi: {' '.join(hi)}\n       en: {' '.join(en)}\n       not heard: {', '.join(missed)}")
            report.append({"episode": ep.slug, "line": l["idx"], "speaker": c["label"], "text": l["text"],
                           "tts": dialogue.say(l["text"], ep.series), "hi": " ".join(hi), "en": " ".join(en),
                           "missed": missed})
    return bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--json")
    a = ap.parse_args()
    rep: list = []
    total = sum(check(f, rep) for f in a.folders)
    if a.json:
        Path(a.json).write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    print(f"\n{total} line(s) to listen to, {sum(len(r['missed']) for r in rep)} word(s)")
