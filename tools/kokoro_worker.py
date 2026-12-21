"""Kokoro TTS worker. Runs inside .cache/venv-tts (make tts-setup), driven by pipeline/tts.py.

Reads one JSON request per line on stdin: {"text", "voice", "lang", "speed", "out"};
writes a 24 kHz mono WAV to "out" and answers {"ok": true, "sr": 24000, "ps": [...]} on stdout.

Hindi G2P fixes (lang "h"): espeak renders ढ़ as "r.h", an r and a separate h syllable, so
बढ़िया came out "bar-hiya" (listen check, 21 Dec 2026). It is replaced with the flap ɽ plus
aspiration ʰ, both in Kokoro's vocabulary (ʱ, the exact breathy mark, is not). For बढ़िया the
version heard as one word ("barhiya") in A/B tests is used: bəɽʰˈiːjaː.
"Sab theek hai" was heard as "sab deek hai": the b's voicing carried into ठ. With b devoiced
before ठ (sʌp ʈʰiːk, as in quick natural speech) both voices were heard saying "thīk".
दबा ("Save pe Yes daba deta hai") is stressed on the second syllable as in speech (dəbˈaː);
with that stress the English-mode transcript understood the line at every tested speed.
"""
import json
import sys

import numpy as np
import soundfile as sf
from kokoro import KPipeline

SR = 24000
PS_FIXES = {"h": [
    ("bˈʌr.hɪjˌaː", "bəɽʰˈiːjaː"),   # बढ़िया: one word, flap + aspiration, stress on "hi"
    ("r.h", "ɽʰ"),                   # any other ढ़
    ("b ʈʰ", "p ʈʰ"),                # सब ठीक: a voiced b turned ठ into "d" ("deek"); speakers devoice it
    ("dˈʌbaː ", "dəbˈaː "),          # दबा: Hindi stresses "baa"; espeak's "DUH-baa" was heard as "taba"
]}
g2p, synth = {}, {}


def phonemes(text, lang):
    if lang not in g2p:
        g2p[lang] = KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M", model=False)
    out = []
    for r in g2p[lang](text):
        ps = r.phonemes
        for a, b in PS_FIXES.get(lang, []):
            ps = ps.replace(a, b)
        out.append(ps)
    return out


for line in sys.stdin:
    req = json.loads(line)
    try:
        lang = req.get("lang", "h")
        if lang not in synth:
            synth[lang] = KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M")
        pss = phonemes(req["text"], lang)
        chunks = [r.audio.numpy() if hasattr(r.audio, "numpy") else r.audio
                  for ps in pss
                  for r in synth[lang].generate_from_tokens(ps, voice=req["voice"], speed=req.get("speed", 1.0))]
        sf.write(req["out"], np.concatenate(chunks) if chunks else np.zeros(SR // 10), SR)
        print(json.dumps({"ok": True, "sr": SR, "ps": pss}, ensure_ascii=False), flush=True)
    except Exception as e:  # report, keep serving
        print(json.dumps({"ok": False, "error": f"{type(e).__name__}: {e}"}), flush=True)
