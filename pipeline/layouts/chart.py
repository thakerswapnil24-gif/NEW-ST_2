"""line-chart and bar-chart: series from the computed facts, animated in."""
from __future__ import annotations

import math

from .. import fmt
from ..draw import (draw_text, ease_back, ease_in_out, ease_out, prog, rounded_rect,
                    set_rgba, text_width)
from .base import Layout, layout


def nice_ticks(vmax: float, n: int = 4) -> list[float]:
    raw = vmax / n
    mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    top = math.ceil(vmax / step) * step
    return [i * step for i in range(int(round(top / step)) + 1)]


def tick_label(v: float) -> str:
    return "\u20b90" if v == 0 else fmt.compact(v, 1)


class _Chart(Layout):
    def setup(self):
        c = self.cfg
        short = self.format == "short"
        self.fs = 34 if short else 30
        self.title = self.text("title", c.get("title"))
        self.xs = [float(v) for v in self.facts[c["x"]]]
        self.record(f"series:{c['x']}", key=c["x"], values=self.xs)
        self.sers = [{**s, "values": self.series(s["key"])} for s in c["series"]]
        vmax = max(max(s["values"]) for s in self.sers)
        self.ticks = nice_ticks(vmax, 4)
        self.tick_labels = [tick_label(v) for v in self.ticks]
        for v, lab in zip(self.ticks, self.tick_labels):
            self.record("axis_y", tick=v, display=lab, series_max=vmax)
        self.callouts = []
        for i, co in enumerate(c.get("callouts", [])):
            at = float(self.facts[co["at"]])
            idx = self.xs.index(at)
            ser = next(s for s in self.sers if s["key"] == co["series"])
            self.callouts.append({"idx": idx, "value": ser["values"][idx],
                                  "text": self.text(f"callout{i}", co["text"]), "color": ser.get("color", "accent")})
        # plot rectangle
        self.top = self.y0 + (150 if short else 120)
        ylab_w = max(text_width(l, self.fs, "semibold") for l in self.tick_labels) + 24
        self.px0 = self.x0 + ylab_w
        self.px1 = self.x1 - (30 if short else 60)
        self.py0 = self.top + 70
        self.py1 = self.y1 - 70
        self.x_ticks = [x for x in self.xs if x % 5 == 0]
        for x in self.x_ticks:
            self.record("axis_x", tick=x, display=str(int(x)))

    def X(self, x):
        return self.px0 + (x - self.xs[0]) / (self.xs[-1] - self.xs[0]) * (self.px1 - self.px0)

    def Y(self, v):
        return self.py1 - v / self.ticks[-1] * (self.py1 - self.py0)

    def frame(self, ctx, t):
        a = ease_out(prog(t, 0, 0.4))
        draw_text(ctx, self.title, self.x0, self.y0, 56 if self.format == "short" else 48,
                  "bold", "text", "lt", alpha=a)
        # legend
        lx = self.x0
        for s in self.sers:
            set_rgba(ctx, s.get("color", "accent"), a)
            rounded_rect(ctx, lx, self.top + 8, 30, 14, 7)
            ctx.fill()
            lx += 42
            lx += draw_text(ctx, s["label"], lx, self.top + 15, self.fs, "semibold", "muted", "lc", alpha=a) + 36
        # grid + y labels
        for v, lab in zip(self.ticks, self.tick_labels):
            y = self.Y(v)
            set_rgba(ctx, "muted", 0.18 * a)
            ctx.set_line_width(2)
            ctx.move_to(self.px0, y)
            ctx.line_to(self.px1, y)
            ctx.stroke()
            draw_text(ctx, lab, self.px0 - 16, y, self.fs, "semibold", "muted", "rc", alpha=a)
        for x in self.x_ticks:
            draw_text(ctx, str(int(x)), self.X(x), self.py1 + 16, self.fs, "semibold", "muted", "ct", alpha=a)
        draw_text(ctx, self.cfg.get("x_label", ""), self.px1, self.py1 + 16 + self.fs + 8,
                  self.fs - 4, "regular", "muted", "rt", alpha=a)

    def draw_callout(self, ctx, x, y, text, col, p):
        if p <= 0:
            return
        set_rgba(ctx, col)
        ctx.arc(x, y, 12 * ease_back(p), 0, 2 * math.pi)
        ctx.fill()
        size = 44 if self.format == "short" else 40
        w = text_width(text, size, "black") + 36
        h = size + 28
        bx = min(max(x - w / 2, self.x0), self.x1 - w)
        by = y - h - 28
        if by < self.py0 - 10:          # too close to the legend: sit left of the point
            bx, by = x - w - 28, y - h / 2 + 30
        ctx.save()
        set_rgba(ctx, "bg", 0.92 * p)
        rounded_rect(ctx, bx, by, w, h, 16)
        ctx.fill_preserve()
        set_rgba(ctx, col, p)
        ctx.set_line_width(3)
        ctx.stroke()
        ctx.restore()
        draw_text(ctx, text, bx + w / 2, by + h / 2, size, "black", "text", "cc", alpha=p)


@layout("line-chart")
class LineChart(_Chart):
    def draw(self, ctx, t, dur):
        self.frame(ctx, t)
        p = ease_in_out(prog(t, 0.4, 0.4 + min(5.0, dur * 0.6)))
        xmax = self.xs[0] + p * (self.xs[-1] - self.xs[0])
        for s in reversed(self.sers):
            pts = [(self.X(x), self.Y(v)) for x, v in zip(self.xs, s["values"]) if x <= xmax]
            k = len(pts)
            if k < len(self.xs) and k >= 1:
                x0, x1 = self.xs[k - 1], self.xs[k]
                f = (xmax - x0) / (x1 - x0)
                v = s["values"][k - 1] + f * (s["values"][k] - s["values"][k - 1])
                pts.append((self.X(xmax), self.Y(v)))
            if len(pts) < 2:
                continue
            main = s is self.sers[0]
            if main:   # soft area fill under the main series
                ctx.move_to(pts[0][0], self.py1)
                for x, y in pts:
                    ctx.line_to(x, y)
                ctx.line_to(pts[-1][0], self.py1)
                ctx.close_path()
                set_rgba(ctx, s.get("color", "accent"), 0.16)
                ctx.fill()
            ctx.move_to(*pts[0])
            for x, y in pts[1:]:
                ctx.line_to(x, y)
            set_rgba(ctx, s.get("color", "accent"))
            ctx.set_line_width(10 if main else 6)
            ctx.set_line_cap(1)
            ctx.set_line_join(1)
            ctx.stroke()
        for co in self.callouts:
            x = self.xs[co["idx"]]
            cp = ease_out(prog(xmax, x - 0.001, x + (self.xs[-1] - self.xs[0]) * 0.08)) if x < self.xs[-1] \
                else ease_out(prog(t, 0.4 + min(5.0, dur * 0.6), 0.9 + min(5.0, dur * 0.6)))
            self.draw_callout(ctx, self.X(x), self.Y(co["value"]), co["text"], co["color"], cp)


@layout("bar-chart")
class BarChart(_Chart):
    """Bars for the first series; the second series (if any) drawn as an inner bar."""

    def setup(self):
        super().setup()
        every = int(self.cfg.get("every", 1))
        self.idx = [i for i, x in enumerate(self.xs) if x > self.xs[0] and (x - self.xs[0]) % every == 0]

    def X(self, x):   # bars sit in slots, not on the axis ends
        i = self.xs.index(x)
        pos = self.idx.index(i) if i in self.idx else 0
        slot = (self.px1 - self.px0) / max(1, len(self.idx))
        return self.px0 + slot * (pos + 0.5)

    def draw(self, ctx, t, dur):
        self.x_ticks = [self.xs[i] for i in self.idx]
        self.frame(ctx, t)
        n = len(self.idx)
        slot = (self.px1 - self.px0) / max(1, n)
        span = min(4.0, dur * 0.5)
        for k, i in enumerate(self.idx):
            p = ease_out(prog(t, 0.4 + span * k / n, 0.4 + span * (k + 1) / n + 0.3))
            cx = self.X(self.xs[i])
            for j, s in enumerate(self.sers[:2]):
                bw = slot * (0.62 if j == 0 else 0.34)
                v = s["values"][i] * p
                set_rgba(ctx, s.get("color", "accent"))
                rounded_rect(ctx, cx - bw / 2, self.Y(v), bw, self.py1 - self.Y(v), 8)
                ctx.fill()
        for co in self.callouts:
            i = co["idx"]
            k = self.idx.index(i) if i in self.idx else n - 1
            cp = ease_out(prog(t, 0.4 + span * (k + 1) / n + 0.2, 0.4 + span * (k + 1) / n + 0.6))
            self.draw_callout(ctx, self.X(self.xs[i]), self.Y(co["value"]), co["text"], co["color"], cp)
