"""Comedy sound effects synthesised in code (no downloaded audio, so no licence question):
whoosh (camera cut), thud (shock), boing (reaction), sting (deadpan beat), ding (chat), pop.
`track()` lays cues on a silent bed the length of the episode."""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np

SR = 48000


def _env(n, attack=0.005, decay=6.0):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-decay * t)


def _tone(f0, f1, dur, wave="sine"):
    n = int(SR * dur)
    f = np.geomspace(f0, f1, n) if f0 > 0 and f1 > 0 else np.linspace(f0, f1, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) if wave == "sine" else np.sign(np.sin(ph)) * 0.5


def _noise(dur, seed=1):
    return np.random.default_rng(seed).standard_normal(int(SR * dur))


def _bandsweep(x, f0, f1):
    """Crude moving band-pass: one-pole low-pass at a swept cutoff minus a slower one."""
    n = len(x)
    fc = np.geomspace(f0, f1, n)
    lo, lo2, y = 0.0, 0.0, np.empty(n)
    for i in range(n):
        a = 1 - np.exp(-2 * np.pi * fc[i] / SR)
        lo += a * (x[i] - lo)
        lo2 += a * 0.25 * (lo - lo2)
        y[i] = lo - lo2
    return y


def whoosh():
    d = 0.32
    x = _bandsweep(_noise(d, 3), 400, 4000)
    n = len(x)
    env = np.sin(np.linspace(0, np.pi, n)) ** 1.5
    return 2.2 * x * env


def thud():
    d = 0.35
    x = _tone(120, 45, d) * _env(int(SR * d), 0.002, 11) + 0.25 * _noise(d, 5) * _env(int(SR * d), 0.001, 40)
    return 0.9 * x


def boing():
    d = 0.55
    n = int(SR * d)
    t = np.arange(n) / SR
    f = 380 * np.exp(-2.2 * t) + 160 + 40 * np.sin(2 * np.pi * 14 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return 0.55 * x * _env(n, 0.003, 4.5)


def sting():
    """Two low piano-ish notes: dun... dun."""
    out = []
    for f, d in ((146.8, 0.22), (138.6, 0.5)):
        n = int(SR * d)
        x = sum(np.sin(2 * np.pi * f * k * np.arange(n) / SR) / k ** 1.4 for k in range(1, 6))
        out.append(0.45 * x * _env(n, 0.004, 5.5))
        out.append(np.zeros(int(SR * 0.06)))
    return np.concatenate(out)


def ding():
    d = 0.4
    n = int(SR * d)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 1318.5 * t) + 0.4 * np.sin(2 * np.pi * 2637 * t)
    return 0.3 * x * _env(n, 0.002, 9)


def pop():
    d = 0.09
    return 0.6 * _tone(500, 1400, d) * _env(int(SR * d), 0.001, 35)


SOUNDS = {"whoosh": whoosh, "thud": thud, "boing": boing, "sting": sting, "ding": ding, "pop": pop}
GAIN_DB = {"whoosh": -14, "thud": -9, "boing": -12, "sting": -10, "ding": -16, "pop": -14}


def track(cues: list[dict], total: float, dst: Path) -> Path:
    """Mono 48 kHz WAV with every cue placed at its time (seconds on the episode clock)."""
    bed = np.zeros(int(SR * (total + 1)))
    cache = {}
    for c in cues:
        k = c["kind"]
        if k not in cache:
            x = SOUNDS[k]()
            cache[k] = x / max(1e-9, np.max(np.abs(x))) * 10 ** (GAIN_DB[k] / 20)
        x = cache[k]
        i = max(0, int(c["t"] * SR))
        j = min(len(bed), i + len(x))
        bed[i:j] += x[: j - i]
    bed = bed[: int(SR * total)]
    pcm = (np.clip(bed, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(SR),
                    "-ac", "1", "-i", "-", str(dst)], input=pcm, check=True)
    return dst


def overlay(voice: Path, sfx_wav: Path, dst: Path) -> Path:
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(voice), "-i", str(sfx_wav),
                    "-filter_complex", "[0:a]aresample=48000,aformat=channel_layouts=mono[v];"
                    "[1:a]aformat=channel_layouts=mono[s];[v][s]amix=inputs=2:duration=first:normalize=0[o]",
                    "-map", "[o]", "-ar", "48000", str(dst)], check=True)
    return dst
