"""Comedy layouts: title-card, desk (characters + speech bubble), chat (office group chat).

Dialogue lines arrive in self.extra["lines"]: {speaker, text, start, end, words[]} with
times on the episode clock; self.extra["scene_start"] converts scene time to it."""
from __future__ import annotations

import math

from .. import characters as chars
from ..draw import (draw_text, ease_back, ease_out, fit_size, prog, rounded_rect, set_rgba,
                    text_width, hex_rgb)
from .base import Layout, layout

INK = "#0E1726"
SOFT = "#6B7890"


def wrap(words: list[dict], size: int, max_w: float, weight: str = "bold") -> list[list[dict]]:
    space = text_width(" ", size, weight)
    lines, cur, w = [], [], 0.0
    for wd in words:
        ww = text_width(wd["text"], size, weight)
        if cur and w + space + ww > max_w:
            lines.append(cur)
            cur, w = [], 0.0
        cur.append(wd)
        w += (space if len(cur) > 1 else 0) + ww
    if cur:
        lines.append(cur)
    return lines


def draw_words(ctx, lines, x, y, size, gt, base_fill, hot_fill, weight="bold", alpha=1.0, lh=1.22):
    space = text_width(" ", size, weight)
    for ln in lines:
        xx = x
        for wd in ln:
            hot = wd["start"] <= gt < wd["end"] + 0.05
            xx += draw_text(ctx, wd["text"], xx, y, size, weight, hot_fill if hot else base_fill,
                            "lt", alpha=alpha) + space
        y += size * lh
    return y


def readable_on_dark(hexc: str) -> str:
    """Lighten a character colour until it reads on the dark chat bubble."""
    r, g, b = hex_rgb(hexc)
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    if lum >= 0.45:
        return hexc
    k = (0.62 - lum) / max(1e-6, 1 - lum)
    return "#" + "".join(f"{int((c + (1 - c) * k) * 255):02X}" for c in (r, g, b))


class _Dialogue(Layout):
    captions = False

    def setup(self):
        self.lines = [l for l in self.extra.get("lines", []) if l["scene"] == self.scene_id]
        self.cast = self.extra.get("characters", {})
        self.t0 = self.extra.get("scene_start", 0.0)

    def active_line(self, gt):
        cur = None
        for l in self.lines:
            if l["start"] - 0.05 <= gt:
                cur = l
        if cur and gt > cur["end"] + 0.9:
            nxt = [l for l in self.lines if l["start"] > cur["start"]]
            if nxt:
                return cur
        return cur

    def talking(self, cid, gt):
        return any(l["speaker"] == cid and l["start"] <= gt <= l["end"] for l in self.lines)


@layout("title-card")
class TitleCard(_Dialogue):
    captions = True

    def setup(self):
        super().setup()
        c = self.cfg
        self.kicker = self.text("kicker", c.get("kicker"))
        self.title = self.text("title", c["title"])
        self.sub = self.text("sub", c.get("sub"))
        self.end = c.get("style") == "end"
        self.size_t = fit_size(self.title, self.w * 0.92, 150)

    def draw(self, ctx, t, dur):
        gt = t + self.t0
        cx = (self.x0 + self.x1) / 2
        cy = self.y0 + self.h * (0.22 if self.end else 0.42)
        ka = ease_out(prog(t, 0.0, 0.3))
        if self.kicker:
            kw = text_width(self.kicker, 40, "black") + 48
            set_rgba(ctx, "accent", ka)
            rounded_rect(ctx, cx - kw / 2, cy - self.size_t - 70, kw, 64, 32)
            ctx.fill()
            draw_text(ctx, self.kicker, cx, cy - self.size_t - 38, 40, "black", INK, "cc", alpha=ka)
        p = prog(t, 0.1, 0.5)
        draw_text(ctx, self.title, cx, cy, self.size_t, "black", "text", "cc",
                  alpha=ease_out(p * 1.5), scale=1.25 - 0.25 * ease_back(p))
        draw_text(ctx, self.sub, cx, cy + self.size_t * 0.75, 54, "semibold", "muted", "ct",
                  alpha=ease_out(prog(t, 0.5, 0.9)))
        if self.end and "priya" in self.cast:
            a = ease_out(prog(t, 0.3, 0.8))
            ctx.push_group()
            chars.draw(ctx, self.cast["priya"]["look"], cx, self.y1 + 20, 1.0, gt,
                       talking=self.talking("priya", gt), deadpan=not self.talking("priya", gt))
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(a)


@layout("desk")
class Desk(_Dialogue):
    def setup(self):
        super().setup()
        self.who = self.cfg.get("cast") or sorted({l["speaker"] for l in self.lines})
        n = len(self.who)
        self.props = set(self.cfg.get("props", []))
        span = self.w - (210 if "coffee" in self.props else 0)
        self.pos = {cid: self.x0 + span * (k + 0.5) / n for k, cid in enumerate(self.who)}
        self.scale = 1.05 if n <= 2 else 0.82
        self.desk_y = self.y1 - 150
        self.cbox = tuple(self.extra.get("caption_box", (self.x0, self.y1 + 30, self.x1, self.y1 + 290)))
        bx0, _, bx1, _ = self.cbox
        for l in self.lines:
            l.setdefault("_wrap", wrap(l["words"], 50, (bx1 - bx0) - 70))

    def room(self, ctx, t):
        x0, y0, x1, y1 = self.x0, self.y0, self.x1, self.y1
        set_rgba(ctx, "#1B2A44")
        rounded_rect(ctx, x0, y0, self.w, self.h, 28)
        ctx.fill()
        # window with blinds
        set_rgba(ctx, "#7FB2E5", 0.55)
        rounded_rect(ctx, x0 + 40, y0 + 40, 260, 220, 12)
        ctx.fill()
        set_rgba(ctx, "#FFFFFF", 0.25)
        ctx.set_line_width(4)
        for k in range(1, 7):
            ctx.move_to(x0 + 40, y0 + 40 + k * 31)
            ctx.line_to(x0 + 300, y0 + 40 + k * 31)
        ctx.stroke()
        # the clock stuck at 6:58
        cx, cy, r = x1 - 110, y0 + 110, 56
        set_rgba(ctx, "#F4F6FA")
        ctx.arc(cx, cy, r, 0, 2 * math.pi)
        ctx.fill()
        set_rgba(ctx, INK)
        ctx.set_line_width(6)
        for ang, ln, lw in ((2 * math.pi * (6 + 58 / 60) / 12, 26, 9), (2 * math.pi * 58 / 60, 44, 5)):
            ctx.set_line_width(lw)
            ctx.move_to(cx, cy)
            ctx.line_to(cx + ln * math.sin(ang), cy - ln * math.cos(ang))
            ctx.stroke()
        if "coffee" in self.props:
            mx, my = x1 - 175, self.desk_y - 190
            set_rgba(ctx, "#3A4660")
            rounded_rect(ctx, mx, my, 120, 190, 14)
            ctx.fill()
            set_rgba(ctx, "danger")
            rounded_rect(ctx, mx - 30, my + 40, 180, 44, 8)
            ctx.fill()
            draw_text(ctx, "OUT OF ORDER", mx + 60, my + 62, 24, "black", "text", "cc")

    def draw(self, ctx, t, dur):
        gt = t + self.t0
        self.room(ctx, t)
        for k, cid in enumerate(self.who):
            a = ease_out(prog(t, 0.05 * k, 0.35 + 0.05 * k))
            talk = self.talking(cid, gt)
            ctx.push_group()
            chars.draw(ctx, self.cast[cid]["look"], self.pos[cid], self.desk_y + 40 + 40 * (1 - a),
                       self.scale * (1.04 if talk else 1.0), gt, talking=talk, seed=k + 1)
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(a)
        # desk + laptops
        set_rgba(ctx, "#6B4F3A")
        rounded_rect(ctx, self.x0, self.desk_y, self.w, self.y1 - self.desk_y, 22)
        ctx.fill()
        set_rgba(ctx, "#4E3829")
        ctx.rectangle(self.x0, self.desk_y, self.w, 18)
        ctx.fill()
        for cid in self.who:
            x = self.pos[cid]
            set_rgba(ctx, "#C9D1DE")
            rounded_rect(ctx, x - 95, self.desk_y - 70, 190, 80, 10)
            ctx.fill()
            set_rgba(ctx, "#8E99AB")
            ctx.arc(x, self.desk_y - 30, 10, 0, 2 * math.pi)
            ctx.fill()
        self.bubble(ctx, gt)

    def bubble(self, ctx, gt):
        line = self.active_line(gt)
        if not line:
            return
        c = self.cast[line["speaker"]]
        bx0, by0, bx1, _ = self.cbox
        pa = ease_out(prog(gt, line["start"] - 0.05, line["start"] + 0.15))
        hgt = 70 + len(line["_wrap"]) * 61 + 24
        y = by0 + 10 + 20 * (1 - pa)
        sx = self.pos.get(line["speaker"], (bx0 + bx1) / 2)
        set_rgba(ctx, "#FFFFFF", 0.97 * pa)
        rounded_rect(ctx, bx0, y, bx1 - bx0, hgt, 28)
        ctx.fill()
        tx = min(max(sx, bx0 + 60), bx1 - 60)
        ctx.move_to(tx - 26, y + 2)
        ctx.line_to(tx, y - 34)
        ctx.line_to(tx + 26, y + 2)
        ctx.close_path()
        ctx.fill()
        r, g, b = hex_rgb(c["look"]["shirt"])
        ctx.set_source_rgba(r, g, b, pa)
        rounded_rect(ctx, bx0, y, 14, hgt, 7)
        ctx.fill()
        draw_text(ctx, c["name"].upper(), bx0 + 36, y + 22, 34, "black", c["look"]["shirt"], "lt", alpha=pa)
        draw_words(ctx, line["_wrap"], bx0 + 36, y + 70, 50, gt, SOFT, INK, "black", alpha=pa)


@layout("chat")
class Chat(_Dialogue):
    SIZE = 40

    def setup(self):
        super().setup()
        self.me = self.cfg.get("me")
        self.group = self.text("group", self.cfg.get("group", "Team"))
        cb = self.extra.get("caption_box", (self.x0, self.y1, self.x1, self.y1 + 300))
        self.px0, self.py0, self.px1, self.py1 = self.x0, self.y0, min(self.x1, cb[2]), cb[3]
        self.maxw = (self.px1 - self.px0) * 0.68
        for l in self.lines:
            l["_wrap"] = wrap(l["words"], self.SIZE, self.maxw - 40, "semibold")
            l["_h"] = len(l["_wrap"]) * self.SIZE * 1.22 + 36 + (0 if l["speaker"] == self.me else 38)
        names = []
        for l in self.lines:
            n = self.cast[l["speaker"]]["name"]
            if n not in names:
                names.append(n)
        self.members = ", ".join(names)

    def draw(self, ctx, t, dur):
        gt = t + self.t0
        x0, y0, x1, y1 = self.px0, self.py0, self.px1, self.py1
        set_rgba(ctx, "#0B1320")
        rounded_rect(ctx, x0, y0, x1 - x0, y1 - y0, 36)
        ctx.fill()
        set_rgba(ctx, "#16233A")
        rounded_rect(ctx, x0, y0, x1 - x0, 120, 36)
        ctx.fill()
        ctx.rectangle(x0, y0 + 80, x1 - x0, 40)
        ctx.fill()
        set_rgba(ctx, "accent2")
        ctx.arc(x0 + 70, y0 + 60, 34, 0, 2 * math.pi)
        ctx.fill()
        draw_text(ctx, self.group[:1].upper(), x0 + 70, y0 + 60, 36, "black", INK, "cc")
        draw_text(ctx, self.group, x0 + 124, y0 + 26, 40, "black", "text", "lt")
        draw_text(ctx, self.members, x0 + 124, y0 + 74, 26, "semibold", "muted", "lt")
        # messages, newest at the bottom
        ctx.save()
        ctx.rectangle(x0, y0 + 120, x1 - x0, y1 - y0 - 120)
        ctx.clip()
        y = y1 - 30
        shown = [l for l in self.lines if gt >= l["start"] - 0.45]
        for l in reversed(shown):
            typing = gt < l["start"]
            h = 74 if typing else l["_h"]
            y -= h
            self.message(ctx, l, y, gt, typing)
            y -= 18
            if y < y0 + 120:
                break
        ctx.restore()

    def message(self, ctx, l, y, gt, typing):
        mine = l["speaker"] == self.me
        c = self.cast[l["speaker"]]
        pa = ease_out(prog(gt, l["start"] - 0.45, l["start"] - 0.25)) if typing else \
            ease_out(prog(gt, l["start"], l["start"] + 0.18))
        if typing:
            bw = 120
        else:
            widths = [sum(text_width(w["text"], self.SIZE, "semibold") for w in ln) +
                      text_width(" ", self.SIZE, "semibold") * (len(ln) - 1) for ln in l["_wrap"]]
            bw = max(max(widths) + 44, (text_width(c["name"], 28, "black") + 44) if not mine else 0)
        bh = 74 if typing else l["_h"] - (0 if mine else 0)
        if mine:
            bx = self.px1 - 30 - bw
        else:
            bx = self.px0 + 110
            if not typing:   # head level with the bottom of its bubble
                chars.draw(ctx, c["look"], self.px0 + 58, y + bh - 34 + 250 * 0.30, 0.30, gt,
                           talking=self.talking(l["speaker"], gt), head_only=True)
        fill = "accent2" if mine else "#22324F"
        set_rgba(ctx, fill, pa)
        rounded_rect(ctx, bx, y, bw, bh, 26)
        ctx.fill()
        if typing:
            for k in range(3):
                a = 0.35 + 0.65 * abs(math.sin(gt * 6 + k))
                set_rgba(ctx, "text" if not mine else INK, a * pa)
                ctx.arc(bx + 34 + k * 26, y + 37, 8, 0, 2 * math.pi)
                ctx.fill()
            return
        ty = y + 18
        if not mine:
            draw_text(ctx, c["name"], bx + 22, ty, 28, "black", readable_on_dark(c["look"]["shirt"]), "lt", alpha=pa)
            ty += 38
        draw_words(ctx, l["_wrap"], bx + 22, ty, self.SIZE, gt, INK if mine else "text",
                   "#FFFFFF" if mine else "accent", "semibold", alpha=pa)
