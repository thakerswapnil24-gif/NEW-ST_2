"""Scaffold a 3-part comedy batch: three episode folders on the series' publish day(s),
with layouts already rotated (Part 1 desk, Part 2 chat, Part 3 desk + chat).

    python tools/new_batch.py --theme "Appraisal season" --week-of 2027-01-11 [--series sab-theek-hai]
"""
from __future__ import annotations

import argparse
import re
from datetime import date, timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

PLAN = {
    1: {"hero": "desk", "beat": "Setup", "scenes": [("open", "title-card"), ("setup", "desk"),
                                                    ("twist", "desk"), ("end", "title-card")]},
    2: {"hero": "chat", "beat": "Escalation", "scenes": [("open", "title-card"), ("chat", "chat"),
                                                         ("worse", "desk"), ("end", "title-card")]},
    3: {"hero": "desk", "beat": "Payoff", "scenes": [("open", "title-card"), ("crisis", "desk"),
                                                     ("ping", "chat"), ("payoff", "desk"), ("end", "title-card")]},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", required=True)
    ap.add_argument("--week-of", required=True, help="any date in the publishing week (YYYY-MM-DD)")
    ap.add_argument("--series", default="sab-theek-hai")
    ap.add_argument("--batch", type=int)
    a = ap.parse_args()
    series = yaml.safe_load((ROOT / "series" / a.series / "series.yaml").read_text())
    channel = yaml.safe_load((ROOT / "channel.yaml").read_text())
    days = channel["publish_slots"][series["publish_slot"]]["days"]
    d0 = date.fromisoformat(a.week_of)
    monday = d0 - timedelta(days=d0.weekday())
    dates = [monday + timedelta(days=DAYS.index(d)) for d in days][:3]
    dates += [dates[-1]] * (3 - len(dates))   # one publish day: all 3 parts that day (times[] in channel.yaml)
    slug = re.sub(r"[^a-z0-9]+", "-", a.theme.lower()).strip("-")
    existing = [p for p in (ROOT / "episodes").glob("*/script.md") if f"series: {a.series}" in p.read_text()]
    batch = a.batch or 1 + max([int(m.group(1)) for p in existing
                                for m in [re.search(r"^batch: (\d+)", p.read_text(), re.M)] if m] or [0])
    for part, d in enumerate(dates, 1):
        folder = ROOT / "episodes" / f"{d.isoformat()}-{slug}-{part}"
        if folder.exists():
            raise SystemExit(f"{folder} exists; not overwriting")
        folder.mkdir(parents=True)
        p = PLAN[part]
        scenes = {}
        for sid, lay in p["scenes"]:
            cfg = {"layout": lay, "heading": f"TODO {sid}"}
            if lay == "title-card":
                cfg.update(title=a.theme.upper(),
                           kicker="PART {part} OF {parts}" if sid == "open" else
                           ("PART {next_part} NEXT" if part < 3 else "SAB THEEK HAI"),
                           sub="TODO one-line sub", **({"style": "end"} if sid == "end" else {}))
            elif lay == "desk":
                cfg["cast"] = ["priya", "mehta"]
            else:
                cfg.update(group="Finance Fam", me="priya")
            scenes[sid] = cfg
        inputs = {"part": part, "parts": 3} | ({"next_part": part + 1} if part < 3 else {})
        meta = {
            "format": "short", "genre": "comedy", "series": a.series, "batch": batch, "voice": "ai",
            "pillar": "office-comedy", "layout": p["hero"], "music_mood": "playful",
            "title_options": [f"{a.theme} | {series['name']} (Part {{part}}/{{parts}})", "TODO alt title (Part {part}/{parts})"],
            "summary": "TODO one or two lines.", "tags": ["office comedy", "corporate life"],
            "pinned_comment": "TODO question for viewers.",
            "facts": {"model": "constants", "inputs": inputs},
            "thumbnail": {"style": "comedy", "cast": ["priya", "mehta"], "badge": "PART {part}/{parts}",
                          "hooks": ["TODO three word hook", "TODO second hook here"]},
            "scenes": scenes,
        }
        body = []
        for sid, lay in p["scenes"]:
            body.append(f"[[scene: {sid}]]")
            body.append("PRIYA: TODO." if lay == "title-card" else "MEHTA: TODO.\nPRIYA: TODO.\n[beat]")
            body.append("")
        (folder / "script.md").write_text(
            "---\n" + f"# Batch {batch}, Part {part}/3 ({p['beat']}). Running gag: TODO. "
            "Callback planted in Part 1, paid off in Part 3: TODO.\n"
            + yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=100) + "---\n\n" + "\n".join(body),
            encoding="utf-8")
        print(folder.relative_to(ROOT))


if __name__ == "__main__":
    main()
