"""Make a SYNTHETIC test voice for an episode (Piper neural TTS, runs locally), so the
pipeline can be tested before you record. Tagged 'synthetic-test-voice'; QA warns
while it is used, because the channel's default is your own voice.

    python tools/make_test_voice.py episodes/<folder> [--voice norman-medium] [--force]
    python tools/make_test_voice.py --list
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import script, tts  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?")
    ap.add_argument("--voice", default=tts.DEFAULT_VOICE)
    ap.add_argument("--force", action="store_true", help="replace an existing TEST voice")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list or not a.folder:
        for k, v in tts.VOICES.items():
            print(f"{k:15} {v['gender']:7} {v['accent']:7} {v['license']}")
        return
    folder = Path(a.folder)
    ep = script.load(folder)
    out = folder / "voice.wav"
    existing = ep.voice_file()
    if existing and not a.force:
        sys.exit(f"{existing} exists; not overwriting (use --force to replace a test voice)")
    if existing and a.force:
        from pipeline.build import is_test_voice
        if not is_test_voice(existing):
            sys.exit(f"{existing} is a real recording; refusing to overwrite it")
    if ep.is_dialogue:
        # voice.m4a for a dialogue episode holds only the `voice: me` lines, in order
        from pipeline.dialogue import my_lines
        mine = my_lines(ep)
        v = ep.series["characters"][mine[0]["speaker"]]["test_voice"]["model"] if mine else a.voice
        import re
        pron = ep.series.get("pronounce") or {}

        def said(t):  # same respelling the AI characters get (dialogue.say)
            for k, rep in pron.items():
                t = re.sub(re.escape(k), rep, t, flags=re.I)
            return t
        sents = [{"text": said(l["text"]), "scene": f"line{l['idx']}"} for l in mine]
        tts.synthesize(sents, out, voice=v, tag="synthetic-test-voice", scene_gap=1.0)
    else:
        tts.synthesize(ep.sentences, out, voice=a.voice, tag="synthetic-test-voice")
    print(out)


if __name__ == "__main__":
    main()
