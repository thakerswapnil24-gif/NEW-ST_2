"""Thumbnails: 1280x720, big number + 3-4 word hook, two variants."""
from __future__ import annotations

import math

import cairo

from .draw import color, draw_text, fit_size, rounded_rect, set_brand, set_rgba
from . import finance
from .fmt import literal_digits, render_template

W, H = 1280, 720


def _rec(field, template, facts):
    shown, used = render_template(template, facts)
    return shown, {"scene": "thumbnail", "field": field, "template": template, "display": shown,
                   "placeholders": used, "literal_digits": literal_digits(template)}


def _curve(ctx, x0, y0, x1, y1, col, width):
    ctx.move_to(x0, y0)
    for i in range(1, 41):
        f = i / 40
        ctx.line_to(x0 + (x1 - x0) * f, y0 - (y0 - y1) * (math.expm1(3 * f) / math.expm1(3)))
    set_rgba(ctx, col)
    ctx.set_line_width(width)
    ctx.set_line_cap(1)
    ctx.stroke()


def make(ep, facts: dict, brand: dict, out) -> dict:
    set_brand(brand)
    t = ep.meta["thumbnail"]
    hooks = t["hooks"] if len(t["hooks"]) > 1 else t["hooks"] * 2
    number, rec_n = _rec("thumb.number", t["number"], facts)
    manifest = [rec_n]
    model = ep.meta["facts"]["model"]
    note = ""
    if {p["key"] for p in rec_n["placeholders"]} & finance.RETURN_DEPENDENT.get(model, set()):
        note, rec_a = _rec("thumb.assumption", finance.ASSUMPTION_SHORT[model], facts)
        manifest.append(rec_a)
    files = []
    for v, hook_tpl in zip("ab", hooks[:2]):
        hook, rec_h = _rec(f"thumb_{v}.hook", hook_tpl, facts)
        manifest.append(rec_h)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(s)
        if v == "a":
            g = cairo.LinearGradient(0, 0, W, H)
            g.add_color_stop_rgb(0, *color("bg"))
            g.add_color_stop_rgb(1, *color("bg2"))
            ctx.set_source(g)
            ctx.paint()
            _curve(ctx, 760, 640, 1220, 120, "accent2", 26)
            ns = fit_size(number, 760, 230)
            draw_text(ctx, hook, 70, 90, fit_size(hook, 1100, 96, "black"), "black", "text", "lt")
            draw_text(ctx, number, 70, 430, ns, "black", "accent", "lc", stroke=6)
            set_rgba(ctx, "accent")
            rounded_rect(ctx, 70, 600, 260, 18, 9)
            ctx.fill()
        else:
            ctx.set_source_rgb(*color("accent"))
            ctx.paint()
            _curve(ctx, 60, 700, 1240, 640, "bg2", 14)   # stays below the number and note
            set_rgba(ctx, "bg")
            rounded_rect(ctx, 60, 70, 1160, 150, 28)
            ctx.fill()
            draw_text(ctx, hook, 640, 145, fit_size(hook, 1060, 90, "black"), "black", "accent", "cc")
            draw_text(ctx, number, 640, 420, fit_size(number, 1120, 240), "black", "bg", "cc")
        if note:
            if v == "a":
                draw_text(ctx, note, W - 40, H - 30, 26, "semibold", "muted", "rb")
            else:
                draw_text(ctx, note, W / 2, 575, 28, "semibold", "bg", "ct")
        p = out / f"thumbnail_{v}.png"
        s.write_to_png(str(p))
        files.append(p.name)
    return {"files": files, "manifest": manifest}
