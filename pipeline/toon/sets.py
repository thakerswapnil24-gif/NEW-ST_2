"""Illustrated sets for the toon style, drawn in world units (1080 x 1920, the camera zooms in).

Each set has a back layer (walls, window, props) and an optional front layer (desk,
counter, cubicle wall) drawn over the characters. `floor` is where standing feet go.
"""
from __future__ import annotations

import math
import random

import cairo

from ..draw import draw_text
from .rig import INK, ellipse, fill_ink, rgb, rrect

W, H = 1080, 1920
FLOOR = 1600


def _grad(ctx, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for off, col in stops:
        from ..draw import hex_rgb
        g.add_color_stop_rgb(off, *hex_rgb(col))
    ctx.set_source(g)


def _wall(ctx, top, bottom, mid=1240):
    _grad(ctx, 0, 0, 0, mid, [(0, top), (1, bottom)])
    ctx.rectangle(0, 0, W, mid)
    ctx.fill()


def _wood_floor(ctx, y0=1240, base="#B98552", line="#9A6B3E"):
    _grad(ctx, 0, y0, 0, H, [(0, base), (1, "#8C5E33")])
    ctx.rectangle(0, y0, W, H - y0)
    ctx.fill()
    rgb(ctx, line, 0.55)
    ctx.set_line_width(4)
    for k, y in enumerate(range(y0 + 40, H, 70)):
        ctx.move_to(0, y)
        ctx.line_to(W, y)
        off = 160 if k % 2 else 0
        for x in range(off, W, 320):
            ctx.move_to(x, y - 70)
            ctx.line_to(x, y)
    ctx.stroke()
    rgb(ctx, INK, 0.85)
    ctx.set_line_width(8)
    ctx.move_to(0, y0)
    ctx.line_to(W, y0)
    ctx.stroke()


def _skyline(ctx, x, y, w, h, t, night=False):
    ctx.save()
    rrect(ctx, x, y, w, h, 6)
    ctx.clip()
    _grad(ctx, 0, y, 0, y + h, [(0, "#1B2B5A" if night else "#8FD3FF"), (1, "#F7B267" if night else "#DDF3FF")])
    ctx.paint()
    rng = random.Random(7)
    for layer, col in ((0, "#9BB7D4" if not night else "#2C3E66"), (1, "#6F8FB3" if not night else "#1E2B4A")):
        bx = x - 20
        while bx < x + w:
            bw = rng.randint(60, 120)
            bh = rng.randint(int(h * 0.25), int(h * (0.6 if layer else 0.8)))
            rgb(ctx, col)
            ctx.rectangle(bx, y + h - bh, bw, bh)
            ctx.fill()
            rgb(ctx, "#FFE8A3" if night else "#FFFFFF", 0.55 if night else 0.35)
            for wy in range(int(y + h - bh + 14), int(y + h - 10), 26):
                for wx in range(int(bx + 10), int(bx + bw - 14), 22):
                    if rng.random() < 0.55:
                        ctx.rectangle(wx, wy, 10, 12)
            ctx.fill()
            bx += bw + rng.randint(0, 12)
    # a slow cloud
    if not night:
        rgb(ctx, "#FFFFFF", 0.85)
        cx = x + (t * 12) % (w + 200) - 100
        for dx, r in ((0, 26), (30, 34), (64, 24)):
            ctx.arc(cx + dx, y + 70, r, 0, 2 * math.pi)
        ctx.fill()
    ctx.restore()


def _window(ctx, x, y, w, h, t, blinds=0.35, night=False):
    _skyline(ctx, x, y, w, h, t, night)
    # blinds
    rgb(ctx, "#F4F1EA")
    bh = h * blinds
    ctx.rectangle(x, y, w, bh)
    ctx.fill()
    rgb(ctx, "#D8D2C4")
    ctx.set_line_width(3)
    for yy in range(int(y + 14), int(y + bh), 16):
        ctx.move_to(x, yy)
        ctx.line_to(x + w, yy)
    ctx.stroke()
    rgb(ctx, INK)
    ctx.set_line_width(10)
    rrect(ctx, x, y, w, h, 6)
    ctx.stroke()
    ctx.set_line_width(8)
    ctx.move_to(x + w / 2, y)
    ctx.line_to(x + w / 2, y + h)
    ctx.stroke()
    rrect(ctx, x - 16, y + h, w + 32, 22, 6)
    fill_ink(ctx, "#E9E2D3", 6)


def _frame(ctx, x, y, w, h, kind="cert"):
    rrect(ctx, x, y, w, h, 4)
    fill_ink(ctx, "#C8A165", 6)
    rgb(ctx, "#FFFDF5")
    ctx.rectangle(x + 12, y + 12, w - 24, h - 24)
    ctx.fill()
    if kind == "cert":
        rgb(ctx, "#C0392B")
        ctx.arc(x + w / 2, y + h * 0.66, 13, 0, 2 * math.pi)
        ctx.fill()
        rgb(ctx, "#9AA3B5")
        ctx.set_line_width(4)
        for k in range(3):
            ctx.move_to(x + 24, y + 30 + k * 14)
            ctx.line_to(x + w - 24, y + 30 + k * 14)
        ctx.stroke()
    else:   # a chart that only goes up
        rgb(ctx, "#2EAD6B")
        ctx.set_line_width(6)
        ctx.move_to(x + 22, y + h - 26)
        ctx.line_to(x + w * 0.45, y + h * 0.55)
        ctx.line_to(x + w * 0.6, y + h * 0.65)
        ctx.line_to(x + w - 22, y + 24)
        ctx.stroke()


def _plant(ctx, x, floor, s=1.0, t=0.0):
    ctx.save()
    ctx.translate(x, floor)
    ctx.scale(s, s)
    sway = 0.03 * math.sin(t * 1.3)
    for k, (ang, ln) in enumerate(((-0.6, 170), (-0.25, 210), (0.1, 190), (0.45, 160), (-0.9, 120), (0.8, 130))):
        ctx.save()
        ctx.translate(0, -150)
        ctx.rotate(ang + sway)
        ctx.move_to(0, 0)
        ctx.curve_to(-34, -ln * 0.4, -20, -ln * 0.9, 0, -ln)
        ctx.curve_to(26, -ln * 0.8, 30, -ln * 0.3, 0, 0)
        fill_ink(ctx, "#3FA96B" if k % 2 else "#2E8B57", 5)
        ctx.restore()
    ctx.move_to(-70, -150)
    ctx.line_to(70, -150)
    ctx.line_to(52, 0)
    ctx.line_to(-52, 0)
    ctx.close_path()
    fill_ink(ctx, "#D9653B", 6)
    ctx.restore()


def _clock(ctx, x, y, r, t, hh=6, mm=58):
    ctx.arc(x, y, r, 0, 2 * math.pi)
    fill_ink(ctx, "#FFFFFF", 7)
    rgb(ctx, INK)
    for ang, ln, lw in ((2 * math.pi * (hh + mm / 60) / 12, r * 0.5, 8), (2 * math.pi * mm / 60, r * 0.78, 5)):
        ctx.set_line_width(lw)
        ctx.move_to(x, y)
        ctx.line_to(x + ln * math.sin(ang), y - ln * math.cos(ang))
        ctx.stroke()
    a = 2 * math.pi * (int(t) % 60) / 60
    rgb(ctx, "#E53935")
    ctx.set_line_width(3)
    ctx.move_to(x, y)
    ctx.line_to(x + r * 0.85 * math.sin(a), y - r * 0.85 * math.cos(a))
    ctx.stroke()


def _monitor(ctx, x, y, w=210, h=140, glow="#7FD1FF", t=0.0, back=False):
    rrect(ctx, x - w / 2, y - h, w, h, 10)
    fill_ink(ctx, "#2E3440", 6)
    if not back:
        rgb(ctx, glow)
        ctx.rectangle(x - w / 2 + 12, y - h + 12, w - 24, h - 24)
        ctx.fill()
        rgb(ctx, "#FFFFFF", 0.6)
        ctx.set_line_width(5)
        for k in range(3):
            ctx.move_to(x - w / 2 + 28, y - h + 36 + k * 26)
            ctx.line_to(x - w / 2 + 28 + (w - 70) * (0.5 + 0.5 * math.sin(k * 2.3 + t)), y - h + 36 + k * 26)
        ctx.stroke()
    ctx.rectangle(x - 14, y, 28, 30)
    fill_ink(ctx, "#4C566A", 5)
    rrect(ctx, x - 60, y + 26, 120, 16, 6)
    fill_ink(ctx, "#4C566A", 5)


def _desk(ctx, x0, x1, top, colour="#8B5A33", front_h=None):
    front_h = front_h or (H - top)
    rrect(ctx, x0, top, x1 - x0, 46, 10)
    fill_ink(ctx, "#A86F42", 8)
    ctx.rectangle(x0 + 20, top + 42, x1 - x0 - 40, front_h)
    fill_ink(ctx, colour, 8)
    rgb(ctx, "#6E4527", 0.8)
    ctx.set_line_width(5)
    mid = (x0 + x1) / 2
    ctx.move_to(mid, top + 70)
    ctx.line_to(mid, top + front_h)
    ctx.stroke()
    for xx in (mid - 60, mid + 60):
        ctx.arc(xx, top + 150, 9, 0, 2 * math.pi)
        rgb(ctx, "#E1C699")
        ctx.fill()


class Set:
    name = "set"
    floor = FLOOR
    desk_top = None           # world y of the desk top (props and the spreadsheet stand on it)
    slots = (300, 780)        # default x positions for the cast, left to right
    clock = (6, 58)           # wall-clock time shown; the scene's `clock:` sets it (layouts/toon.py)

    def back(self, ctx, t):
        raise NotImplementedError

    def front(self, ctx, t):
        pass


class Cabin(Set):
    """The finance head's cabin: skyline window, certificates, wall clock."""
    name = "cabin"
    desk_top = 1260
    slots = (290, 690)

    def back(self, ctx, t):
        _wall(ctx, "#F6E9D2", "#EBD6B5")
        rgb(ctx, "#D9BF95")
        ctx.rectangle(0, 1090, W, 150)
        ctx.fill()
        rgb(ctx, INK, 0.5)
        ctx.set_line_width(5)
        ctx.move_to(0, 1090)
        ctx.line_to(W, 1090)
        ctx.stroke()
        _window(ctx, 300, 470, 520, 420, t, blinds=0.32)
        _frame(ctx, 90, 520, 150, 120, "cert")
        _frame(ctx, 90, 680, 150, 120, "chart")
        _clock(ctx, 920, 560, 62, t, *self.clock)
        _wood_floor(ctx)
        _plant(ctx, 950, 1300, 0.95, t)
        # bookshelf
        rrect(ctx, 840, 700, 180, 380, 8)
        fill_ink(ctx, "#8B5A33", 7)
        for k, y in enumerate((800, 900, 1000)):
            rgb(ctx, INK)
            ctx.set_line_width(6)
            ctx.move_to(846, y)
            ctx.line_to(1014, y)
            ctx.stroke()
            for j, col in enumerate(("#E53935", "#3D7BFF", "#F4C542", "#2EAD6B", "#B07CFF")):
                if (j + k) % 3 == 2:
                    continue
                rrect(ctx, 856 + j * 30, y - 80 + (j % 2) * 10, 24, 78 - (j % 2) * 10, 3)
                fill_ink(ctx, col, 4)

    def front(self, ctx, t):
        _desk(ctx, 430, 1060, 1260)
        _monitor(ctx, 965, 1262, w=170, h=120, t=t)
        # desk phone, nameplate, files
        rrect(ctx, 520, 1222, 110, 44, 10)
        fill_ink(ctx, "#2E3440", 5)
        rrect(ctx, 530, 1196, 90, 30, 14)
        fill_ink(ctx, "#2E3440", 5)
        rrect(ctx, 620, 1216, 150, 50, 6)
        fill_ink(ctx, "#2B2B2B", 5)
        draw_text(ctx, "FINANCE HEAD", 695, 1241, 22, "black", "#F4C542", "cc")
        for k in range(3):
            rrect(ctx, 800 - k * 4, 1226 - k * 16, 80, 16, 3)
            fill_ink(ctx, ("#3D7BFF", "#F4C542", "#E53935")[k], 4)


class OpenOffice(Set):
    """Open-plan floor: whiteboard, sticky notes, cubicle wall in front."""
    name = "office"
    slots = (300, 760)

    def back(self, ctx, t):
        _wall(ctx, "#E3EEF7", "#CFE0EE")
        # ceiling lights
        for x in (180, 540, 900):
            rrect(ctx, x - 110, 120, 220, 28, 10)
            fill_ink(ctx, "#FFFFFF", 5)
            rgb(ctx, "#FFFFFF", 0.25)
            ctx.move_to(x - 110, 150)
            ctx.line_to(x + 110, 150)
            ctx.line_to(x + 200, 420)
            ctx.line_to(x - 200, 420)
            ctx.close_path()
            ctx.fill()
        _window(ctx, 640, 470, 380, 380, t, blinds=0.25)
        # whiteboard
        rrect(ctx, 60, 470, 520, 380, 10)
        fill_ink(ctx, "#FFFFFF", 9)
        draw_text(ctx, "MONTH-END CLOSE", 320, 530, 40, "black", "#E53935", "cc")
        rgb(ctx, "#3D7BFF")
        ctx.set_line_width(6)
        for k, ln in enumerate((300, 240, 340, 200)):
            ctx.move_to(130, 600 + k * 52)
            ctx.line_to(130 + ln, 600 + k * 52)
        ctx.stroke()
        rgb(ctx, "#2EAD6B")
        ctx.set_line_width(8)
        for k in range(4):
            ctx.move_to(92, 600 + k * 52)
            ctx.line_to(102, 612 + k * 52)
            ctx.line_to(118, 588 + k * 52)
        ctx.stroke()
        for k, (x, y, col) in enumerate(((470, 760, "#F4C542"), (520, 700, "#FF8FB1"), (420, 680, "#9BE7A4"))):
            ctx.save()
            ctx.translate(x, y)
            ctx.rotate(0.08 * (k - 1))
            ctx.rectangle(-30, -30, 60, 60)
            fill_ink(ctx, col, 4)
            ctx.restore()
        _clock(ctx, 540, 330, 54, t, *self.clock)
        _wood_floor(ctx, base="#9FA8B5", line="#8892A0")
        _plant(ctx, 70, 1310, 0.8, t)

    def front(self, ctx, t):
        rrect(ctx, -20, 1400, W + 40, 140, 8)
        fill_ink(ctx, "#5E81AC", 8)
        rrect(ctx, -20, 1390, W + 40, 26, 8)
        fill_ink(ctx, "#4C6A92", 6)
        rrect(ctx, 990, 1300, 70, 100, 8)    # a sad mug on the partition
        fill_ink(ctx, "#FFFFFF", 6)
        draw_text(ctx, ":(", 1025, 1350, 30, "black", INK, "cc")


class Workstation(OpenOffice):
    """Priya's own desk on the open floor: monitor with the spreadsheet, nameplate."""
    name = "desk"
    desk_top = 1270
    slots = (300, 800)

    def front(self, ctx, t):
        _desk(ctx, 470, 1110, 1270, colour="#A0714A")
        _monitor(ctx, 985, 1272, w=190, h=130, glow="#BFF0C9", t=t)
        rrect(ctx, 520, 1216, 170, 50, 6)
        fill_ink(ctx, "#2B2B2B", 5)
        draw_text(ctx, "PRIYA - FP&A", 605, 1241, 22, "black", "#2EC4A6", "cc")
        rrect(ctx, 700, 1214, 56, 52, 8)        # mug
        fill_ink(ctx, "#F4C542", 5)


class Pantry(Set):
    """The pantry: the coffee machine that is OUT OF ORDER, and the fun notice."""
    name = "pantry"
    desk_top = 1270
    slots = (610, 910)

    def back(self, ctx, t):
        _wall(ctx, "#FFF4E0", "#FCE3BD")
        rgb(ctx, "#FFFFFF", 0.7)
        ctx.set_line_width(3)
        for y in range(820, 1240, 60):
            ctx.move_to(0, y)
            ctx.line_to(W, y)
        for x in range(0, W, 60):
            ctx.move_to(x, 820)
            ctx.line_to(x, 1240)
        ctx.stroke()
        _window(ctx, 80, 430, 360, 330, t, blinds=0.2)
        # notice board
        rrect(ctx, 520, 430, 300, 230, 8)
        fill_ink(ctx, "#C8A165", 7)
        ctx.rectangle(540, 450, 260, 190)
        rgb(ctx, "#F7E7C4")
        ctx.fill()
        draw_text(ctx, "COMPULSORY", 670, 505, 34, "black", "#E53935", "cc")
        draw_text(ctx, "FUN FRIDAY", 670, 550, 34, "black", "#E53935", "cc")
        draw_text(ctx, "attendance tracked", 670, 600, 22, "semibold", "#5A5A5A", "cc")
        # fridge
        rrect(ctx, 880, 520, 180, 720, 16)
        fill_ink(ctx, "#E8EEF5", 8)
        rgb(ctx, INK)
        ctx.set_line_width(6)
        ctx.move_to(880, 780)
        ctx.line_to(1060, 780)
        ctx.stroke()
        _wood_floor(ctx, base="#D9C3A0", line="#BFA67F")

    def front(self, ctx, t):
        _desk(ctx, -30, 560, 1270, colour="#9C6B43")
        # coffee machine
        rrect(ctx, 150, 1000, 200, 272, 16)
        fill_ink(ctx, "#3B4252", 8)
        rrect(ctx, 180, 1030, 140, 90, 8)
        fill_ink(ctx, "#88C0D0", 5)
        rrect(ctx, 216, 1186, 70, 80, 6)
        fill_ink(ctx, "#FFFFFF", 5)
        ctx.save()
        ctx.translate(250, 1140)
        ctx.rotate(-0.06)
        rrect(ctx, -140, -34, 280, 68, 8)
        fill_ink(ctx, "#E53935", 6)
        draw_text(ctx, "OUT OF ORDER", 0, 0, 36, "black", "#FFFFFF", "cc")
        ctx.restore()


class ITDesk(Set):
    """IT corner: blinking server rack, cable spaghetti, the restart poster."""
    name = "it"
    desk_top = 1270
    slots = (330, 800)

    def back(self, ctx, t):
        _wall(ctx, "#2B3445", "#1F2735")
        rrect(ctx, 80, 460, 260, 780, 12)
        fill_ink(ctx, "#3B4252", 8)
        for k in range(10):
            y = 500 + k * 72
            rrect(ctx, 100, y, 220, 56, 6)
            fill_ink(ctx, "#2E3440", 4)
            for j in range(4):
                on = (math.sin(t * (3 + j) + k * 1.7) > 0.2)
                rgb(ctx, "#2EE59D" if on else "#145A41")
                ctx.arc(130 + j * 26, y + 28, 7, 0, 2 * math.pi)
                ctx.fill()
        # poster
        ctx.save()
        ctx.translate(690, 640)
        ctx.rotate(0.03)
        rrect(ctx, -230, -160, 460, 320, 10)
        fill_ink(ctx, "#F4C542", 8)
        draw_text(ctx, "HAVE YOU TRIED", 0, -60, 46, "black", INK, "cc")
        draw_text(ctx, "RESTARTING?", 0, 10, 62, "black", "#E53935", "cc")
        draw_text(ctx, "- IT Department", 0, 90, 30, "bold", INK, "cc")
        ctx.restore()
        # cables
        rgb(ctx, "#F4C542")
        ctx.set_line_width(8)
        ctx.move_to(320, 1100)
        ctx.curve_to(500, 1250, 420, 1000, 700, 1180)
        ctx.stroke()
        rgb(ctx, "#3D7BFF")
        ctx.move_to(320, 1000)
        ctx.curve_to(460, 900, 640, 1260, 900, 1160)
        ctx.stroke()
        _wood_floor(ctx, base="#4C566A", line="#434C5E")

    def front(self, ctx, t):
        _desk(ctx, 560, 1100, 1270, colour="#4C566A")
        _monitor(ctx, 1000, 1272, w=150, h=110, glow="#2EE59D", t=t)


SETS = {c.name: c() for c in (Cabin, OpenOffice, Workstation, Pantry, ITDesk)}
