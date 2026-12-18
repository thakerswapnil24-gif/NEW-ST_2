"""Neural text-to-speech (Piper, runs locally) for test voices and `voice: ai` Shorts.

Only voices whose model card allows commercial use are listed, because a
monetised channel is commercial use. Licences are as stated on each voice's
MODEL_CARD at huggingface.co/rhasspy/piper-voices (checked 18 Dec 2026).
"""
from __future__ import annotations

import re
import subprocess
import tempfile
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "piper"
HF = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en"

VOICES = {
    "ljspeech-high": {"path": "en_US/ljspeech/high", "gender": "female", "license": "public domain"},
    "norman-medium": {"path": "en_US/norman/medium", "gender": "male", "license": "public domain"},
    "bryce-medium": {"path": "en_US/bryce/medium", "gender": "male", "license": "public domain"},
    "john-medium": {"path": "en_US/john/medium", "gender": "male", "license": "public domain"},
    "joe-medium": {"path": "en_US/joe/medium", "gender": "male", "license": "CC0"},
    "sam-medium": {"path": "en_US/sam/medium", "gender": "male", "license": "Apache-2.0"},
}
DEFAULT_VOICE = "norman-medium"


def speakable(text: str) -> str:
    """How a person reads the script aloud: ₹14.4 lakh -> 14.4 lakh rupees."""
    text = re.sub(r"\u20b9\s?([\d,.]+)\s+(lakh|crore)", r"\1 \2 rupees", text)
    text = re.sub(r"\u20b9\s?([\d,.]+)", r"\1 rupees", text)
    text = text.replace("%", " percent").replace("\u00d7", " times")
    return re.sub(r"(?<=\d),(?=\d)", "", text)


def model_path(name: str) -> Path:
    if name not in VOICES:
        raise ValueError(f"unknown voice '{name}' (have: {', '.join(VOICES)})")
    v = VOICES[name]
    stem = f"en_US-{name}"
    onnx = CACHE / f"{stem}.onnx"
    CACHE.mkdir(parents=True, exist_ok=True)
    for suffix in (".onnx", ".onnx.json"):
        p = CACHE / f"{stem}{suffix}"
        if not p.exists():
            urllib.request.urlretrieve(f"{HF}/{v['path']}/{stem}{suffix}", p)
    return onnx


def synthesize(sentences: list[dict], out: Path, voice: str = DEFAULT_VOICE, tag: str = "",
               sentence_gap: float = 0.25, scene_gap: float = 0.6, pace: float = 1.0) -> Path:
    """Read each sentence, with short pauses between sentences and longer ones between scenes."""
    from piper import PiperVoice, SynthesisConfig

    pv = PiperVoice.load(str(model_path(voice)))
    cfg = SynthesisConfig(length_scale=pace, noise_scale=0.6, noise_w_scale=0.8)
    with tempfile.TemporaryDirectory() as td:
        parts, last = [], None
        for i, s in enumerate(sentences):
            gap = scene_gap if last and s["scene"] != last else (sentence_gap if last else 0)
            last = s["scene"]
            p = Path(td) / f"{i:03d}.wav"
            with wave.open(str(p), "wb") as wf:
                pv.synthesize_wav(speakable(s["text"]), wf, syn_config=cfg)
            parts.append((gap, p))
        inputs, chain = [], []
        for k, (gap, p) in enumerate(parts):
            inputs += ["-i", str(p)]
            chain.append(f"[{k}:a]adelay={int(gap * 1000)}:all=1[a{k}]")
        fc = ";".join(chain) + ";" + "".join(f"[a{k}]" for k in range(len(parts))) + \
            f"concat=n={len(parts)}:v=0:a=1[out]"
        meta = ["-metadata", f"comment={tag}"] if tag else []
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", fc,
                        "-map", "[out]", "-ar", "48000", *meta, str(out)], check=True)
    return out
