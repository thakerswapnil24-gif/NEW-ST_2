"""Neural text-to-speech, run locally, for test voices, comedy characters and `voice: ai` Shorts.

Two engines:
* Kokoro-82M (default): Indian-accented English. Voices hf_alpha, hf_beta (female),
  hm_omega, hm_psi (male) read through Kokoro's Hindi G2P (lang "h"). Apache-2.0
  weights trained on permissive/public-domain audio (huggingface.co/hexgrad/Kokoro-82M,
  model card checked 20 Dec 2026). Runs in .cache/venv-tts: `make tts-setup`.
* Piper (fallback, US accents). Licences as stated on each voice's MODEL_CARD at
  huggingface.co/rhasspy/piper-voices (checked 18 Dec 2026).

Only voices whose licence allows commercial use are listed, because a monetised
channel is commercial use.
"""
from __future__ import annotations

import json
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
KOKORO = {
    "in-female-1": {"kokoro": "hf_alpha", "gender": "female", "license": "Apache-2.0", "accent": "Indian"},
    "in-female-2": {"kokoro": "hf_beta", "gender": "female", "license": "Apache-2.0", "accent": "Indian"},
    "in-male-1": {"kokoro": "hm_psi", "gender": "male", "license": "Apache-2.0", "accent": "Indian"},
    "in-male-2": {"kokoro": "hm_omega", "gender": "male", "license": "Apache-2.0", "accent": "Indian"},
}
for _v in VOICES.values():
    _v["accent"] = "US"
VOICES = KOKORO | VOICES
DEFAULT_VOICE = "in-male-1"
VENV_PY = ROOT / ".cache" / "venv-tts" / "bin" / "python"
_worker = None


def _kokoro(text: str, voice: str, speed: float, out: Path, lang: str = "h") -> int:
    """One line through the Kokoro worker (started once, kept alive)."""
    global _worker
    if _worker is None or _worker.poll() is not None:
        if not VENV_PY.exists():
            raise RuntimeError("Indian TTS voices need `make tts-setup` (Kokoro in .cache/venv-tts)")
        _worker = subprocess.Popen([str(VENV_PY), "-I", str(ROOT / "tools" / "kokoro_worker.py")],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                   text=True, env={"HF_HOME": str(ROOT / ".cache" / "hf"), "HF_HUB_DISABLE_XET": "1",
                                                   "PATH": "/usr/bin:/bin", **_proxy_env()})
    _worker.stdin.write(json.dumps({"text": text, "voice": voice, "lang": lang, "speed": speed,
                                    "out": str(out)}) + "\n")
    _worker.stdin.flush()
    reply = json.loads(_worker.stdout.readline() or '{"ok": false, "error": "worker exited"}')
    if not reply["ok"]:
        raise RuntimeError(f"Kokoro failed on {text!r}: {reply['error']}")
    return reply["sr"]


def _proxy_env() -> dict:
    import os
    keys = ("HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY", "https_proxy", "http_proxy", "no_proxy",
            "SSL_CERT_FILE", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE", "HOME")
    return {k: os.environ[k] for k in keys if k in os.environ}


_PIPER: dict = {}


def raw_synth(text: str, voice: str, out: Path, pace: float = 1.0) -> int:
    """Read one already-speakable line into a WAV; returns its sample rate.
    pace is a length scale (<1 faster), the same for both engines."""
    if voice not in VOICES:
        raise ValueError(f"unknown voice '{voice}' (have: {', '.join(VOICES)})")
    if voice in KOKORO:
        return _kokoro(number_words(text), KOKORO[voice]["kokoro"], 1 / pace, out)
    from piper import PiperVoice, SynthesisConfig
    if voice not in _PIPER:
        _PIPER[voice] = PiperVoice.load(str(model_path(voice)))
    pv = _PIPER[voice]
    with wave.open(str(out), "wb") as wf:
        pv.synthesize_wav(text, wf, syn_config=SynthesisConfig(length_scale=pace, noise_scale=0.6,
                                                               noise_w_scale=0.8))
    return pv.config.sample_rate


def speakable(text: str) -> str:
    """How a person reads the script aloud: ₹14.4 lakh -> 14.4 lakh rupees."""
    text = re.sub(r"\u20b9\s?([\d,.]+)\s+(lakh|crore)", r"\1 \2 rupees", text)
    text = re.sub(r"\u20b9\s?([\d,.]+)", r"\1 rupees", text)
    text = text.replace("%", " percent").replace("\u00d7", " times")
    return re.sub(r"(?<=\d),(?=\d)", "", text)


_ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
         "fifteen sixteen seventeen eighteen nineteen").split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def int_words(n: int) -> str:
    """English words, Indian grouping: 149905 -> one lakh forty nine thousand nine hundred five."""
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("" if n % 10 == 0 else " " + _ONES[n % 10])
    for size, name in ((10 ** 7, "crore"), (10 ** 5, "lakh"), (1000, "thousand"), (100, "hundred")):
        if n >= size:
            rest = n % size
            return f"{int_words(n // size)} {name}" + (f" {int_words(rest)}" if rest else "")
    raise AssertionError(n)


def number_words(text: str) -> str:
    """Spell out digits so a Hindi-G2P voice reads them in English: 13.9 -> thirteen point nine."""
    def one(m):
        whole, _, frac = m.group(0).replace(",", "").partition(".")
        w = int_words(int(whole))
        return w + (" point " + " ".join(_ONES[int(d)] for d in frac) if frac else "")
    return re.sub(r"\d[\d,]*(?:\.\d+)?", one, text)


def model_path(name: str) -> Path:
    if name not in VOICES or name in KOKORO:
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
    with tempfile.TemporaryDirectory() as td:
        parts, last = [], None
        for i, s in enumerate(sentences):
            gap = scene_gap if last and s["scene"] != last else (sentence_gap if last else 0)
            last = s["scene"]
            p = Path(td) / f"{i:03d}.wav"
            raw_synth(speakable(s["text"]), voice, p, pace)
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
