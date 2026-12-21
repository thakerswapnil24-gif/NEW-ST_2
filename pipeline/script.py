"""Parse an episode's script.md: YAML front-matter + narration with [[scene: id]] markers."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

SCENE_RE = re.compile(r"\[\[\s*scene\s*:\s*([A-Za-z0-9_-]+)\s*\]\]")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
LINE_RE = re.compile(r"^([A-Z][A-Z ]{1,15}?)\s*(?:\(([^)]*)\))?:\s*(.+)$")   # SPEAKER (tags): text
BEAT_RE = re.compile(r"\[beat(?:\s+([\d.]+))?(?:\s*:\s*([^\]]+))?\]", re.I)   # [beat 1.2: Fifty minutes later]
ROOT = Path(__file__).resolve().parent.parent

NUM_WORDS = {
    w: str(i) for i, w in enumerate(
        "zero one two three four five six seven eight nine ten eleven twelve thirteen "
        "fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())
}
NUM_WORDS.update({"thirty": "30", "forty": "40", "fifty": "50", "sixty": "60",
                  "seventy": "70", "eighty": "80", "ninety": "90"})
# Spoken around numbers in different ways by different readers; not used for alignment.
DROP = {"rs", "rupees", "rupee", "inr", "percent", "per-cent"}


def norm(word: str) -> str:
    w = word.lower().replace("\u20b9", "").replace("\u2019", "'")
    w = re.sub(r"(?<=\d),(?=\d)", "", w)
    w = w.strip(".,!?;:\"'()[]—–-…%×*")
    w = w.replace("-", "")          # month-end == monthend == "month end" (mostly)
    if w.endswith("'s") and len(w) > 2:
        w = w[:-2]
    if w in DROP:
        return ""
    return NUM_WORDS.get(w, w)


@dataclass
class Token:
    text: str          # as written in the script (used for captions)
    norm: str
    sentence: int
    scene: str
    line: int = -1


@dataclass
class Episode:
    path: Path
    meta: dict
    scenes: list[str]                    # scene ids in narration order
    sentences: list[dict] = field(default_factory=list)   # {text, scene}
    tokens: list[Token] = field(default_factory=list)
    lines: list[dict] = field(default_factory=list)       # dialogue: {speaker, text, scene, pause_after}
    series: dict | None = None

    @property
    def is_dialogue(self) -> bool:
        return bool(self.series)

    @property
    def slug(self) -> str:
        return self.path.name

    @property
    def date(self) -> str:
        return self.path.name[:10]

    @property
    def out(self) -> Path:
        return self.path / "out"

    def voice_file(self) -> Path | None:
        for ext in ("m4a", "wav", "mp3", "aac", "ogg"):
            p = self.path / f"voice.{ext}"
            if p.exists():
                return p
        return None


REQUIRED = ["format", "voice", "pillar", "layout", "title_options", "facts", "scenes"]


def load(folder: str | Path) -> Episode:
    folder = Path(folder)
    raw = (folder / "script.md").read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
    if not m:
        raise ValueError(f"{folder}/script.md: front-matter (--- ... ---) not found")
    meta = yaml.safe_load(m.group(1)) or {}
    missing = [k for k in REQUIRED if k not in meta]
    if missing:
        raise ValueError(f"script.md front-matter missing: {', '.join(missing)}")
    if meta["format"] not in ("short", "long"):
        raise ValueError("format must be short or long")
    if meta["voice"] not in ("me", "ai"):
        raise ValueError("voice must be me or ai")

    series = None
    if meta.get("series"):
        sp = ROOT / "series" / meta["series"] / "series.yaml"
        if not sp.exists():
            raise ValueError(f"series '{meta['series']}' not found ({sp})")
        series = yaml.safe_load(sp.read_text(encoding="utf-8"))
    labels = {c["label"]: cid for cid, c in (series or {}).get("characters", {}).items()}

    body = m.group(2)
    parts = SCENE_RE.split(body)
    if parts[0].strip():
        raise ValueError("narration must start with a [[scene: id]] marker")
    ep = Episode(folder, meta, [], series=series)
    for i in range(1, len(parts), 2):
        sid, text = parts[i], parts[i + 1]
        if sid not in meta["scenes"]:
            raise ValueError(f"[[scene: {sid}]] has no entry under scenes: in front-matter")
        if sid in ep.scenes:
            raise ValueError(f"scene '{sid}' used twice")
        ep.scenes.append(sid)
        for para in re.split(r"\n\s*\n|\n", text.strip()):
            para = para.strip()
            if not para:
                continue
            speaker, li = None, -1
            if series:
                b = BEAT_RE.fullmatch(para)
                if b:
                    if not ep.lines:
                        raise ValueError("[beat] cannot come before the first line")
                    ep.lines[-1]["pause_after"] += float(b.group(1) or 0.8)
                    if b.group(2):
                        ep.lines[-1]["beat_card"] = b.group(2).strip()
                    continue
                d = LINE_RE.match(para)
                if not d or d.group(1) not in labels:
                    raise ValueError(f"dialogue line needs a known SPEAKER: prefix "
                                     f"({', '.join(labels)}): {para[:60]}")
                speaker, para = labels[d.group(1)], d.group(3).strip()
                tags = [x.strip() for x in (d.group(2) or "").split(",") if x.strip()]
                li = len(ep.lines)
                ep.lines.append({"idx": li, "speaker": speaker, "text": para, "scene": sid,
                                 "pause_after": 0.0, "sentences": [], "tags": tags})
            for sent in SENTENCE_END.split(para):
                if not sent.strip():
                    continue
                si = len(ep.sentences)
                ep.sentences.append({"text": sent.strip(), "scene": sid, "speaker": speaker, "line": li})
                if li >= 0:
                    ep.lines[li]["sentences"].append(si)
                for w in sent.split():
                    ep.tokens.append(Token(w, norm(w), si, sid, li))
    unused = set(meta["scenes"]) - set(ep.scenes)
    if unused:
        raise ValueError(f"scenes defined but never marked in narration: {', '.join(sorted(unused))}")
    return ep
