"""Flat 2D characters drawn with cairo. Original designs from series.yaml `look:`."""
from __future__ import annotations

import math

from .draw import hex_rgb, rounded_rect


def _rgb(ctx, h, a=1.0):
    r, g, b = hex_rgb(h)
    ctx.set_source_rgba(r, g, b, a)


def mouth_open(t: float, talking: bool) -> float:
    return 0.25 + 0.75 * abs(math.sin(t * 2 * math.pi * 3.6)) if talking else 0.0


def blinking(t: float, seed: int) -> bool:
    return ((t + seed * 0.77) % 3.7) < 0.12


def draw(ctx, look: dict, cx: float, base: float, s: float, t: float = 0.0, talking: bool = False,
         seed: int = 0, deadpan: bool = False, head_only: bool = False) -> None:
    """Character centred at cx, shoulders resting on `base`, scale s (1.0 ≈ 380 px tall)."""
    if look.get("kind") == "spreadsheet":
        return _sheet(ctx, look, cx, base, s, t, talking, seed)
    mo = mouth_open(t, talking)
    bob = (6 * s * math.sin(t * 2 * math.pi * 3.6) ** 2) if talking else 2 * s * math.sin(t * 1.3 + seed)
    hy = base - 250 * s - bob          # head centre
    hr = 82 * s
    if not head_only:
        # body
        _rgb(ctx, look["shirt"])
        rounded_rect(ctx, cx - 120 * s, base - 150 * s - bob * 0.5, 240 * s, 170 * s, 70 * s)
        ctx.fill()
        _rgb(ctx, look["skin"])
        rounded_rect(ctx, cx - 26 * s, hy + hr - 20 * s, 52 * s, 60 * s, 10 * s)
        ctx.fill()
        _extras_body(ctx, look, cx, base, s, bob)
    style = look.get("hair_style", "short")
    _rgb(ctx, look["hair"])
    if style == "long":
        ctx.arc(cx, hy - 6 * s, hr * 1.12, math.pi, 2 * math.pi)
        ctx.fill()
        rounded_rect(ctx, cx - hr * 1.12, hy - 10 * s, hr * 2.24, hr * 1.55, 30 * s)
        ctx.fill()
    elif style == "bun":
        ctx.arc(cx, hy - hr * 1.05, hr * 0.42, 0, 2 * math.pi)
        ctx.fill()
    # head
    _rgb(ctx, look["skin"])
    ctx.arc(cx, hy, hr, 0, 2 * math.pi)
    ctx.fill()
    ctx.arc(cx - hr, hy + 8 * s, 14 * s, 0, 2 * math.pi)
    ctx.arc(cx + hr, hy + 8 * s, 14 * s, 0, 2 * math.pi)
    ctx.fill()
    _rgb(ctx, look["hair"])
    if style in ("short", "long", "bun"):
        ctx.arc(cx, hy - 4 * s, hr * 1.02, math.pi * 1.02, math.pi * 1.98)
        ctx.close_path()
        ctx.fill()
    elif style == "spiky":
        for k in range(-3, 4):
            x = cx + k * 24 * s
            ctx.move_to(x - 22 * s, hy - hr * 0.55)
            ctx.line_to(x, hy - hr * 1.35 + abs(k) * 6 * s)
            ctx.line_to(x + 22 * s, hy - hr * 0.55)
            ctx.close_path()
        ctx.fill()
    elif style == "bald":
        for side in (-1, 1):
            ctx.arc(cx + side * hr * 0.86, hy - 12 * s, 24 * s, 0, 2 * math.pi)
            ctx.fill()
    # face
    ey = hy - 6 * s
    _rgb(ctx, "#1A1A1A")
    for side in (-1, 1):
        ex = cx + side * 30 * s
        if blinking(t, seed) or deadpan:
            ctx.set_line_width(5 * s)
            ctx.move_to(ex - 11 * s, ey + (3 * s if deadpan else 0))
            ctx.line_to(ex + 11 * s, ey + (3 * s if deadpan else 0))
            ctx.stroke()
        else:
            ctx.save()
            ctx.translate(ex, ey)
            ctx.scale(1, 1.25)
            ctx.arc(0, 0, 8 * s, 0, 2 * math.pi)
            ctx.restore()
            ctx.fill()
    if deadpan:   # the look: flat brows
        ctx.set_line_width(5 * s)
        for side in (-1, 1):
            ctx.move_to(cx + side * 18 * s, ey - 22 * s)
            ctx.line_to(cx + side * 44 * s, ey - 22 * s)
        ctx.stroke()
    my = hy + 34 * s
    if mo > 0:
        _rgb(ctx, "#5A1E1E")
        ctx.save()
        ctx.translate(cx, my)
        ctx.scale(1, max(0.15, mo * 0.8))
        ctx.arc(0, 0, 20 * s, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
    else:
        ctx.set_line_width(5 * s)
        if deadpan:
            ctx.move_to(cx - 18 * s, my)
            ctx.line_to(cx + 18 * s, my)
        else:
            ctx.arc(cx, my - 12 * s, 20 * s, math.pi * 0.2, math.pi * 0.8)
        ctx.stroke()
    _extras_head(ctx, look, cx, hy, hr, s)


def _extras_head(ctx, look, cx, hy, hr, s):
    ex = look.get("extra", "none")
    if ex == "glasses_moustache":
        _rgb(ctx, "#1A1A1A")
        ctx.set_line_width(5 * s)
        for side in (-1, 1):
            ctx.arc(cx + side * 30 * s, hy - 6 * s, 20 * s, 0, 2 * math.pi)
            ctx.stroke()
        ctx.move_to(cx - 10 * s, hy - 6 * s)
        ctx.line_to(cx + 10 * s, hy - 6 * s)
        ctx.stroke()
        _rgb(ctx, look["hair"])
        ctx.save()
        ctx.translate(cx, hy + 22 * s)
        ctx.scale(1, 0.35)
        ctx.arc(0, 0, 34 * s, math.pi, 2 * math.pi)
        ctx.restore()
        ctx.fill()
    elif ex == "headset":
        _rgb(ctx, "#222831")
        ctx.set_line_width(9 * s)
        ctx.arc(cx, hy, hr + 8 * s, math.pi * 1.05, math.pi * 1.95)
        ctx.stroke()
        rounded_rect(ctx, cx + hr - 6 * s, hy - 10 * s, 22 * s, 40 * s, 8 * s)
        ctx.fill()
        ctx.set_line_width(5 * s)
        ctx.move_to(cx + hr + 4 * s, hy + 26 * s)
        ctx.curve_to(cx + hr, hy + 60 * s, cx + 40 * s, hy + 56 * s, cx + 20 * s, hy + 44 * s)
        ctx.stroke()


def _extras_body(ctx, look, cx, base, s, bob):
    if look.get("extra") == "lanyard":
        _rgb(ctx, "#FFFFFF", 0.9)
        ctx.set_line_width(5 * s)
        ctx.move_to(cx - 30 * s, base - 150 * s)
        ctx.line_to(cx, base - 70 * s)
        ctx.line_to(cx + 30 * s, base - 150 * s)
        ctx.stroke()
        rounded_rect(ctx, cx - 18 * s, base - 72 * s, 36 * s, 44 * s, 6 * s)
        ctx.fill()


def _sheet(ctx, look, cx, base, s, t, talking, seed):
    w, h = 260 * s, 300 * s
    x, y = cx - w / 2, base - h - 20 * s + (4 * s * math.sin(t * 9) if talking else 0)
    _rgb(ctx, look["shirt"])
    rounded_rect(ctx, x, y, w, h, 24 * s)
    ctx.fill()
    _rgb(ctx, "#FFFFFF", 0.95)
    rounded_rect(ctx, x + 16 * s, y + 16 * s, w - 32 * s, h - 32 * s, 10 * s)
    ctx.fill()
    _rgb(ctx, "#1E7B45", 0.35)
    ctx.set_line_width(2 * s)
    for k in range(1, 7):
        yy = y + 16 * s + k * (h - 32 * s) / 7
        ctx.move_to(x + 16 * s, yy)
        ctx.line_to(x + w - 16 * s, yy)
    for k in range(1, 4):
        xx = x + 16 * s + k * (w - 32 * s) / 4
        ctx.move_to(xx, y + 16 * s)
        ctx.line_to(xx, y + h - 16 * s)
    ctx.stroke()
    # face on the grid
    _rgb(ctx, "#1A1A1A")
    for side in (-1, 1):
        ctx.arc(cx + side * 40 * s, y + h * 0.42, 11 * s, 0, 2 * math.pi)
        ctx.fill()
    mo = mouth_open(t, talking)
    ctx.set_line_width(6 * s)
    if mo:
        ctx.save()
        ctx.translate(cx, y + h * 0.64)
        ctx.scale(1, max(0.2, mo))
        ctx.arc(0, 0, 22 * s, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
    else:
        ctx.arc(cx, y + h * 0.72, 28 * s, math.pi * 1.2, math.pi * 1.8)   # frown
        ctx.stroke()
    # loading spinner
    for k in range(8):
        a = k / 8 * 2 * math.pi + t * 4
        _rgb(ctx, "#1E7B45", 0.15 + 0.85 * k / 8)
        ctx.arc(x + w - 46 * s + 18 * s * math.cos(a), y + 46 * s + 18 * s * math.sin(a), 5 * s, 0, 2 * math.pi)
        ctx.fill()
