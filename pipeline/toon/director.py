"""Shot list, acting and sound cues for a toon scene. Pure functions of the script and the
line timings, so the renderer and the SFX track agree on every cut and every sound.

Line tags (script: `MEHTA (angry, close, point): text`):
  emotion  neutral happy laugh shocked angry sad smug deadpan confused nervous
  shot     wide two med close
  pose     rest hips point explain shrug phone facepalm cheer think hold type
  react:<emotion>   the listener's face in the reaction shot after a [beat]
"""
from __future__ import annotations

from .rig import EMOTIONS, POSES

SHOTS = ("wide", "two", "med", "close")
ZOOM = {"wide": 1.0, "two": 1.28, "med": 1.62, "close": 2.45}
TALK_POSES = ("explain", "rest", "point", "explain", "shrug")


def parse_tags(tags: list[str]) -> dict:
    out = {}
    for t in tags:
        t = t.strip().lower()
        if t.startswith("react:"):
            out["react"] = t.split(":", 1)[1].strip()
        elif t in EMOTIONS:
            out["emotion"] = t
        elif t in SHOTS:
            out["shot"] = t
        elif t in POSES:
            out["pose"] = t
        elif t:
            raise ValueError(f"unknown line tag '{t}' (emotions {EMOTIONS}, shots {SHOTS}, poses {tuple(POSES)})")
    return out


def blocking(cfg: dict, lines: list[dict], slots: tuple) -> dict:
    """x position, facing and floor anchor for each cast member."""
    cast = cfg.get("cast") or sorted({l["speaker"] for l in lines})
    given = cfg.get("blocking", {})
    xs = list(slots) if len(cast) == len(slots) else \
        [140 + (800 / max(1, len(cast) - 1)) * k for k in range(len(cast))] if len(cast) > 1 else [540]
    out = {}
    for k, cid in enumerate(cast):
        b = dict(given.get(cid, {}))
        b.setdefault("x", xs[k])
        b.setdefault("facing", 1 if b["x"] < 540 else -1)
        b.setdefault("on", "floor")
        out[cid] = b
    return out


def plan(cfg: dict, lines: list[dict], cast: dict, characters: dict) -> dict:
    """Shots, per-character acting events and SFX cues for one scene (episode clock)."""
    shots, acts, sfx, cards = [], {cid: [] for cid in cast}, [], []
    order = list(cast)
    prev_speaker = None
    for k, l in enumerate(lines):
        tg = parse_tags(l.get("tags", []))
        who = l["speaker"]
        mood = characters.get(who, {}).get("mood", "neutral")
        emo = tg.get("emotion", mood)
        pose = tg.get("pose", TALK_POSES[(l["idx"] + len(who)) % len(TALK_POSES)])
        after_beat = k > 0 and lines[k - 1].get("pause_after", 0) >= 0.6 and not lines[k - 1].get("beat_card")
        if "shot" in tg:
            kind = tg["shot"]
        elif k == 0:
            kind = "wide" if len(cast) > 1 else "med"
        elif emo == "shocked" or after_beat or k == len(lines) - 1:
            kind = "close"
        elif who == prev_speaker:
            kind = shots[-1]["kind"] if shots else "med"
        else:
            kind = "med" if len(cast) > 1 else "close"
        shake = emo in ("shocked", "angry") and kind == "close"
        if not shots or (kind, who) != (shots[-1]["kind"], shots[-1]["who"]) or shake:
            shots.append({"t": l["start"] - 0.06, "kind": kind, "who": who, "shake": shake})
            if kind == "close" and k > 0:
                sfx.append({"t": l["start"] - 0.12, "kind": "whoosh"})
        if emo == "shocked":
            sfx.append({"t": l["start"], "kind": "thud"})
        acts[who].append({"t": l["start"], "emotion": emo, "pose": pose,
                          "hop": emo in ("shocked", "laugh") or pose == "cheer"})
        # a time-skip card, or a reaction shot, during a [beat] after this line
        if l.get("beat_card"):
            cards.append({"t0": l["end"] + 0.08, "t1": l["end"] + l["pause_after"] + 0.25, "text": l["beat_card"]})
            sfx.append({"t": l["end"] + 0.05, "kind": "whoosh"})
        elif l.get("pause_after", 0) >= 0.6 and len(cast) > 1:
            listener = next((c for c in order if c != who and c != "sheet"), None) or \
                next(c for c in order if c != who)
            react = tg.get("react") or ("deadpan" if characters.get(listener, {}).get("voice") == "me"
                                        else "shocked")
            t = l["end"] + 0.15
            shots.append({"t": t, "kind": "close", "who": listener, "shake": react == "shocked"})
            acts[listener].append({"t": t, "emotion": react, "pose": "facepalm" if react == "deadpan" else "shrug",
                                   "hop": react == "shocked"})
            sfx.append({"t": t, "kind": "boing" if react != "deadpan" else "sting"})
        # listeners settle back to their idle mood when the next line starts
        for c in cast:
            if c != who:
                acts[c].append({"t": l["start"] + 0.05, "emotion": None, "pose": None, "hop": False})
        prev_speaker = who
    for c in acts:
        acts[c].sort(key=lambda e: e["t"])
    return {"shots": sorted(shots, key=lambda s: s["t"]), "acts": acts, "sfx": sfx, "cards": cards}


def state_at(acts: list[dict], gt: float, idle: dict) -> dict:
    """Current emotion/pose for one character, with the previous pose for blending."""
    emo, pose, prev_pose, t_pose, hop_t = idle["emotion"], idle["pose"], idle["pose"], -9.0, None
    for e in acts:
        if e["t"] > gt:
            break
        new_pose = e["pose"] or idle["pose"]
        if new_pose != pose:
            prev_pose, pose, t_pose = pose, new_pose, e["t"]
        emo = e["emotion"] or idle["emotion"]
        if e["hop"]:
            hop_t = e["t"]
    return {"emotion": emo, "pose": pose, "prev_pose": prev_pose, "t_pose": t_pose, "hop_t": hop_t}
