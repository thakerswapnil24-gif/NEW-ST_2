"""Layout base class. A layout turns one scene's config into frames, and records
every figure it puts on screen in `self.manifest` for QA."""
from __future__ import annotations

from ..fmt import literal_digits, render_template

REGISTRY: dict[str, type] = {}


def layout(name: str):
    def wrap(cls):
        cls.name = name
        REGISTRY[name] = cls
        return cls
    return wrap


class Layout:
    name = "base"
    captions = True          # burn the caption track over this layout

    def __init__(self, scene_id: str, cfg: dict, facts: dict, box: tuple, fmt_name: str,
                 extra: dict | None = None):
        self.scene_id, self.cfg, self.facts = scene_id, cfg, facts
        self.extra = extra or {}
        self.x0, self.y0, self.x1, self.y1 = box
        self.w, self.h = self.x1 - self.x0, self.y1 - self.y0
        self.format = fmt_name
        self.manifest: list[dict] = []
        self.setup()

    # --- helpers ---
    def text(self, field: str, template: str | None) -> str:
        """Fill a template from facts and record it as an on-screen item."""
        if not template:
            return ""
        shown, used = render_template(str(template), self.facts)
        self.manifest.append({"scene": self.scene_id, "field": field, "template": str(template),
                              "display": shown, "placeholders": used,
                              "literal_digits": literal_digits(str(template))})
        return shown

    def record(self, field: str, **data):
        self.manifest.append({"scene": self.scene_id, "field": field, **data})

    def series(self, key: str) -> list[float]:
        vals = [float(v) for v in self.facts[key]]
        self.record(f"series:{key}", key=key, values=vals)
        return vals

    def keys_used(self) -> set[str]:
        ks = set()
        for m in self.manifest:
            ks |= {p["key"] for p in m.get("placeholders", [])}
            if "key" in m:
                ks.add(m["key"])
        return ks

    # --- to implement ---
    def setup(self):
        pass

    def draw(self, ctx, t: float, dur: float):
        raise NotImplementedError
