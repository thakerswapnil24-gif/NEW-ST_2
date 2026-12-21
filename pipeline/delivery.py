"""Expressive delivery for AI voices: how a line is said, from its mood.

Kokoro's Indian voices read every line in much the same flat tune at one speed. A person
changes speed, pitch and how far the pitch moves with the mood of the line: a shocked line is
quick, high and swinging; a deadpan one is slow, low and flat (that flatness is the joke).

Each line's mood comes from its script direction, e.g. `MEHTA (smug, explain):`, or else from
the character's `mood:` in series.yaml. The mood sets:
  speed  Kokoro's own speaking rate (no time-stretching)
  pitch  semitones on top of the character's `pitch`
  range  how far the pitch moves around its median (1 = as synthesised, 0 = monotone)
  gain   dB on top of the even level all clips get

Pitch is changed with Praat's PSOLA ("Change gender"), keeping the voice's formants mostly
in place. The old `asetrate` shift moved the formants by the full amount, the chipmunk
(up) or ogre (down) effect. The formants now follow only `formant_follow` of the pitch shift,
enough to make a voice sound a little younger or older, not cartoonish.
A character's voice can override this with `formant:` (a ratio, 1 = unchanged) and scale
every mood's range with `range:` (e.g. the spreadsheet's narrower, more mechanical tune).
"""
from __future__ import annotations

from pathlib import Path

#          speed  pitch  range  gain
MOODS = {
    "neutral":  (1.00,  0.0, 1.30,  0.0),
    "happy":    (1.04,  0.8, 1.45,  1.0),
    "laugh":    (1.07,  1.2, 1.55,  1.5),
    "smug":     (0.95, -0.4, 1.35,  0.0),
    "deadpan":  (0.97, -0.6, 0.95, -1.0),
    "confused": (0.98,  0.5, 1.40,  0.0),
    "shocked":  (1.08,  1.8, 1.55,  2.0),
    "nervous":  (1.10,  0.8, 1.30,  0.0),
    "angry":    (1.05,  0.6, 1.40,  2.0),
}
FORMANT_FOLLOW = 0.4        # share of a character's pitch shift the formants follow
PITCH_FLOOR, PITCH_CEILING = 75, 600


def mood(tags: list[str], character: dict) -> str:
    for t in tags or []:
        if t in MOODS:
            return t
    m = character.get("mood")
    return m if m in MOODS else "neutral"


def settings(v: dict, mood_name: str) -> dict:
    """Synthesis and shaping settings for one line in voice v with this mood."""
    speed, dp, rng, gain = MOODS.get(mood_name, MOODS["neutral"])
    base = float(v.get("pitch", 0))
    return {"pace": float(v.get("pace", 1.0)) / speed,
            "pitch": base + dp,
            "range": rng * float(v.get("range", 1.0)),
            "formant": float(v.get("formant", 2 ** (base * FORMANT_FOLLOW / 12))),
            "gain": gain}


def shape(src: Path, dst: Path, pitch: float, range_: float, formant: float) -> None:
    """Shift the median pitch by `pitch` semitones, scale pitch movement by `range_`,
    move formants by `formant`; duration unchanged."""
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(str(src))
    f0 = snd.to_pitch(time_step=0.01, pitch_floor=PITCH_FLOOR, pitch_ceiling=PITCH_CEILING)
    med = call(f0, "Get quantile", 0, 0, 0.5, "Hertz")
    if not med or med != med:          # no voiced frames (NaN): leave as is
        snd.save(str(dst), "WAV")
        return
    out = call(snd, "Change gender", PITCH_FLOOR, PITCH_CEILING, formant, med * 2 ** (pitch / 12), range_, 1.0)
    out.scale_peak(min(0.99, max(abs(out.values.max()), abs(out.values.min()))))   # no clipping
    out.save(str(dst), "WAV")


def f0_spread(wav: Path) -> float:
    """Standard deviation of pitch over voiced frames, in semitones: how much the tune moves."""
    import numpy as np
    import parselmouth
    f = parselmouth.Sound(str(wav)).to_pitch(time_step=0.01, pitch_floor=PITCH_FLOOR,
                                             pitch_ceiling=PITCH_CEILING).selected_array["frequency"]
    f = f[f > 0]
    return float(np.std(12 * np.log2(f / np.median(f)))) if len(f) > 5 else 0.0
