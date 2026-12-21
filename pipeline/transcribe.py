"""Local transcription (faster-whisper, word timings) and alignment to the script."""
from __future__ import annotations

import json
import os
import re
import subprocess
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np

from . import hinglish
from .script import Episode, norm


def merge_split_numbers(words: list[dict]) -> list[dict]:
    """Whisper often splits '13.9' into '13' + '.9' and '1%' into '1' + '%'. Re-join them."""
    out: list[dict] = []
    for w in words:
        t = w["word"]
        if out and re.match(r"^([.,]\d|%)", t) and re.search(r"\d$", out[-1]["word"]):
            prev = out[-1]
            out[-1] = {**prev, "word": prev["word"] + t, "end": w["end"],
                       "prob": min(prev.get("prob", 1), w.get("prob", 1))}
        else:
            out.append(dict(w))
    return out


def transcribe(audio: Path, cache: Path, prompt: str = "", language: str = "en") -> list[dict]:
    """Word list [{word, start, end, prob}]; cached next to the outputs (per language and prompt).

    Hinglish is transcribed as language "hi" with a Roman-script Hinglish prompt, which
    makes Whisper write Roman Hinglish rather than Devanagari (tested 21 Dec 2026, small).
    """
    key = f"{language}|{prompt}"
    if cache.exists() and cache.stat().st_mtime > audio.stat().st_mtime:
        cached = json.loads(cache.read_text())
        if isinstance(cached, dict) and cached.get("key") == key:
            return merge_split_numbers(cached["words"])
    from faster_whisper import WhisperModel

    model = WhisperModel(os.getenv("WHISPER_MODEL", "small"),
                         device=os.getenv("WHISPER_DEVICE", "cpu"),
                         compute_type=os.getenv("WHISPER_COMPUTE_TYPE", "int8"))
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio), "-f", "f32le", "-ac", "1",
                          "-ar", "16000", "-"], capture_output=True, check=True).stdout
    segments, _info = model.transcribe(np.frombuffer(pcm, dtype=np.float32), language=language, word_timestamps=True,
                                       vad_filter=False, beam_size=5,
                                       initial_prompt=prompt or "Rupees, lakh, crore, SIP, compounding.")
    words = [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3),
              "prob": round(w.probability, 3)}
             for seg in segments for w in (seg.words or [])]
    cache.write_text(json.dumps({"key": key, "words": words}, indent=1, ensure_ascii=False))
    return merge_split_numbers(words)


def align(ep: Episode, words: list[dict]) -> dict:
    """Match script tokens to spoken words.

    Returns caption words (script spelling where matched, spoken word where the
    reader changed something), per-sentence status and scene start times.
    """
    key = hinglish.fold if hinglish.is_hinglish(ep.series) else (lambda w: w)
    s_idx = [i for i, t in enumerate(ep.tokens) if t.norm]
    w_idx = [j for j, w in enumerate(words) if norm(w["word"])]
    a = [key(ep.tokens[i].norm) for i in s_idx]
    b = [key(norm(words[j]["word"])) for j in w_idx]
    sm = SequenceMatcher(None, a, b, autojunk=False)

    tok_time: dict[int, tuple[float, float]] = {}
    tok_state: dict[int, str] = {}
    captions: list[dict] = []
    extras: list[str] = []
    subs: list[dict] = []

    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                si, wj = s_idx[i1 + k], w_idx[j1 + k]
                w = words[wj]
                tok_time[si] = (w["start"], w["end"])
                tok_state[si] = "ok"
                captions.append({"text": ep.tokens[si].text, "start": w["start"], "end": w["end"],
                                 "verified": True, "scene": ep.tokens[si].scene})
        else:
            spoken = [words[w_idx[j]] for j in range(j1, j2)]
            for k in range(i1, i2):
                si = s_idx[k]
                tok_state[si] = "changed" if spoken else "skipped"
                if spoken:   # give replaced script words the spoken time span
                    w = spoken[min(len(spoken) - 1, (k - i1) * len(spoken) // max(1, i2 - i1))]
                    tok_time[si] = (w["start"], w["end"])
            scene = ep.tokens[s_idx[i1]].scene if i1 < i2 else None
            if op == "replace" and i2 - i1 == j2 - j1 <= 2:
                # Short like-for-like swap: usually a mishearing. Caption the approved
                # script word; QA lists it so you can check the recording.
                for k in range(i2 - i1):
                    si, w = s_idx[i1 + k], spoken[k]
                    subs.append({"script": ep.tokens[si].text, "heard": w["word"], "at": w["start"]})
                    captions.append({"text": ep.tokens[si].text, "start": w["start"], "end": w["end"],
                                     "verified": True, "scene": ep.tokens[si].scene, "substituted": True})
                continue
            for w in spoken:
                captions.append({"text": w["word"], "start": w["start"], "end": w["end"],
                                 "verified": False, "scene": scene})
            if op == "insert":
                extras.append(" ".join(w["word"] for w in spoken))

    # Attach scene to unverified insertions from the surrounding words.
    last = ep.scenes[0]
    for c in captions:
        c["scene"] = c["scene"] or last
        last = c["scene"]
    captions.sort(key=lambda c: c["start"])

    sentences = []
    for n, s in enumerate(ep.sentences):
        toks = [i for i in s_idx if ep.tokens[i].sentence == n]
        ok = sum(1 for i in toks if tok_state.get(i) == "ok")
        ratio = ok / len(toks) if toks else 1.0
        spoken = sum(1 for i in toks if i in tok_time) / len(toks) if toks else 1.0
        # skipped = nothing was said in this line's place; misheard/changed words only warn
        status = "ok" if ratio >= 0.85 else ("skipped" if spoken < 0.3 and ratio < 0.3 else "changed")
        sentences.append({**s, "match": round(ratio, 2), "status": status})

    starts = {}
    for sid in ep.scenes:
        times = [tok_time[i][0] for i in s_idx if ep.tokens[i].scene == sid and i in tok_time]
        starts[sid] = min(times) if times else None

    return {"captions": captions, "sentences": sentences, "scene_starts": starts,
            "extras": extras, "substitutions": subs,
            "token_times": [tok_time.get(i) for i in range(len(ep.tokens))], "match_ratio": round(sm.ratio(), 3)}
