"""Full-screen cartoon layouts for comedy ('toon' style): an illustrated set, big characters,
camera cuts (wide / two / med / close, punch-in, shake), and Shorts-style text: a title box
at the top, outlined subtitles, a 'Wait for the end' hook, and stamps for titles.

  toon       a scene on a set: cfg {set, cast, blocking, stamp, end}
  toon-chat  the team group chat on a phone, with the reader's face reacting
"""
from __future__ import annotations

import math
import re
from functools import lru_cache
from pathlib import Path

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ..draw import draw_text, ease_back, ease_out, prog, text_width, hex_rgb
from ..toon import director, rig, sets
from ..toon.rig import INK, fill_ink, rgb, rrect
from .base import Layout, layout

W, H = 1080, 1920
YELLOW = "#FFD23F"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
EMOJI_RE = re.compile("([\U0001F000-\U0001FAFF\u2600-\u27BF\u2B50\u2764]\ufe0f?)")


@lru_cache(maxsize=64)
def _emoji_surface(ch: str) -> cairo.ImageSurface | None:
    if not Path(EMOJI_FONT).exists():
        return None
    f = ImageFont.truetype(EMOJI_FONT, 109)
    img = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((0, 0), ch, font=f, embedded_color=True)
    a = np.asarray(img, dtype=np.uint16)
    al = a[..., 3]
    bgra = np.stack([a[..., 2] * al // 255, a[..., 1] * al // 255, a[..., 0] * al // 255, al], -1).astype(np.uint8)
    h, w = al.shape
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, stride), dtype=np.uint8)
    buf[:, : w * 4] = bgra.reshape(h, w * 4)
    return cairo.ImageSurface.create_for_data(bytearray(buf.tobytes()), cairo.FORMAT_ARGB32, w, h, stride)


def rich_width(text, size, weight):
    return sum(size * 1.15 if EMOJI_RE.fullmatch(p) else text_width(p, size, weight)
               for p in EMOJI_RE.split(text) if p)


def rich_text(ctx, text, x, y, size, weight, fill, anchor="cc", stroke=0, alpha=1.0):
    """Text with colour emoji; anchor horizontal l/c/r, vertical centre."""
    w = rich_width(text, size, weight)
    xx = x - {"l": 0, "c": w / 2, "r": w}[anchor[0]]
    for p in EMOJI_RE.split(text):
        if not p:
            continue
        if EMOJI_RE.fullmatch(p):
            surf = _emoji_surface(p[0])
            if surf:
                k = size * 1.05 / 109
                ctx.save()
                ctx.translate(xx + size * 0.05, y - size * 0.55)
                ctx.scale(k, k)
                ctx.set_source_surface(surf, 0, 0)
                ctx.paint_with_alpha(alpha)
                ctx.restore()
            xx += size * 1.15
        else:
            xx += draw_text(ctx, p, xx, y, size, weight, fill, "lc", alpha=alpha, stroke=stroke)
    return w


def clock_times(spec) -> list[tuple[int, int]]:
    """Scene `clock:` "9:30", or a list ["11:50", "12:40"] that advances at each time card."""
    if not spec:
        return [sets.Set.clock]
    out = []
    for v in ([spec] if isinstance(spec, str) else spec):
        hh, mm = (int(x) for x in str(v).split(":"))
        if not (0 <= hh < 24 and 0 <= mm < 60):
            raise ValueError(f"clock {v!r} is not a time of day")
        out.append((hh % 12, mm))
    return out


def wrap_words(words, size, max_w, weight="black"):
    lines, cur, w = [], [], 0.0
    sp = text_width(" ", size, weight)
    for wd in words:
        ww = text_width(wd["text"], size, weight)
        if cur and w + sp + ww > max_w:
            lines.append(cur)
            cur, w = [], 0.0
        cur.append(wd)
        w += (sp if len(cur) > 1 else 0) + ww
    return lines + ([cur] if cur else [])


def name_colour(look: dict) -> str:
    """A character's colour, darkened until it reads on a white chat bubble."""
    col = look.get("waistcoat") or look.get("shirt", INK)
    r, g, b = hex_rgb(col)
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    if lum <= 0.5:
        return col
    k = 0.5 / lum
    return "#" + "".join(f"{int(c * k * 255):02X}" for c in (r, g, b))


def mouth_from_words(words, gt):
    for w in words:
        if w["start"] - 0.03 <= gt <= w["end"] + 0.02:
            ph = (gt - w["start"]) * 2 * math.pi * 4.2
            return 0.35 + 0.65 * abs(math.sin(ph))
    return 0.0


class _Toon(Layout):
    captions = False
    full_bleed = True

    def setup(self):
        ex = self.extra or {}
        self.all_lines = ex.get("lines", [])
        self.lines = [l for l in self.all_lines if l["scene"] == self.scene_id]
        self.chars = ex.get("characters", {})
        self.t0 = ex.get("scene_start", 0.0)
        ov = ex.get("overlay", {})
        self.title = self.text("title", self.cfg.get("title", ov.get("title")))
        self.hook = self.text("hook", self.cfg.get("hook", ov.get("hook", "Wait for the end 😂")))
        self.tag = ex.get("tag", "")
        self.disclaimer = ex.get("disclaimer", "")
        st = self.cfg.get("stamp") or {}
        self.stamp = {k: self.text(f"stamp_{k}", st.get(k)) for k in ("kicker", "title", "sub")} if st else None
        self.end_kicker = self.text("end_kicker", self.cfg.get("end_kicker"))
        for l in self.lines:
            l["_sub"] = wrap_words(l["words"], 62, 900)

    # ---- text overlays (screen space) -------------------------------------------------
    def chrome(self, ctx, gt, t):
        if self.disclaimer:
            draw_text(ctx, self.disclaimer, 540, 196, 24, "semibold", "#FFFFFF", "cc", alpha=0.8, stroke=3)
        if self.title:
            size = 52
            parts = self._split_title(self.title, size)
            bh = 30 + len(parts) * size * 1.18
            bw = max(rich_width(p, size, "black") for p in parts) + 70
            y = 236
            ctx.save()
            ctx.translate(540, y + bh / 2)
            ctx.rotate(-0.012)
            rrect(ctx, -bw / 2, -bh / 2, bw, bh, 18)
            fill_ink(ctx, "#E53935", 7)
            for k, p in enumerate(parts):
                rich_text(ctx, p, 0, -bh / 2 + 15 + size * 0.62 + k * size * 1.18, size, "black", "#FFFFFF", "cc")
            ctx.restore()
        if self.hook and not self.cfg.get("end"):
            pulse = 1 + 0.035 * math.sin(gt * 4.0)
            size = 44
            bw = rich_width(self.hook, size, "black") + 64
            ctx.save()
            ctx.translate(540, 1458)
            ctx.scale(pulse, pulse)
            rrect(ctx, -bw / 2, -40, bw, 80, 40)
            fill_ink(ctx, "#FFFFFF", 6)
            rich_text(ctx, self.hook, 0, 0, size, "black", INK, "cc")
            ctx.restore()

    def _split_title(self, text, size):
        if rich_width(text, size, "black") <= 900:
            return [text]
        words, best = text.split(), None
        for k in range(1, len(words)):
            a, b = " ".join(words[:k]), " ".join(words[k:])
            m = max(rich_width(a, size, "black"), rich_width(b, size, "black"))
            if best is None or m < best[0]:
                best = (m, [a, b])
        return best[1]

    def subtitle(self, ctx, gt):
        line = None
        for l in self.lines:
            if l["start"] - 0.05 <= gt <= l["end"] + 0.35:
                line = l
        if not line or not line["_sub"]:
            return
        c = self.chars.get(line["speaker"], {})
        a = ease_out(prog(gt, line["start"] - 0.05, line["start"] + 0.12))
        pop = 0.9 + 0.1 * ease_back(prog(gt, line["start"] - 0.05, line["start"] + 0.2))
        size, lh = 62, 74
        rows = line["_sub"][-2:] if len(line["_sub"]) > 2 and gt > line["_sub"][1][-1]["end"] else line["_sub"][:2]
        y0 = 1300 - (len(rows) - 1) * lh / 2
        ctx.save()
        ctx.translate(540, y0)
        ctx.scale(pop, pop)
        name = c.get("name", line["speaker"]).upper()
        nw = text_width(name, 30, "black") + 36
        rrect(ctx, -nw / 2, -lh / 2 - 58, nw, 46, 23)
        fill_ink(ctx, c.get("look", {}).get("shirt", "#FFFFFF"), 4, a)
        draw_text(ctx, name, 0, -lh / 2 - 35, 30, "black", "#FFFFFF", "cc", alpha=a, stroke=3)
        sp = text_width(" ", size, "black")
        for k, row in enumerate(rows):
            rw = sum(text_width(w["text"], size, "black") for w in row) + sp * (len(row) - 1)
            x = -rw / 2
            for w in row:
                hot = w["start"] - 0.02 <= gt <= w["end"] + 0.05
                x += draw_text(ctx, w["text"], x, k * lh, size, "black", YELLOW if hot else "#FFFFFF", "lc",
                               alpha=a, stroke=9) + sp
        ctx.restore()

    def stamp_card(self, ctx, t, dur):
        st = self.stamp
        if not st:
            return
        end = bool(self.cfg.get("end"))
        t_in = 0.0 if not end else max(0.0, dur - 2.6)
        p = prog(t, t_in, t_in + 0.45)
        if p <= 0:
            return
        hold = 2.4 if not end else 99
        fade = 1 - prog(t, t_in + hold, t_in + hold + 0.3)
        a = ease_out(p) * fade
        if a <= 0:
            return
        ctx.set_source_rgba(0.05, 0.04, 0.08, 0.45 * a)
        ctx.paint()
        cy = 820 if not end else 500
        s = 0.6 + 0.4 * ease_back(p)
        ctx.save()
        ctx.translate(540, cy)
        ctx.rotate(-0.04)
        ctx.scale(s, s)
        if st.get("kicker"):
            kw = text_width(st["kicker"], 40, "black") + 50
            rrect(ctx, -kw / 2, -190, kw, 66, 33)
            fill_ink(ctx, YELLOW, 6, a)
            draw_text(ctx, st["kicker"], 0, -157, 40, "black", INK, "cc", alpha=a)
        size = 118
        while text_width(st["title"], size, "black") > 960 and size > 60:
            size -= 4
        draw_text(ctx, st["title"], 0, -30, size, "black", "#FFFFFF", "cc", alpha=a, stroke=14)
        if st.get("sub"):
            rich_text(ctx, st["sub"], 0, 80, 48, "black", YELLOW, "cc", stroke=8, alpha=a)
        ctx.restore()


@layout("toon")
class ToonScene(_Toon):
    def time_card(self, ctx, c, gt):
        """'Fifty minutes later...': full-frame card with a sunburst, like a cartoon time skip."""
        p = ease_back(prog(gt, c["t0"], c["t0"] + 0.25))
        ctx.save()
        rgb(ctx, "#6C3FC9")
        ctx.paint()
        rgb(ctx, "#8456E8")
        for k in range(16):
            a0 = k / 16 * 2 * math.pi + gt * 0.6
            ctx.move_to(540, 900)
            ctx.arc(540, 900, 1600, a0, a0 + math.pi / 16)
            ctx.close_path()
        ctx.fill()
        ctx.translate(540, 900)
        ctx.rotate(-0.05 + 0.02 * math.sin(gt * 5))
        ctx.scale(0.5 + 0.5 * p, 0.5 + 0.5 * p)
        size = 104
        while text_width(c["text"].upper(), size, "black") > 960 and size > 50:
            size -= 4
        draw_text(ctx, c["text"].upper(), 0, 0, size, "black", YELLOW, "cc", stroke=14)
        ctx.restore()

    def setup(self):
        super().setup()
        self.set = sets.SETS[self.cfg.get("set", "office")]
        self.block = director.blocking(self.cfg, self.lines, self.set.slots)
        self.plan = director.plan(self.cfg, self.lines, self.block, self.chars)
        self.clocks = clock_times(self.cfg.get("clock"))
        self.scale = 0.95 if len(self.block) <= 2 else 0.8

    def _floor(self, cid):
        b = self.block[cid]
        return (self.set.desk_top + 8) if b["on"] == "desk" and self.set.desk_top else self.set.floor

    def _s(self, cid):
        return self.scale * (0.62 if self.block[cid]["on"] == "desk" else 1.0)

    def camera(self, gt):
        shot = None
        for s in self.plan["shots"]:
            if s["t"] <= gt:
                shot = s
        if not shot:
            shot = {"t": -9, "kind": "wide" if len(self.block) > 1 else "med",
                    "who": next(iter(self.block)), "shake": False}
        z = director.ZOOM[shot["kind"]]
        who = shot["who"] if shot["who"] in self.block else next(iter(self.block))
        x, s = self.block[who]["x"], self._s(who)
        fl = self._floor(who)
        if shot["kind"] == "wide":
            cx, cy = 540, 960
        elif shot["kind"] == "two":
            xs = [b["x"] for b in self.block.values()]
            cx, cy = (min(xs) + max(xs)) / 2, fl - 470 * s
        elif shot["kind"] == "med":
            cx, cy = x, fl - 470 * s
        else:
            cx, cy = x, fl - 600 * s
        punch = ease_out(prog(gt, shot["t"], shot["t"] + 0.28))
        z *= 0.93 + 0.07 * punch
        hw, hh = 540 / z, 960 / z
        cx, cy = min(max(cx, hw), W - hw), min(max(cy, hh), H - hh)
        dx = dy = 0.0
        if shot["shake"]:
            k = 1 - prog(gt, shot["t"], shot["t"] + 0.45)
            dx, dy = 16 * k * math.sin(gt * 71), 12 * k * math.sin(gt * 53)
        return z, cx, cy, dx, dy

    def draw(self, ctx, t, dur):
        gt = t + self.t0
        z, cx, cy, dx, dy = self.camera(gt)
        ctx.save()
        ctx.translate(540 + dx, 960 + dy)
        ctx.scale(z, z)
        ctx.translate(-cx, -cy)
        # the wall clock moves on at each time card ("Fifty minutes baad...")
        passed = sum(1 for c in self.plan.get("cards", []) if gt >= (c["t0"] + c["t1"]) / 2)
        self.set.clock = self.clocks[min(passed, len(self.clocks) - 1)]
        self.set.back(ctx, gt)
        speaking = next((l for l in self.lines if l["start"] <= gt <= l["end"]), None)
        for k, (cid, b) in enumerate(sorted(self.block.items(), key=lambda kv: kv[1]["on"] == "desk")):
            if b["on"] == "desk":
                continue
            self._actor(ctx, cid, b, gt, speaking, k)
        self.set.front(ctx, gt)
        for k, (cid, b) in enumerate(self.block.items()):
            if b["on"] == "desk":
                self._actor(ctx, cid, b, gt, speaking, k)
        ctx.restore()
        self.chrome(ctx, gt, t)
        self.subtitle(ctx, gt)
        self.stamp_card(ctx, t, dur)
        for c in self.plan.get("cards", []):
            if c["t0"] <= gt <= c["t1"]:
                self.time_card(ctx, c, gt)
        if self.cfg.get("end") and self.end_kicker:
            a = ease_out(prog(t, dur - 1.6, dur - 1.2))
            bw = text_width(self.end_kicker, 46, "black") + 70
            ctx.save()
            ctx.translate(540, 1458)
            rrect(ctx, -bw / 2, -42, bw, 84, 42)
            fill_ink(ctx, YELLOW, 6, a)
            draw_text(ctx, self.end_kicker, 0, 0, 46, "black", INK, "cc", alpha=a)
            ctx.restore()

    def _actor(self, ctx, cid, b, gt, speaking, k):
        ch = self.chars.get(cid, {})
        look = ch.get("look", {})
        idle = {"emotion": ch.get("mood", "neutral"), "pose": b.get("pose", ch.get("idle_pose", "rest"))}
        st = director.state_at(self.plan["acts"].get(cid, []), gt, idle)
        bk = ease_out(prog(gt, st["t_pose"], st["t_pose"] + 0.22))
        pose = rig.blend_pose(st["prev_pose"], st["pose"], bk)
        talking = bool(speaking and speaking["speaker"] == cid)
        mouth = mouth_from_words(speaking["words"], gt) if talking else 0.0
        hop = 0.0
        if st["hop_t"] is not None and 0 <= gt - st["hop_t"] <= 0.36:
            u = (gt - st["hop_t"]) / 0.36
            hop = 70 * 4 * u * (1 - u)
        other = speaking["speaker"] if speaking and speaking["speaker"] != cid else None
        if other is None:
            others = [o for o in self.block if o != cid]
            other = others[0] if others else None
        look_x = 0.0 if other is None else (0.8 if self.block[other]["x"] > b["x"] else -0.8)
        blink = ((gt + k * 1.37) % 3.4) < 0.11
        rig.draw(ctx, look, b["x"], self._floor(cid), self._s(cid), gt, talking=talking, mouth=mouth,
                 emotion=st["emotion"], pose=pose, facing=b["facing"], look_x=look_x, blink=blink,
                 hop=hop, prop=b.get("prop"))


@layout("toon-chat")
class ToonChat(_Toon):
    """The team chat, full screen on a phone, with the reader's reaction in a bubble."""
    SIZE = 46

    def setup(self):
        super().setup()
        self.me = self.cfg.get("me")
        self.group = self.text("group", self.cfg.get("group", "Team"))
        self.set = sets.SETS[self.cfg.get("set", "office")]
        self.px0, self.py0, self.px1, self.py1 = 100, 540, 980, 1380
        self.maxw = (self.px1 - self.px0) * 0.7
        for l in self.lines:
            l["_wrap"] = wrap_words(l["words"], self.SIZE, self.maxw - 44, "semibold")
            l["_h"] = len(l["_wrap"]) * self.SIZE * 1.22 + 36 + (0 if l["speaker"] == self.me else 38)
        self.plan = {"sfx": [{"t": l["start"], "kind": "ding"} for l in self.lines]}

    def draw(self, ctx, t, dur):
        gt = t + self.t0
        ctx.save()
        ctx.translate(540, 960)
        ctx.scale(1.15, 1.15)
        ctx.translate(-540, -960)
        self.set.clock = clock_times(self.cfg.get("clock"))[0]
        self.set.back(ctx, gt)
        self.set.front(ctx, gt)
        ctx.restore()
        ctx.set_source_rgba(0.06, 0.05, 0.1, 0.55)
        ctx.paint()
        # phone
        x0, y0, x1, y1 = self.px0 - 30, self.py0 - 150, self.px1 + 30, self.py1 + 60
        rrect(ctx, x0, y0, x1 - x0, y1 - y0, 70)
        fill_ink(ctx, "#1C1F26", 10)
        rrect(ctx, self.px0, self.py0 - 120, self.px1 - self.px0, self.py1 - self.py0 + 150, 46)
        rgb(ctx, "#EFE7DC")
        ctx.fill()
        # header
        ctx.save()
        rrect(ctx, self.px0, self.py0 - 120, self.px1 - self.px0, 150, 46)
        ctx.clip()
        rgb(ctx, "#1F8A70")
        ctx.paint()
        ctx.restore()
        ctx.arc(self.px0 + 70, self.py0 - 45, 36, 0, 2 * math.pi)
        fill_ink(ctx, YELLOW, 5)
        draw_text(ctx, self.group[:1].upper(), self.px0 + 70, self.py0 - 45, 36, "black", INK, "cc")
        draw_text(ctx, self.group, self.px0 + 124, self.py0 - 66, 40, "black", "#FFFFFF", "lc")
        typing = [l for l in self.lines if l["start"] - 0.5 <= gt < l["start"]]
        status = (self.chars[typing[0]["speaker"]]["name"] + " is typing…") if typing else "online"
        draw_text(ctx, status, self.px0 + 124, self.py0 - 22, 28, "semibold", "#DFF5EE", "lc")
        # messages, newest at the bottom
        ctx.save()
        ctx.rectangle(self.px0, self.py0 + 30, self.px1 - self.px0, self.py1 - self.py0 - 30)
        ctx.clip()
        y = self.py1 - 20
        shown = [l for l in self.lines if gt >= l["start"]]
        for l in reversed(shown):
            y -= l["_h"]
            self._message(ctx, l, y, gt)
            y -= 18
            if y < self.py0:
                break
        ctx.restore()
        self._reaction(ctx, gt)
        self.chrome(ctx, gt, t)

    def _message(self, ctx, l, y, gt):
        mine = l["speaker"] == self.me
        c = self.chars[l["speaker"]]
        pa = ease_out(prog(gt, l["start"], l["start"] + 0.18))
        widths = [sum(text_width(w["text"], self.SIZE, "semibold") for w in ln) +
                  text_width(" ", self.SIZE, "semibold") * (len(ln) - 1) for ln in l["_wrap"]]
        bw = max(max(widths or [0]) + 44, (text_width(c["name"], 28, "black") + 44) if not mine else 0)
        bh = l["_h"]
        bx = self.px1 - 24 - bw if mine else self.px0 + 24
        ctx.save()
        ctx.translate(bx + bw / 2, y + bh)
        ctx.scale(0.85 + 0.15 * ease_back(prog(gt, l["start"], l["start"] + 0.25)),
                  0.85 + 0.15 * ease_back(prog(gt, l["start"], l["start"] + 0.25)))
        ctx.translate(-(bx + bw / 2), -(y + bh))
        rrect(ctx, bx, y, bw, bh, 24)
        fill_ink(ctx, "#D9FDD3" if mine else "#FFFFFF", 4, pa)
        ty = y + 18
        if not mine:
            draw_text(ctx, c["name"], bx + 22, ty, 28, "black", name_colour(c["look"]), "lt", alpha=pa)
            ty += 38
        for ln in l["_wrap"]:
            xx = bx + 22
            for w in ln:
                hot = w["start"] <= gt < w["end"] + 0.05
                xx += draw_text(ctx, w["text"], xx, ty, self.SIZE, "semibold", "#1F8A70" if hot else INK, "lt",
                                alpha=pa) + text_width(" ", self.SIZE, "semibold")
            ty += self.SIZE * 1.22
        ctx.restore()

    def _reaction(self, ctx, gt):
        """The reader (cfg `me`) watches the chat from a bubble in the corner."""
        if not self.me or self.me not in self.chars:
            return
        last = next((l for l in reversed(self.lines) if l["start"] <= gt), None)
        talking = bool(last and last["speaker"] == self.me and last["start"] <= gt <= last["end"])
        emo = "neutral"
        if last and last["speaker"] != self.me:
            emo = director.parse_tags(last.get("tags", [])).get("react", "deadpan")
        elif last:
            emo = director.parse_tags(last.get("tags", [])).get("emotion", "deadpan")
        cx, cy, r = 870, 1640, 130
        ctx.save()
        ctx.arc(cx, cy, r, 0, 2 * math.pi)
        ctx.clip()
        rgb(ctx, "#8FD3FF")
        ctx.paint()
        rig.draw(ctx, self.chars[self.me]["look"], cx, cy + 520 * 0.55, 0.55, gt, talking=talking,
                 mouth=mouth_from_words(last["words"], gt) if talking else 0.0, emotion=emo,
                 pose=rig.POSES["phone"], facing=-1, look_x=-0.8, prop="phone",
                 blink=(gt % 3.1) < 0.1)
        ctx.restore()
        ctx.arc(cx, cy, r, 0, 2 * math.pi)
        rgb(ctx, INK)
        ctx.set_line_width(9)
        ctx.stroke()
