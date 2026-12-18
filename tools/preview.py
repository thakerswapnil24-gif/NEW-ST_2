"""Render still frames of every scene without a voice file (even timing).

    python tools/preview.py episodes/2026-12-22-200-a-day-20-years [seconds_into_scene ...]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline import build  # noqa: E402
from pipeline import captions as cap  # noqa: E402
from pipeline.render import SceneRenderer, make_jobs, scene_manifest  # noqa: E402


def main():
    folder = Path(sys.argv[1])
    times = [float(x) for x in sys.argv[2:]] or [0.6, 5.5]
    ep, facts, brand, model = build.load_all(folder)
    fps = brand["fps"]
    per = 6.0
    words, t = [], 0.0
    timeline = []
    for i, sid in enumerate(ep.scenes):
        timeline.append({"id": sid, "f0": int(i * per * fps), "f1": int((i + 1) * per * fps)})
        toks = [tk for tk in ep.tokens if tk.scene == sid]
        step = per / (len(toks) + 1)
        for k, tk in enumerate(toks):
            s = i * per + step * (k + 0.5)
            words.append({"text": tk.text, "start": s, "end": s + step * 0.9, "scene": sid, "verified": True})
    f = brand["formats"][ep.meta["format"]]
    cues = cap.build_cues(words, tuple(f["caption_box"]), f["caption_size"])
    _, assumption = scene_manifest(ep.meta, facts, brand, model, *build.assumption_rules(model))
    out = ep.out / "preview"
    out.mkdir(parents=True, exist_ok=True)
    for job in make_jobs(ep, facts, brand, timeline, cues, assumption, out):
        r = SceneRenderer(job)
        for ts in times:
            fr = min(job["f1"] - 1, job["f0"] + int(ts * fps))
            p = out / f"{job['scene']}_{ts:.1f}s.png"
            r.frame(fr).write_to_png(str(p))
            print(p)


if __name__ == "__main__":
    main()
