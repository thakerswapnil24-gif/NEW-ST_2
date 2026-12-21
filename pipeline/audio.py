"""Audio: voice clean-up, loudness measurement, music pick and ducked mix (ffmpeg)."""
from __future__ import annotations

import hashlib
import re
import subprocess
from pathlib import Path

import yaml

TARGET_I = -14.0
TARGET_TP = -1.0
SR = 48000

CLEAN_CHAIN = ",".join([
    "highpass=f=80",
    "afftdn=nr=12:nf=-45:tn=1",                       # FFT noise reduction, tracks noise floor
    "deesser=i=0.4:m=0.5:f=0.5",
    "acompressor=threshold=-20dB:ratio=3:attack=10:release=150:makeup=2",
    # leading silence -> 0.2 s; any internal pause over 0.6 s -> 0.3 s
    "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.2"
    ":stop_periods=-1:stop_duration=0.6:stop_threshold=-45dB:stop_silence=0.3:detection=rms",
])


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"command failed: {' '.join(cmd[:6])} ...\n{p.stderr[-2000:]}")
    return p


def duration(path: Path) -> float:
    p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(path)])
    return float(p.stdout.strip())


def _loudnorm_two_pass(src: Path, dst: Path, pre: str = "", extra_out: list[str] | None = None):
    """Gain to -14 LUFS integrated with a peak limiter below -1 dBTP.

    ffmpeg's loudnorm silently switches to dynamic mode (and misses the target)
    when the gain would push peaks over the ceiling, so instead: measure, apply
    linear gain + limiter, re-measure, correct once more.
    """
    tmp = dst.with_suffix(".stage.wav")
    run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(src), *(["-af", pre] if pre else []),
         "-ar", str(SR), "-c:a", "pcm_f32le", str(tmp)])
    limiter = "alimiter=limit=0.79:level=false:attack=3:release=60"   # 0.79 = -2 dBFS
    for i in range(5):     # limiting eats some loudness, so converge in a few steps
        gain = TARGET_I - measure(tmp)["lufs"]
        last = abs(gain) < 0.15 or i == 4
        target = dst if last else tmp.with_suffix(".s2.wav")
        run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(tmp), "-af",
             f"volume={gain:.2f}dB,{limiter}", "-ar", str(SR),
             *((extra_out or ["-c:a", "pcm_s16le"]) if last else ["-c:a", "pcm_f32le"]), str(target)])
        if last:
            break
        target.replace(tmp)
    # Encoders (AAC) can overshoot a hard-limited signal by a few dB: check the
    # written file and, if needed, re-write with a lower ceiling.
    ceiling_db = -2.0
    for _ in range(3):
        tp = measure(dst)["true_peak_db"]
        if tp <= TARGET_TP - 0.2:
            break
        ceiling_db -= (tp - TARGET_TP) + 0.5
        run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(tmp), "-af",
             f"volume={gain:.2f}dB,alimiter=limit={10 ** (ceiling_db / 20):.4f}:level=false:attack=3:release=60",
             "-ar", str(SR), *(extra_out or ["-c:a", "pcm_s16le"]), str(dst)])
    tmp.unlink(missing_ok=True)


def normalize(src: Path, dst: Path) -> None:
    """Loudness only (-14 LUFS / below -1 dBTP), no clean-up or pause trimming."""
    _loudnorm_two_pass(src, dst)


def clean_voice(src: Path, dst: Path) -> None:
    """High-pass, denoise, de-ess, compress, trim pauses, then -14 LUFS / -1 dBTP."""
    _loudnorm_two_pass(src, dst, pre="aresample=48000,aformat=channel_layouts=mono," + CLEAN_CHAIN)


def measure(path: Path) -> dict:
    """Integrated loudness and true peak via the ebur128 filter (independent of loudnorm)."""
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0",
             "-af", "ebur128=peak=true", "-f", "null", "-"])
    summary = p.stderr[p.stderr.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary).group(1))
    return {"lufs": i, "true_peak_db": tp}


# ---------- music ----------

def list_tracks(music_dir: Path) -> list[dict]:
    exts = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}
    files = sorted(p for p in music_dir.glob("*") if p.suffix.lower() in exts) if music_dir.exists() else []
    tags = {}
    tf = music_dir / "tracks.yaml"
    if tf.exists():
        for t in (yaml.safe_load(tf.read_text()) or {}).get("tracks", []):
            tags[t["file"]] = [m.lower() for m in t.get("moods", [])]
    out = []
    for f in files:
        moods = tags.get(f.name) or re.split(r"[^a-z]+", f.stem.lower())
        out.append({"path": f, "moods": moods})
    return out


def pick_track(music_dir: Path, mood: str, slug: str, avoid: set[str]) -> Path | None:
    """Deterministic per episode; avoids tracks used by recent episodes when possible."""
    tracks = [t for t in list_tracks(music_dir) if mood.lower() in t["moods"]]
    if not tracks:
        return None
    fresh = [t for t in tracks if t["path"].name not in avoid] or tracks
    h = int(hashlib.sha1(slug.encode()).hexdigest(), 16)
    return fresh[h % len(fresh)]["path"]


def speech_gaps(words: list[dict], total: float, min_gap: float = 1.0) -> list[tuple[float, float]]:
    gaps, t = [], 0.0
    for w in words:
        if w["start"] - t >= min_gap:
            gaps.append((t, w["start"]))
        t = max(t, w["end"])
    if total - t >= min_gap:
        gaps.append((t, total))
    return gaps


def mix(voice: Path, music: Path | None, words: list[dict], total: float, dst: Path,
        duck_db: float = 15.0, gap_lift_db: float = 6.0) -> dict:
    """Voice + music sitting `duck_db` below the voice while speaking, lifted in long
    pauses, faded in and out. Final mix re-normalised to -14 LUFS / -1 dBTP (AAC)."""
    tmp = dst.with_suffix(".premix.wav")
    if music is None:
        run(["ffmpeg", "-hide_banner", "-y", "-i", str(voice), "-af", f"apad=whole_dur={total}",
             "-ar", str(SR), "-ac", "2", str(tmp)])
        info = {"track": None}
    else:
        v = measure(voice)["lufs"]
        mu = measure(music)["lufs"]
        base = v - duck_db - mu                     # dB gain putting music duck_db under voice
        lift = "+".join(f"between(t,{a+0.25:.3f},{b-0.25:.3f})" for a, b in speech_gaps(words, total)) or "0"
        vol = f"volume='pow(10,({base:.2f}+{gap_lift_db}*min(1,{lift}))/20)':eval=frame"
        fc = (f"[1:a]aresample={SR},aformat=channel_layouts=stereo,atrim=0:{total},{vol},"
              f"afade=t=in:d=1.0,afade=t=out:st={max(0, total-1.5):.3f}:d=1.5[m];"
              f"[0:a]aresample={SR},aformat=channel_layouts=stereo,apad=whole_dur={total}[v];"
              f"[v][m]amix=inputs=2:duration=first:normalize=0[out]")
        run(["ffmpeg", "-hide_banner", "-y", "-i", str(voice), "-stream_loop", "-1", "-i", str(music),
             "-filter_complex", fc, "-map", "[out]", "-t", f"{total}", str(tmp)])
        info = {"track": music.name, "music_gain_db": round(base, 2), "duck_db": duck_db}
    _loudnorm_two_pass(tmp, dst, extra_out=["-ac", "2", "-c:a", "aac", "-b:a", "192k"])
    tmp.unlink(missing_ok=True)
    return info
