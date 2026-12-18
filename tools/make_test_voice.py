"""Make a SYNTHETIC test voice (espeak-ng) for an episode, so the pipeline can be
tested before you record. Tagged 'synthetic-test-voice'; QA warns while it is used.
Adds pauses and light room noise so the clean-up steps have something to do.

    python tools/make_test_voice.py episodes/2026-12-22-200-a-day-20-years
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import script  # noqa: E402


def speakable(text: str) -> str:
    text = re.sub(r"\u20b9\s?([\d,.]+)\s+(lakh|crore)", r"\1 \2 rupees", text)
    text = re.sub(r"\u20b9\s?([\d,.]+)", r"\1 rupees", text)
    return text.replace("%", " percent").replace(",", "")


def main():
    folder = Path(sys.argv[1])
    ep = script.load(folder)
    out = folder / "voice.wav"
    if out.exists() and "--force" not in sys.argv:
        sys.exit(f"{out} exists; not overwriting a recording (use --force for a test voice)")
    with tempfile.TemporaryDirectory() as td:
        parts, last_scene = [], None
        for i, s in enumerate(ep.sentences):
            if last_scene and s["scene"] != last_scene:      # 1.2 s pause between scenes
                gap = Path(td) / f"g{i}.wav"
                subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i",
                                "anullsrc=r=22050:cl=mono", "-t", "1.2", str(gap)], check=True)
                parts.append(gap)
            last_scene = s["scene"]
            p = Path(td) / f"s{i}.wav"
            subprocess.run(["espeak-ng", "-v", "en-gb", "-s", "165", "-w", str(p), speakable(s["text"])],
                           check=True)
            parts.append(p)
        lst = Path(td) / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-f", "lavfi", "-i", "anoisesrc=color=pink:amplitude=0.004:r=22050",
                        "-filter_complex", "[0:a]volume=0.7[v];[v][1:a]amix=inputs=2:duration=first:normalize=0",
                        "-ar", "48000", "-metadata", "comment=synthetic-test-voice", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    main()
