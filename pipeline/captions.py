"""Word-highlighted captions (max 2 lines) burned into frames, plus .srt export."""
from __future__ import annotations

from .draw import draw_text, ease_out, prog, text_width

WEIGHT = "black"
STROKE = 7


def build_cues(words: list[dict], box: tuple, size: int, max_lines: int = 2,
               gap: float = 0.7) -> list[dict]:
    x0, _, x1, _ = box
    max_w = x1 - x0
    space = text_width(" ", size, WEIGHT)
    cues, cur = [], None

    def lines_for(ws):
        lines, line, w = [], [], 0.0
        for wd in ws:
            ww = text_width(wd["text"], size, WEIGHT) + 2 * STROKE
            if line and w + space + ww > max_w:
                lines.append(line)
                line, w = [], 0.0
            line.append(wd)
            w += (space if len(line) > 1 else 0) + ww
        if line:
            lines.append(line)
        return lines

    for i, wd in enumerate(words):
        prev = words[i - 1] if i else None
        natural = (cur is None or prev["text"].rstrip()[-1:] in ".?!"
                   or wd["start"] - prev["end"] > gap or wd["scene"] != prev["scene"])
        overflow = not natural and len(lines_for(cur["words"] + [wd])) > max_lines
        new = natural or overflow
        carry = []
        if overflow:
            # break after the last comma instead of leaving a stub
            commas = [k for k, w in enumerate(cur["words"][:-1]) if w["text"].endswith(",")]
            if commas and commas[-1] >= len(cur["words"]) // 3:
                carry = cur["words"][commas[-1] + 1:]
                del cur["words"][commas[-1] + 1:]
        if new:
            cur = {"words": carry}
            cues.append(cur)
        cur["words"].append(wd)
    for k, c in enumerate(cues):
        c["lines"] = lines_for(c["words"])
        c["start"] = c["words"][0]["start"]
        nxt = cues[k + 1]["words"][0]["start"] if k + 1 < len(cues) else float("inf")
        c["end"] = min(nxt, c["words"][-1]["end"] + 0.6)
        c["text"] = "\n".join(" ".join(w["text"] for w in ln) for ln in c["lines"])
    return cues


def draw(ctx, cues: list[dict], t: float, box: tuple, size: int) -> None:
    cue = next((c for c in cues if c["start"] <= t < c["end"]), None)
    if cue is None:
        return
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2
    lh = size * 1.25
    total_h = lh * len(cue["lines"])
    y = (y0 + y1) / 2 - total_h / 2
    a = ease_out(prog(t, cue["start"] - 0.05, cue["start"] + 0.12))
    space = text_width(" ", size, WEIGHT)
    for line in cue["lines"]:
        widths = [text_width(w["text"], size, WEIGHT) + 2 * STROKE for w in line]
        lw = sum(widths) + space * (len(line) - 1)
        x = cx - lw / 2
        for w, ww in zip(line, widths):
            active = w["start"] <= t < (w["end"] + 0.05)
            draw_text(ctx, w["text"], x, y, size, WEIGHT, "accent" if active else "text", "lt",
                      alpha=a, stroke=STROKE)
            x += ww + space
        y += lh


def _ts(s: float) -> str:
    ms = int(round(s * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{sec:02},{ms:03}"


def to_srt(cues: list[dict]) -> str:
    out = []
    for i, c in enumerate(cues, 1):
        out.append(f"{i}\n{_ts(c['start'])} --> {_ts(c['end'])}\n{c['text']}\n")
    return "\n".join(out)
