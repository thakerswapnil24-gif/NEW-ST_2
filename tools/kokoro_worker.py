"""Kokoro TTS worker. Runs inside .cache/venv-tts (make tts-setup), driven by pipeline/tts.py.

Reads one JSON request per line on stdin: {"text", "voice", "lang", "speed", "out"};
writes a 24 kHz mono WAV to "out" and answers {"ok": true, "sr": 24000} on stdout.
"""
import json
import sys

import numpy as np
import soundfile as sf
from kokoro import KPipeline

SR = 24000
pipes = {}
for line in sys.stdin:
    req = json.loads(line)
    try:
        lang = req.get("lang", "h")
        if lang not in pipes:
            pipes[lang] = KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M")
        chunks = [a for _, _, a in pipes[lang](req["text"], voice=req["voice"], speed=req.get("speed", 1.0))]
        sf.write(req["out"], np.concatenate(chunks) if chunks else np.zeros(SR // 10), SR)
        print(json.dumps({"ok": True, "sr": SR}), flush=True)
    except Exception as e:  # report, keep serving
        print(json.dumps({"ok": False, "error": f"{type(e).__name__}: {e}"}), flush=True)
