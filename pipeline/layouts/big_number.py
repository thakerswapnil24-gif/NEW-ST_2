"""big-number: one hero figure revealed with a small line above and below."""
from __future__ import annotations

from ..draw import draw_text, ease_back, ease_out, fit_size, prog, rounded_rect, set_rgba
from .base import Layout, layout


@layout("big-number")
class BigNumber(Layout):
    def setup(self):
        c = self.cfg
        self.above = self.text("above", c.get("above"))
        self.number = self.text("number", c["number"])
        self.below = self.text("below", c.get("below"))
        short = self.format == "short"
        self.size_num = fit_size(self.number, self.w * 0.92, 300 if short else 260)
        self.size_small = 52 if short else 48
        self.size_below = 60 if short else 54

    def draw(self, ctx, t, dur):
        cx = (self.x0 + self.x1) / 2
        cy = (self.y0 + self.y1) / 2
        a1 = ease_out(prog(t, 0.0, 0.4))
        draw_text(ctx, self.above, cx, cy - self.size_num * 0.75 - 20 * (1 - a1), self.size_small,
                  "semibold", "muted", "cb", alpha=a1)
        p = prog(t, 0.15, 0.75)
        draw_text(ctx, self.number, cx, cy, self.size_num, "black", "accent", "cc",
                  alpha=ease_out(p * 1.6), scale=0.82 + 0.18 * ease_back(p))
        # accent rule under the number
        bar = ease_out(prog(t, 0.45, 0.95)) * min(self.w * 0.5, 420)
        set_rgba(ctx, "accent", 0.9)
        rounded_rect(ctx, cx - bar / 2, cy + self.size_num * 0.66, bar, 10, 5)
        ctx.fill()
        a3 = ease_out(prog(t, 0.55, 1.0))
        draw_text(ctx, self.below, cx, cy + self.size_num * 0.66 + 50 + 20 * (1 - a3),
                  self.size_below, "bold", "text", "ct", alpha=a3)
