"""Drawing helpers: cairo for shapes, Pillow for text (with per-glyph font fallback,
since Inter has no ₹ glyph), composited onto cairo surfaces."""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import cairo
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
_BRAND: dict = {}


def set_brand(brand: dict) -> None:
    _BRAND.clear()
    _BRAND.update(brand)


def hex_rgb(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def color(name_or_hex: str) -> tuple[float, float, float]:
    c = _BRAND.get("colors", {}).get(name_or_hex, name_or_hex)
    return hex_rgb(c)


def _font_path(weight: str) -> str:
    return str(ROOT / _BRAND["fonts"][weight])


@lru_cache(maxsize=None)
def _cmap(path: str) -> frozenset:
    return frozenset(TTFont(path, lazy=True).getBestCmap().keys())


@lru_cache(maxsize=None)
def _pil_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def _runs(text: str, weight: str) -> list[tuple[str, str]]:
    main = _font_path(weight)
    fb = _font_path("fallback_bold" if weight in ("bold", "black", "semibold") else "fallback")
    have = _cmap(main)
    runs: list[tuple[str, str]] = []
    for ch in text:
        p = main if (ord(ch) in have or ch == " ") else fb
        if runs and runs[-1][1] == p:
            runs[-1] = (runs[-1][0] + ch, p)
        else:
            runs.append((ch, p))
    return runs


def text_width(text: str, size: int, weight: str = "bold") -> float:
    return sum(_pil_font(p, size).getlength(s) for s, p in _runs(text, weight))


@lru_cache(maxsize=4096)
def text_surface(text: str, size: int, weight: str = "bold", fill: str = "text",
                 stroke: int = 0, stroke_fill: str = "caption_stroke") -> tuple[cairo.ImageSurface, int, int]:
    """Rendered text as a cairo surface. Returns (surface, width, ascent)."""
    runs = _runs(text, weight)
    asc = max(_pil_font(p, size).getmetrics()[0] for _, p in runs)
    desc = max(_pil_font(p, size).getmetrics()[1] for _, p in runs)
    w = int(math.ceil(sum(_pil_font(p, size).getlength(s) for s, p in runs))) + 2 * stroke + 2
    h = asc + desc + 2 * stroke + 2
    img = Image.new("RGBA", (max(1, w), max(1, h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rgb = tuple(int(c * 255) for c in color(fill))
    srgb = tuple(int(c * 255) for c in color(stroke_fill))
    x = stroke + 1
    for s, p in runs:
        f = _pil_font(p, size)
        d.text((x, stroke + asc), s, font=f, fill=rgb + (255,), anchor="ls",
               stroke_width=stroke, stroke_fill=srgb + (255,))
        x += f.getlength(s)
    a = np.asarray(img, dtype=np.uint16)
    alpha = a[..., 3:4]
    bgra = np.empty((h, w, 4), dtype=np.uint8)
    bgra[..., 0] = (a[..., 2] * alpha[..., 0] // 255)
    bgra[..., 1] = (a[..., 1] * alpha[..., 0] // 255)
    bgra[..., 2] = (a[..., 0] * alpha[..., 0] // 255)
    bgra[..., 3] = alpha[..., 0]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, stride), dtype=np.uint8)
    buf[:, : w * 4] = bgra.reshape(h, w * 4)
    surf = cairo.ImageSurface.create_for_data(bytearray(buf.tobytes()), cairo.FORMAT_ARGB32, w, h, stride)
    return surf, w, stroke + asc


def draw_text(ctx: cairo.Context, text: str, x: float, y: float, size: int, weight: str = "bold",
              fill: str = "text", anchor: str = "lt", alpha: float = 1.0, scale: float = 1.0,
              stroke: int = 0) -> float:
    """anchor: [l|c|r][t|c|b|s] (s = baseline). Returns drawn width."""
    if not text or alpha <= 0:
        return 0.0
    surf, w, asc = text_surface(text, size, weight, fill, stroke)
    h = surf.get_height()
    ox = {"l": 0, "c": w / 2, "r": w}[anchor[0]]
    oy = {"t": 0, "b": h, "s": asc, "c": h / 2}[anchor[1]]
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    ctx.set_source_surface(surf, -ox, -oy)
    ctx.paint_with_alpha(max(0.0, min(1.0, alpha)))
    ctx.restore()
    return w * scale


def fit_size(text: str, max_w: float, start: int, weight: str = "black", min_size: int = 24) -> int:
    s = start
    while s > min_size and text_width(text, s, weight) > max_w:
        s -= 4
    return s


def rounded_rect(ctx, x, y, w, h, r):
    r = max(0, min(r, w / 2, h / 2))
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def set_rgba(ctx, name: str, a: float = 1.0):
    r, g, b = color(name)
    ctx.set_source_rgba(r, g, b, a)


# ---------- easing ----------

def clamp01(x: float) -> float:
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def prog(t: float, a: float, b: float) -> float:
    return clamp01((t - a) / (b - a)) if b > a else float(t >= a)


def ease_out(x: float) -> float:
    return 1 - (1 - clamp01(x)) ** 3


def ease_in_out(x: float) -> float:
    x = clamp01(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_back(x: float, s: float = 1.4) -> float:
    x = clamp01(x) - 1
    return x * x * ((s + 1) * x + s) + 1
