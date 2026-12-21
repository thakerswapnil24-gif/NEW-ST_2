"""Upload pack (upload.md) for manual upload in YouTube Studio. No API upload code
exists here by design, until a YouTube API project has passed audit."""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta

from . import finance
from .fmt import IST, inr, ist_str, literal_digits, render_template

DISCLAIMER = "Educational only. Not investment advice."
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def _t(template: str, facts: dict, typed: list) -> str:
    typed += literal_digits(template)
    return render_template(template, facts)[0]


def _mmss(s: float) -> str:
    s = int(s)
    return f"{s // 3600}:{s % 3600 // 60:02}:{s % 60:02}" if s >= 3600 else f"{s // 60}:{s % 60:02}"


def chapters(ep, facts, timeline, typed) -> list[str]:
    return [f"{_mmss(sc['start'])} {_t(ep.meta['scenes'][sc['id']].get('heading', sc['id']), facts, typed)}"
            for sc in timeline]


def part_of(ep) -> int:
    """Part number of a series episode (1 for a standalone video)."""
    try:
        return max(1, int(ep.meta["facts"].get("inputs", {}).get("part", 1)))
    except (TypeError, ValueError):
        return 1


def publish_slot(ep, channel: dict, now: datetime | None = None) -> datetime:
    key = (ep.series or {}).get("publish_slot") or ep.meta["format"]
    slot = channel["publish_slots"][key]
    times = slot.get("times") or [slot["time"]]
    hh, mm = map(int, times[min(part_of(ep), len(times)) - 1].split(":"))
    now = now or datetime.now(IST)
    try:
        d = max(date.fromisoformat(ep.date), now.date())
    except ValueError:
        d = now.date()
    for i in range(14):
        day = d + timedelta(days=i)
        dt = datetime(day.year, day.month, day.day, hh, mm, tzinfo=IST)
        if DAYS[day.weekday()] in slot["days"] and dt > now:
            return dt
    return datetime(d.year, d.month, d.day, hh, mm, tzinfo=IST)


def compose(ep, facts: dict, channel: dict, timeline: list[dict]) -> dict:
    meta = ep.meta
    model = meta["facts"]["model"]
    typed: list[str] = []
    titles = [_t(t, facts, typed) for t in meta["title_options"]]
    lines = [_t(meta.get("summary", ""), facts, typed).strip(), ""]
    chap = []
    if meta["format"] == "long":
        chap = chapters(ep, facts, timeline, typed)
        lines += ["Chapters"] + chap + [""]
    prod = channel.get("products", {}).get(meta.get("product", ""), None)
    if prod:
        lines += [f"{prod['name']} ({inr(prod['price_inr'])}): {prod['url']}", ""]
    if model in finance.ASSUMPTION_LABEL:
        lines += [render_template(finance.ASSUMPTION_LABEL[model], facts)[0],
                  "All figures are illustrative calculations from the inputs stated in the video."]
    if ep.series:
        lines += [f"{ep.series['name']}: {ep.series['tagline']}", ep.series["fictional_note"]]
    lines.append(DISCLAIMER)
    if meta["voice"] == "ai":
        lines.append("Voiceover is AI-generated.")
        if ep.series:
            chars = ep.series["characters"]
            ai = [chars[c]["name"] for c in dict.fromkeys(l["speaker"] for l in ep.lines)
                  if chars[c]["voice"] != "me"]
            me = [chars[c]["name"] for c in dict.fromkeys(l["speaker"] for l in ep.lines)
                  if chars[c]["voice"] == "me"]
            lines[-1] += f" AI voices: {', '.join(ai)}." + (f" {', '.join(me)}: real voice." if me else "")
    if meta["format"] == "short":
        lines += ["", "#shorts #officecomedy #corporatelife" if ep.series else "#shorts #personalfinance #moneymaths"]
    tags, seen = [], set()
    base_tags = [] if ep.series else channel.get("default_tags", [])
    for t in (base_tags + channel.get("pillar_tags", {}).get(meta["pillar"], [])
              + meta.get("tags", [])):
        if t.lower() not in seen and sum(len(x) + 1 for x in tags) + len(t) <= 480:
            tags.append(t)
            seen.add(t.lower())
    pinned = _t(meta.get("pinned_comment", ""), facts, typed).strip()
    slot = publish_slot(ep, channel)
    return {"title": titles[0], "alt_titles": titles[1:], "description": "\n".join(lines),
            "tags": tags, "pinned_comment": pinned, "chapters": chap,
            "publish_at": slot.isoformat(), "publish_at_ist": ist_str(slot),
            "literal_digits": sorted(set(typed))}


def write(ep, pack: dict, report: dict, out) -> None:
    status = report["status"]
    L = [f"# Upload pack: {ep.slug}", "",
         f"QA status: **{status}**" + ("" if status == "PASS" else " — do not upload until fixed (see qa.md)"), "",
         f"- Video: `{ep.slug}.mp4`",
         (f"- Captions: `{ep.slug}.srt` (Roman-script Hinglish: upload as Hindi subtitles). "
          "In Studio set the video language to Hindi."
          if (ep.series or {}).get("language") == "hinglish"
          else f"- Captions: `{ep.slug}.srt` (upload as English subtitles)"),
         "- Thumbnails: `thumbnail_a.png`, `thumbnail_b.png` (pick one, or A/B test with Studio's Test & Compare)",
         f"- Suggested publish time: **{pack['publish_at_ist']}** (default slot from channel.yaml; "
         "an assumption, not data — update it from YouTube Analytics once you have viewers)",
         "- Upload manually in YouTube Studio (no API upload until an API project passes YouTube's audit)."
         + (" AI voice: also check Studio's altered/synthetic content question." if ep.meta["voice"] == "ai" else ""),
         "",
         "## Title", "", pack["title"], ""]
    if pack["alt_titles"]:
        L += ["Alternatives:", ""] + [f"- {t}" for t in pack["alt_titles"]] + [""]
    L += ["## Description", "", "```", pack["description"], "```", "",
          "## Tags", "", "```", ", ".join(pack["tags"]), "```", "",
          "## Pinned comment", "", pack["pinned_comment"], ""]
    (out / "upload.md").write_text("\n".join(L), encoding="utf-8")
    (out / "upload.json").write_text(json.dumps(pack, indent=1, ensure_ascii=False))
