"""Readable review copy of a comedy batch's scripts: dialogue plus what is on screen.

    python3 tools/script_review.py "episodes/2027-01-03-month-end-close-*" review/batch1-scripts-hinglish.md
"""
from __future__ import annotations

import glob
import re
import sys
from pathlib import Path

import yaml

SET_NAMES = {"desk": "Priya's desk", "cabin": "Mehta Sir's cabin", "pantry": "Pantry", "it": "IT desk",
             "office": "Office floor"}
LINE_RE = re.compile(r"^([A-Z][A-Z ]+?)\s*(?:\(([^)]*)\))?:\s*(.+)$")
BEAT_RE = re.compile(r"\[beat(?:\s+([\d.]+))?(?:\s*:\s*([^\]]+))?\]")


def part(path: Path) -> list[str]:
    _, fm, body = path.read_text(encoding="utf-8").split("---", 2)
    m = yaml.safe_load(fm)
    inp = m["facts"].get("inputs", {})

    def fill(t):
        return re.sub(r"\{(\w+)\}", lambda k: str(inp.get(k.group(1), k.group(0))), t)

    out = [f"## Part {inp.get('part', '?')}: {fill(m['title_options'][0])}", ""]
    out += [f"*Alt title:* {fill(t)}  " for t in m["title_options"][1:]]
    if m.get("overlay", {}).get("title"):
        out.append(f"*Title box on screen:* {fill(m['overlay']['title'])}")
    for raw in body.strip().splitlines():
        line = raw.strip()
        if not line:
            continue
        sm = re.match(r"\[\[scene:\s*(\w+)\]\]", line)
        if sm:
            sc = m["scenes"][sm.group(1)]
            where = ("Finance Fam group chat on Priya's phone" if sc["layout"] == "toon-chat"
                     else SET_NAMES.get(sc.get("set"), sc.get("set")))
            bits = [where]
            if sc.get("cast"):
                bits.append("on screen: " + ", ".join(c.title() for c in sc["cast"]))
            clock = sc.get("clock")
            if clock and sc["layout"] != "toon-chat":
                bits.append("clock " + (" → ".join(clock) if isinstance(clock, list) else str(clock)))
            bits += [f"{k.title()} holds a {v['prop']}" for k, v in (sc.get("blocking") or {}).items()
                     if isinstance(v, dict) and v.get("prop")]
            if sc.get("stamp"):
                bits.append("title stamp: " + fill(" / ".join(str(v) for v in sc["stamp"].values())))
            out += ["", f"**Scene: {sc.get('heading', sm.group(1))}** — *{'; '.join(bits)}*", ""]
            continue
        bm = BEAT_RE.fullmatch(line)
        if bm:
            card = f": card “{bm.group(2).strip()}”" if bm.group(2) else ", reaction shot"
            out.append(f"> *(pause{card})*  ")
            continue
        lm = LINE_RE.match(line)
        if lm:
            sp = "FINAL_FINAL_REAL.xlsx" if lm.group(1).strip() == "SHEET" else lm.group(1).strip()
            out.append(f"> **{sp}:** {lm.group(3)}  ")
    out += ["", f"*Pinned comment:* {fill(m.get('pinned_comment', ''))}", "", "---", ""]
    return out


def main():
    paths = sorted(Path(p) / "script.md" for p in glob.glob(sys.argv[1]))
    dst = Path(sys.argv[2])
    out = ["# Sab Theek Hai Pvt. Ltd. — scripts for review", "",
           "Dialogue as it appears in the subtitles. *Italics* show what is on screen. "
           "Lines marked **PRIYA** are yours to record.", ""]
    for p in paths:
        out += part(p)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(out), encoding="utf-8")
    print(dst)


if __name__ == "__main__":
    main()
