"""comparison: two figures side by side, bars to scale, optional footer line."""
from __future__ import annotations

from ..draw import draw_text, ease_out, fit_size, prog, rounded_rect, set_rgba
from .base import Layout, layout


@layout("comparison")
class Comparison(Layout):
    def setup(self):
        self.sides = []
        for side in ("left", "right"):
            c = self.cfg[side]
            self.sides.append({
                "label": self.text(f"{side}.label", c["label"]),
                "text": self.text(f"{side}.text", c["text"]),
                "value": float(self.facts[c["value"]]),
                "color": c.get("color", "accent"),
            })
            self.record(f"{side}.bar", key=c["value"], value=float(self.facts[c["value"]]))
        self.footer = self.text("footer", self.cfg.get("footer"))
        short = self.format == "short"
        col_w = self.w / 2
        self.size_val = min(fit_size(s["text"], col_w * 0.9, 96 if short else 88) for s in self.sides)
        self.size_lab = 44 if short else 40
        self.vmax = max(s["value"] for s in self.sides)

    def draw(self, ctx, t, dur):
        short = self.format == "short"
        base_y = self.y1 - (150 if self.footer else 40)
        top_y = self.y0 + 230
        col_w = self.w / 2
        for k, s in enumerate(self.sides):
            start = 0.2 + 0.9 * k
            p = ease_out(prog(t, start, start + 0.9))
            cx = self.x0 + col_w * (k + 0.5)
            h = (base_y - top_y) * s["value"] / self.vmax * p
            bw = col_w * (0.55 if short else 0.4)
            set_rgba(ctx, s["color"])
            rounded_rect(ctx, cx - bw / 2, base_y - h, bw, h, 18)
            ctx.fill()
            a = ease_out(prog(t, start, start + 0.5))
            draw_text(ctx, s["label"], cx, self.y0 + 20, self.size_lab, "semibold", "muted", "ct", alpha=a)
            draw_text(ctx, s["text"], cx, base_y - h - 20, self.size_val, "black",
                      "text" if k == 0 else "accent", "cb", alpha=ease_out(prog(t, start + 0.4, start + 0.9)))
        set_rgba(ctx, "muted", 0.35)
        ctx.set_line_width(3)
        ctx.move_to(self.x0, base_y)
        ctx.line_to(self.x1, base_y)
        ctx.stroke()
        if self.footer:
            fa = ease_out(prog(t, 2.0, 2.5))
            draw_text(ctx, self.footer, (self.x0 + self.x1) / 2, base_y + 50, 60 if short else 52,
                      "black", "accent", "ct", alpha=fa)
