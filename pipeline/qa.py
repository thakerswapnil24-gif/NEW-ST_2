"""QA: re-compute every figure independently and compare with what is on screen,
plus audio loudness, duration, captions, skipped lines and content rules.
Writes out/qa.md and out/qa.json. Status is PASS or FAIL."""
from __future__ import annotations

import json
import re
import subprocess
from datetime import date, timedelta
from pathlib import Path

from . import audio, hinglish, qa_models, qa_numbers
from .layouts import REGISTRY

DISCLAIMER = "Educational only. Not investment advice."
BANNED_TOPICS = [r"\btax(es|ed|ation)?\b", r"\bgst\b", r"\bbudget\b", r"\brbi\b", r"\brepo rate\b",
                 r"\bsebi\b", r"\bregulat\w*", r"\bgovernment\b", r"\bministry\b", r"\bpolicy rate\b"]
BUY_SELL = [r"\b(buy|sell|accumulate|exit)\b[^.]{0,40}\b(stocks?|shares?|funds?|etfs?|ipos?|units)\b",
            r"\btarget price\b", r"\bstop[- ]?loss\b", r"\bmultibagger\b", r"\bstrong buy\b"]
UNVERIFIED_OK = re.compile(r"^[\W_]*$")


class Report:
    def __init__(self):
        self.checks: list[dict] = []
        self.sections: dict[str, list] = {}

    def add(self, area: str, name: str, ok: bool | None, detail: str = ""):
        """ok: True PASS, False FAIL, None WARN."""
        self.checks.append({"area": area, "check": name,
                            "result": "PASS" if ok else ("WARN" if ok is None else "FAIL"),
                            "detail": detail})

    @property
    def status(self) -> str:
        return "FAIL" if any(c["result"] == "FAIL" for c in self.checks) else "PASS"


def probe(path: Path) -> dict:
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True, check=True)
    js = json.loads(p.stdout)
    st = js["streams"][0]
    num, den = st["r_frame_rate"].split("/")
    return {"width": st["width"], "height": st["height"], "fps": float(num) / float(den),
            "duration": float(js["format"]["duration"])}


def _close(a: float, b: float) -> bool:
    return abs(a - b) <= 1e-6 * max(1.0, abs(a), abs(b))


def check_figures(r: Report, facts: dict, model: str, manifest: list[dict]):
    qa = qa_models.MODELS[model](facts_inputs(facts, model))
    kinds = qa_numbers.KINDS.get(model, {"return_dependent": []})
    # 1. model cross-check (closed form vs month-by-month)
    bad = [k for k, v in qa.items() if k in facts and isinstance(v, (int, float))
           and not _close(float(v), float(facts[k]))]
    r.add("figures", "Pipeline maths = independent re-computation", not bad,
          "all scalar values agree" if not bad else f"differ: {', '.join(bad)}")
    rows = []
    fails = 0
    for m in manifest:
        where = f"{m['scene']}/{m['field']}"
        if m.get("literal_digits"):
            fails += 1
            rows.append((where, "-", m["display"], "-", "FAIL: hand-typed number "
                         + ", ".join(m["literal_digits"]) + " (use a {key:format} placeholder)"))
        for p in m.get("placeholders", []):
            nums = qa_numbers.parse(p["display"])
            truth = float(qa[p["key"]])
            if len(nums) != 1:
                ok, why = False, "could not read the number back"
            elif nums[0]["kind"] not in (key_kind(kinds, p["key"]), "plain"):
                ok, why = False, f"shown as {nums[0]['kind']} but {p['key']} is {key_kind(kinds, p['key'])}"
            elif not nums[0]["grouping_ok"]:
                ok, why = False, "not Indian digit grouping"
            elif not qa_numbers.matches(nums[0], truth):
                ok, why = False, f"re-computed value is {truth:,.4f}"
            else:
                ok, why = True, "match"
            fails += not ok
            rows.append((where, p["key"], p["display"], f"{truth:,.2f}", "PASS" if ok else "FAIL: " + why))
        if m["field"].startswith("series:"):
            truth = [float(v) for v in qa[m["key"]]]
            ok = len(truth) == len(m["values"]) and all(_close(a, b) for a, b in zip(truth, m["values"]))
            fails += not ok
            rows.append((where, m["key"], f"{len(m['values'])} points", f"{len(truth)} points",
                         "PASS" if ok else "FAIL: plotted series differs"))
        if m["field"].endswith(".bar"):
            ok = _close(float(qa[m["key"]]), m["value"])
            fails += not ok
            rows.append((where, m["key"], f"bar {m['value']:,.2f}", f"{float(qa[m['key']]):,.2f}",
                         "PASS" if ok else "FAIL"))
    # axis ticks: readable, evenly spaced, from zero, covering the data
    for scene in sorted({m["scene"] for m in manifest if m["field"] == "axis_y"}):
        ticks = [m for m in manifest if m["field"] == "axis_y" and m["scene"] == scene]
        vals = [t["tick"] for t in ticks]
        steps = {round(b - a, 6) for a, b in zip(vals, vals[1:])}
        read_ok = all(qa_numbers.parse(t["display"]) and qa_numbers.matches(qa_numbers.parse(t["display"])[0], t["tick"])
                      for t in ticks)
        ok = read_ok and vals[0] == 0 and len(steps) == 1 and vals[-1] >= ticks[0]["series_max"]
        fails += not ok
        rows.append((f"{scene}/axis", "-", " | ".join(t["display"] for t in ticks), "-",
                     "PASS" if ok else "FAIL: axis labels wrong or chart truncated"))
    r.sections["figures"] = rows
    r.add("figures", "Every on-screen figure re-computed and matched", fails == 0,
          f"{len(rows)} items checked, {fails} failed")
    # assumption label wherever a return-dependent value is shown
    dep = set(kinds["return_dependent"])
    missing = []
    for scene in sorted({m["scene"] for m in manifest}):
        items = [m for m in manifest if m["scene"] == scene]
        used = {p["key"] for m in items for p in m.get("placeholders", [])} | {m.get("key") for m in items}
        if used & dep and not any(m["field"] in ("assumption_label", "thumb.assumption") for m in items):
            missing.append(scene)
    r.add("figures", "Returns labelled as an assumption on screen", not missing,
          "every scene showing a return-based value carries the label" if not missing
          else f"no label in: {', '.join(missing)}")
    return qa


def key_kind(kinds: dict, key: str) -> str:
    return next((k for k in ("currency", "percent", "multiple", "plain") if key in kinds.get(k, [])), "plain")


def facts_inputs(facts: dict, model: str) -> dict:
    keys = {"sip": ["daily_amount", "days_per_month", "monthly_amount", "monthly_rate", "months", "timing"]}
    return {k: facts[k] for k in keys[model] if k in facts} if model in keys else dict(facts)


def check_spoken_numbers(r: Report, ep, qa: dict, model: str, cues: list[dict]):
    rows = []
    fails = 0
    for label, texts in (("script", [s["text"] for s in ep.sentences]),
                         ("captions", [c["text"].replace("\n", " ") for c in cues])):
        for text in texts:
            for n in qa_numbers.parse(text):
                keys = qa_numbers.match_any(n, qa, model)
                ok = bool(keys) and n["grouping_ok"]
                fails += not ok
                rows.append((label, n["raw"], ", ".join(keys) or "-", "PASS" if ok else "FAIL: matches no computed value"))
    r.sections["spoken"] = rows
    r.add("figures", "Numbers in narration and captions match computed values", fails == 0,
          f"{len(rows)} numbers checked, {fails} failed")


def check_alignment(r: Report, al: dict, timeline: list[dict]):
    skipped = [s for s in al["sentences"] if s["status"] == "skipped"]
    changed = [s for s in al["sentences"] if s["status"] == "changed"]
    r.sections["lines"] = al["sentences"]
    r.add("voice", "No script lines skipped", not skipped,
          "; ".join(f"[{s['scene']}] {s['text']}" for s in skipped) or "all lines read")
    r.add("voice", "Lines read as written", True if not changed else None,
          "; ".join(f"[{s['scene']}] {s['text']} ({int(s['match']*100)}% match)" for s in changed) or "all lines match")
    missing = [sid for sid, t in al["scene_starts"].items() if t is None]
    r.add("voice", "Every scene found in the recording", not missing, ", ".join(missing) or "ok")
    if al.get("substitutions"):
        r.add("voice", "Words heard as written", None, "captions use the script word; check the recording: "
              + "; ".join(f"“{x['script']}” heard as “{x['heard']}” at {x['at']:.1f}s" for x in al["substitutions"]))
    if al["extras"]:
        r.add("voice", "No unscripted additions", None, " | ".join(al["extras"]))


def check_captions(r: Report, ep, cues: list[dict]):
    vocab = {t.text.strip() for t in ep.tokens}
    unverified = [w["text"] for c in cues for w in c["words"]
                  if not w["verified"] and not UNVERIFIED_OK.match(w["text"])]
    over = [c["text"] for c in cues if len(c["lines"]) > 2]
    r.add("captions", "Max 2 lines per caption", not over, f"{len(cues)} cues" if not over else f"{len(over)} too long")
    r.add("captions", "Caption spelling (script-verified words)", True if not unverified else None,
          "every caption word comes from the approved script" if not unverified
          else "spoken words not in script, check spelling: " + ", ".join(sorted(set(unverified))))
    r.sections["captions_vocab"] = len(vocab)


def check_av(r: Report, video: Path, brand: dict, fmt_name: str, duration_s=None):
    pr = probe(video)
    f = brand["formats"][fmt_name]
    W, H = f["size"]
    r.add("video", "Resolution", (pr["width"], pr["height"]) == (W, H), f"{pr['width']}×{pr['height']}")
    r.add("video", "Frame rate", abs(pr["fps"] - brand["fps"]) < 0.01, f"{pr['fps']:.2f} fps")
    lo, hi = duration_s or f["duration_s"]
    r.add("video", "Duration", lo <= pr["duration"] <= hi,
          f"{pr['duration']:.1f} s (allowed {lo}–{hi} s)")
    m = audio.measure(video)
    r.add("audio", "Integrated loudness -14 LUFS (±1)", abs(m["lufs"] - audio.TARGET_I) <= 1.0, f"{m['lufs']:.1f} LUFS")
    r.add("audio", "True peak ≤ -1 dBTP", m["true_peak_db"] <= -1.0, f"{m['true_peak_db']:.1f} dBTP")
    r.sections["av"] = {**pr, **m}


def check_rules(r: Report, ep, pack: dict, log: dict, brand: dict, thumbs: list[dict]):
    meta = ep.meta
    text = " ".join([s["text"] for s in ep.sentences] + [pack["title"]] + pack["alt_titles"]).lower()
    hits = [p for p in BANNED_TOPICS if re.search(p, text)]
    r.add("rules", "No government topics (tax, budget, RBI, regulation)", not hits,
          "none found" if not hits else "found: " + ", ".join(re.search(p, text).group(0) for p in hits))
    calls = [re.search(p, text).group(0) for p in BUY_SELL if re.search(p, text)]
    r.add("rules", "No buy/sell calls", not calls, "none found" if not calls else "found: " + "; ".join(calls))
    r.add("rules", "Disclaimer on screen", brand["disclaimer"] == DISCLAIMER, brand["disclaimer"])
    r.add("rules", "Disclaimer in description", DISCLAIMER in pack["description"], "")
    if ep.is_dialogue:
        ai_chars = sorted({ep.series["characters"][l["speaker"]]["name"] for l in ep.lines
                           if ep.series["characters"][l["speaker"]]["voice"] != "me"})
        if ai_chars:
            r.add("rules", "AI-voiced characters flagged (voice: ai)", meta["voice"] == "ai",
                  "AI voices: " + ", ".join(ai_chars))
        r.add("rules", "Fictional-characters note in description",
              ep.series.get("fictional_note", "") in pack["description"], ep.series.get("fictional_note", ""))
        if hinglish.is_hinglish(ep.series):
            lex = hinglish.lexicon(ep.series)
            ai_lines = [l["text"] for l in ep.lines if ep.series["characters"][l["speaker"]]["voice"] != "me"
                        or log.get("test_voice")]
            eng = sorted({w.lower() for t in ai_lines for w in hinglish.english_words(t, lex)})
            r.add("voice", "Hinglish TTS: every word has a pronunciation", True if not eng else None,
                  "all words covered" if not eng else
                  "read with British English rules, add a spelling to hinglish_words: " + ", ".join(eng))
    if meta["voice"] == "ai":
        r.add("rules", "AI voice only for Shorts", meta["format"] == "short", meta["format"])
        r.add("rules", "AI voice disclosed in description",
              "Voiceover is AI-generated." in pack["description"], "")
    if log.get("test_voice"):
        r.add("voice", "Real voice recording", None,
              "voice file is the synthetic TEST voice; replace with your recording before upload")
    mu = log.get("music", {})
    r.add("audio", "Background music from music/", True if mu.get("track") else None,
          f"{mu['track']} ({mu.get('duck_db')} dB under voice)" if mu.get("track")
          else f"no track tagged '{meta.get('music_mood', 'calm')}' in music/ — rendered without music")
    # thumbnails
    for th in thumbs:
        if th["field"].endswith(".hook"):
            n = len(th["display"].split())
            r.add("thumbnail", f"Hook is 3–4 words ({th['field']})", 3 <= n <= 4, f"“{th['display']}” = {n} words")
    # titles
    for t in [pack["title"]] + pack["alt_titles"]:
        r.add("upload", "Title ≤ 100 characters", len(t) <= 100, f"{len(t)}: {t}")
    if "<add" in pack["description"]:
        r.add("upload", "Product link set", None, "product URL in channel.yaml is still a placeholder")
    if pack.get("literal_digits"):
        r.add("upload", "Numbers in titles/description come from facts", None,
              "typed digits: " + ", ".join(pack["literal_digits"]))


def _sig(cfg: dict) -> str:
    """A scene's structural identity: its layout, plus the set for illustrated scenes."""
    return cfg["layout"] + (f":{cfg['set']}" if cfg.get("set") else "")


def check_variety(r: Report, ep):
    meta = ep.meta
    sig = [_sig(meta["scenes"][s]) for s in ep.scenes]
    r.add("variety", "At least 4 layouts available", len(REGISTRY) >= 4, ", ".join(sorted(REGISTRY)))
    r.add("variety", "Hero layout used in the video", meta["layout"] in [x.split(":")[0] for x in sig], meta["layout"])
    try:
        d0 = date.fromisoformat(ep.date)
    except ValueError:
        r.add("variety", "Episode folder starts with YYYY-MM-DD", False, ep.slug)
        return
    from . import script as script_mod
    from .upload_pack import part_of
    k0 = (d0, part_of(ep))
    prev_same = []
    for d in sorted(ep.path.parent.iterdir()):
        if d == ep.path or not (d / "script.md").exists():
            continue
        try:
            other = script_mod.load(d)
            od = date.fromisoformat(other.date)
        except Exception:
            continue
        if other.meta["format"] != meta["format"] or not (d0 - timedelta(days=14) <= od and (od, part_of(other)) < k0):
            continue
        prev_same.append(((od, part_of(other)), other))
    same = [o.slug for _, o in prev_same if [_sig(o.meta["scenes"][s]) for s in o.scenes] == sig]
    r.add("variety", "Script structure not reused within 14 days", not same,
          "structure: " + " → ".join(sig) + ("" if not same else f"; same as {', '.join(same)}"))
    if prev_same:
        last = max(prev_same, key=lambda x: x[0])[1]
        r.add("variety", "Hero layout rotates", True if last.meta["layout"] != meta["layout"] else None,
              f"previous {meta['format']}: {last.meta['layout']} ({last.slug})")


def run(ep, facts, model, manifest, al, cues, video, brand, log, timeline, pack) -> dict:
    r = Report()
    qa = check_figures(r, facts, model, manifest)
    check_spoken_numbers(r, ep, qa, model, cues)
    check_alignment(r, al, timeline)
    check_captions(r, ep, cues)
    check_av(r, video, brand, ep.meta["format"], (ep.series or {}).get("duration_s"))
    check_rules(r, ep, pack, log, brand, [m for m in manifest if m["scene"] == "thumbnail"])
    check_variety(r, ep)
    rep = {"status": r.status, "checks": r.checks, "sections": r.sections}
    (ep.out / "qa.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    (ep.out / "qa.md").write_text(to_md(ep, rep, timeline), encoding="utf-8")
    return rep


def to_md(ep, rep: dict, timeline: list[dict]) -> str:
    L = [f"# QA: {ep.slug}", "", f"**Status: {rep['status']}**", ""]
    fails = [c for c in rep["checks"] if c["result"] == "FAIL"]
    warns = [c for c in rep["checks"] if c["result"] == "WARN"]
    if fails:
        L += ["## Reasons for FAIL", ""] + [f"- **{c['check']}**: {c['detail']}" for c in fails] + [""]
    if warns:
        L += ["## Warnings (do not fail the build)", ""] + [f"- **{c['check']}**: {c['detail']}" for c in warns] + [""]
    L += ["## Checks", "", "| Area | Check | Result | Detail |", "|---|---|---|---|"]
    L += [f"| {c['area']} | {c['check']} | {c['result']} | {c['detail'].replace('|', '/')} |" for c in rep["checks"]]
    L += ["", "## On-screen figures vs re-computed", "", "| Where | Fact | On screen | Re-computed | Result |",
          "|---|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in rep["sections"].get("figures", [])]
    L += ["", "## Numbers in narration and captions", "", "| Source | Number | Matches | Result |", "|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in rep["sections"].get("spoken", [])]
    L += ["", "## Script lines vs recording", "", "| Scene | Line | Match | Status |", "|---|---|---|---|"]
    L += [f"| {s['scene']} | {s['text']} | {int(s['match']*100)}% | {s['status']} |"
          for s in rep["sections"].get("lines", [])]
    L += ["", "## Scene timing", "", "| Scene | Start (s) | End (s) |", "|---|---|---|"]
    L += [f"| {t['id']} | {t['start']:.2f} | {t['end']:.2f} |" for t in timeline]
    return "\n".join(L) + "\n"
