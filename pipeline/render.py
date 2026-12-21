"""Frame rendering (cairo) -> one encoded file per scene -> ffmpeg concat demuxer -> mux."""
from __future__ import annotations

import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cairo

from . import captions as cap
from .draw import color, draw_text, ease_out, fit_size, prog, rounded_rect, set_brand, set_rgba
from .fmt import render_template
from .layouts import REGISTRY


def background(w: int, h: int) -> cairo.ImageSurface:
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, w * 0.3, h)
    g.add_color_stop_rgb(0, *color("bg"))
    g.add_color_stop_rgb(1, *color("bg2"))
    ctx.set_source(g)
    ctx.paint()
    r, gg, b = color("muted")
    ctx.set_source_rgba(r, gg, b, 0.06)
    for y in range(0, h, 48):
        for x in range(0, w, 48):
            ctx.arc(x + 24, y + 24, 2, 0, 6.2832)
            ctx.fill()
    return s


def draw_chrome(ctx, brand, fmt_name, w, h, assumption_text: str | None, t_scene: float,
                tag: str | None = None):
    f = brand["formats"][fmt_name]
    safe = f["safe"]
    tag = tag or brand["channel_tag"]
    if fmt_name == "short":
        x, y = safe["left"], safe["top"] + 10
        draw_text(ctx, tag, x, y, 34, "black", "accent", "lt")
        draw_text(ctx, brand["disclaimer"], x, y + 50, 30, "semibold", "muted", "lt")
        if assumption_text:
            a = ease_out(prog(t_scene, 0.1, 0.5))
            max_w = w - safe["left"] - safe["right"] + 100
            size = fit_size(assumption_text, max_w - 40, 30, "semibold", 20)
            set_rgba(ctx, "accent", 0.14 * a)
            rounded_rect(ctx, x - 12, y + 96, max_w, size + 22, 12)
            ctx.fill()
            draw_text(ctx, assumption_text, x + 8, y + 107, size, "semibold", "accent", "lt", alpha=a)
    else:
        draw_text(ctx, tag, safe["left"], safe["top"], 30, "black", "accent", "lt")
        draw_text(ctx, brand["disclaimer"], w - safe["right"], safe["top"], 28, "semibold", "muted", "rt")
        if assumption_text:
            a = ease_out(prog(t_scene, 0.1, 0.5))
            draw_text(ctx, assumption_text, safe["left"], 808, 28, "semibold", "accent", "lt", alpha=a)


class SceneRenderer:
    def __init__(self, job: dict):
        set_brand(job["brand"])
        self.job = job
        brand, fmt_name = job["brand"], job["format"]
        f = brand["formats"][fmt_name]
        self.w, self.h = f["size"]
        self.cbox, self.csize = tuple(f["caption_box"]), f["caption_size"]
        self.lay = REGISTRY[job["cfg"]["layout"]](job["scene"], job["cfg"], job["facts"],
                                                  tuple(f["visual_box"]), fmt_name, job.get("extra"))
        self.bg = background(self.w, self.h)
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.w, self.h)
        self.ctx = cairo.Context(self.surf)
        self.fps = job["fps"]
        self.dur = (job["f1"] - job["f0"]) / self.fps

    def frame(self, f: int) -> cairo.ImageSurface:
        job, ctx = self.job, self.ctx
        t = f / self.fps
        ts = t - job["f0"] / self.fps
        if getattr(self.lay, "full_bleed", False):   # the layout draws the whole frame; hard cuts
            self.lay.draw(ctx, ts, self.dur)
            self.surf.flush()
            return self.surf
        ctx.set_source_surface(self.bg, 0, 0)
        ctx.paint()
        draw_chrome(ctx, job["brand"], job["format"], self.w, self.h, job["assumption"], ts,
                    job.get("tag"))
        a = min(ease_out(prog(ts, 0, 0.2)), 1 - prog(ts, self.dur - 0.12, self.dur)) \
            if job["f1"] - job["f0"] > 12 else 1
        ctx.push_group()
        self.lay.draw(ctx, ts, self.dur)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(max(0.0, a))
        if self.lay.captions:
            cap.draw(ctx, job["cues"], t, self.cbox, self.csize)
        self.surf.flush()
        return self.surf


def _render_scene(job: dict) -> str:
    """Worker: render frames [f0, f1) of one scene and encode them."""
    r = SceneRenderer(job)
    fps = job["fps"]
    enc = subprocess.Popen(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
         "-s", f"{r.w}x{r.h}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium",
         "-crf", "18", "-pix_fmt", "yuv420p", "-g", str(fps * 2), "-r", str(fps), job["out"]],
        stdin=subprocess.PIPE)
    for f in range(job["f0"], job["f1"]):
        enc.stdin.write(bytes(r.frame(f).get_data()))
    enc.stdin.close()
    if enc.wait():
        raise RuntimeError(f"encoding scene {job['scene']} failed")
    return job["out"]


def scene_manifest(ep_meta: dict, facts: dict, brand: dict, model: str,
                   return_keys: set, assumption_tpl: str, extras: dict | None = None) -> tuple[list[dict], dict]:
    """Build every layout once (no drawing) to list on-screen items per scene."""
    set_brand(brand)
    fmt_name = ep_meta["format"]
    box = tuple(brand["formats"][fmt_name]["visual_box"])
    manifest, assumption = [], {}
    for sid, cfg in ep_meta["scenes"].items():
        if cfg["layout"] not in REGISTRY:
            raise ValueError(f"scene '{sid}': unknown layout '{cfg['layout']}' "
                             f"(have: {', '.join(sorted(REGISTRY))})")
        lay = REGISTRY[cfg["layout"]](sid, cfg, facts, box, fmt_name, (extras or {}).get(sid))
        manifest += lay.manifest
        if lay.keys_used() & return_keys:
            shown, used = render_template(assumption_tpl, facts)
            assumption[sid] = shown
            manifest.append({"scene": sid, "field": "assumption_label", "template": assumption_tpl,
                             "display": shown, "placeholders": used, "literal_digits": []})
    return manifest, assumption


def make_jobs(ep, facts, brand, timeline, cues, assumption, workdir: Path,
              extras: dict | None = None) -> list[dict]:
    fps = brand["fps"]
    tag = (ep.series or {}).get("tag")
    return [{"brand": brand, "format": ep.meta["format"], "fps": fps, "scene": sc["id"],
             "extra": (extras or {}).get(sc["id"]), "tag": tag,
             "cfg": ep.meta["scenes"][sc["id"]], "facts": facts,
             "f0": sc["f0"], "f1": sc["f1"], "assumption": assumption.get(sc["id"]),
             "cues": [c for c in cues if c["end"] > sc["f0"] / fps and c["start"] < sc["f1"] / fps],
             "out": str(workdir / f"scene_{i:02d}_{sc['id']}.mp4")}
            for i, sc in enumerate(timeline)]


def render_video(ep, facts: dict, brand: dict, timeline: list[dict], cues: list[dict],
                 assumption: dict, audio: Path, out_mp4: Path, workdir: Path, workers: int = 4,
                 extras: dict | None = None) -> None:
    jobs = make_jobs(ep, facts, brand, timeline, cues, assumption, workdir, extras)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        files = list(ex.map(_render_scene, jobs))
    lst = workdir / "concat.txt"
    lst.write_text("".join(f"file '{Path(f).name}'\n" for f in files))
    silent = workdir / "video_silent.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-c", "copy", str(silent)], check=True)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(silent), "-i", str(audio),
                    "-map", "0:v", "-map", "1:a", "-c", "copy", "-shortest", "-movflags", "+faststart",
                    str(out_mp4)], check=True)
