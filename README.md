# Money-maths YouTube pipeline

Turns an approved `script.md` plus your voice recording into an upload-ready video,
captions, thumbnails, a QA report and an upload pack. Phase 1 covers Shorts end to end.

## Setup

System: Python 3.10+, `ffmpeg`, the cairo library (macOS `brew install cairo ffmpeg`;
Ubuntu `apt install ffmpeg libcairo2-dev`). Then:

```bash
make setup                     # pip install -r requirements.txt
cp .env.example .env           # optional; defaults work
make test                      # unit tests
```

On the first build, faster-whisper downloads its model (`small`, about 0.5 GB) from Hugging Face. After that it runs offline.

## One episode

```
episodes/2026-12-22-200-a-day-20-years/
  script.md      # front-matter (format, voice, layout, facts, scenes) + narration
  voice.m4a      # your phone recording (or voice.wav); never modified or deleted
  out/           # everything generated
```

```bash
make episode EP=episodes/2026-12-22-200-a-day-20-years
make preview EP=...            # stills of every scene, no voice needed
make test-voice EP=... VOICE=in-male-1   # Indian-English test voice; never overwrites a real recording
```

Exit code is 0 for QA PASS and 2 for FAIL.

### Test voices

Default voices are Indian-accented English from **Kokoro-82M** (Apache-2.0, trained on permissive
audio): `in-female-1`, `in-female-2`, `in-male-1`, `in-male-2`. Install once per session with
`make tts-setup` (separate Python 3.12 venv in `.cache/`, CPU-only torch). Digits are spelled out in
English (Indian grouping: "one lakh forty nine thousand…") before synthesis, so numbers read correctly.
US-accent Piper voices remain as a fallback; `tools/make_test_voice.py --list` shows all voices. Only
commercial-use licences are offered. Samples are in `samples/voices/`.
A test voice is tagged in the file, and QA warns until you swap in your own recording.

### Outputs in `out/`

| File | What |
|---|---|
| `<slug>.mp4` | 1080×1920 Short (or 1920×1080 long), 30 fps, -14 LUFS |
| `<slug>.srt` | captions (the same text is burned in, word-highlighted) |
| `thumbnail_a.png`, `thumbnail_b.png` | 1280×720 variants |
| `qa.md` / `qa.json` | PASS/FAIL with reasons |
| `upload.md` | title, description, tags, pinned comment, IST publish slot |
| `voice_clean.wav`, `audio_mix.m4a`, `transcript.json`, `alignment.json`, `onscreen.json` | intermediates, kept for checking |

## How numbers stay correct

1. The script's `facts:` block holds the **inputs** only (e.g. ₹200/day, 30 days, 1%/month, 240 months).
2. `pipeline/finance.py` computes every derived value (closed-form formula).
3. On-screen text, titles and thumbnails use placeholders such as `{future_value:lakh1}` → `₹59.9 lakh`.
   Formats: `inr`, `lakh[dp]`, `crore[dp]`, `compact`, `pct[dp]`, `multiple[dp]`, `int`.
4. QA recomputes everything with a separate month-by-month simulation (`pipeline/qa_models.py`),
   reads each on-screen figure back out of the rendered text with its own parser, and fails if:
   a figure differs at its displayed precision, the unit type is wrong, the digit grouping isn't Indian,
   a number was typed by hand on screen, a chart axis truncates the data, or a ₹/%/× figure spoken
   in the narration or shown in captions matches no computed value.
5. Any scene that shows a return-based value automatically gets the "Assumed return … Not guaranteed."
   label. QA checks this with its own list of which values depend on the return.

## Pipeline steps

1. **Audio:** high-pass at 80 Hz → FFT denoise → de-ess → compressor → pauses over 0.6 s cut to 0.3 s →
   gain plus limiter to -14 LUFS / below -1 dBTP (ffmpeg's `loudnorm` misses the target on speech
   with large peaks, so it isn't used).
2. **Transcription:** faster-whisper with word timings, aligned to the script. Skipped lines FAIL;
   changed lines, ad-libs and mis-heard words are WARNs. On a one- or two-word mishearing, captions keep the script word.
3. **Scene timing:** each `[[scene: id]]` starts at its first spoken word.
4. **Visuals:** cairo + Pillow text at output size, one encoded file per scene, joined with ffmpeg's concat demuxer.
   Layouts: `big-number`, `line-chart`, `bar-chart`, `comparison` (`brand.yaml` sets colours, fonts and safe areas).
5. **Captions:** max 2 lines, current word highlighted, inside the Shorts safe area.
6. **Music:** a track from `music/` matching `music_mood:`, 15 dB under the voice, lifted in long pauses, with fades.
   If no track matches, the video renders without music and QA warns.
7. **Thumbnails, QA, upload pack.** Nothing is uploaded to YouTube by code.

## Rules enforced by QA

INR formatting · no tax/budget/RBI/regulation topics · no buy/sell calls · disclaimer on screen and in the
description · AI voice only for Shorts, and disclosed · structure not reused within 14 days · hero layout
rotation · duration 20–45 s (Short) or 8–12 min (long) · thumbnail hook of 3–4 words.

## Script-writing skills

`.claude/skills/yt-*` vendors [youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill)
(MIT, commit a2feb21, licence in `.claude/skills/LICENSE-youtube-agent-skill`). Claude Code loads
project skills automatically, so `/yt-script`, `/yt-package` and the rest work in this repo.
They read the channel voice profile from `~/.claude/youtube/voice.md`; run `make skills` to install
it from `.claude/youtube/voice.md`. A `/yt-script` draft is not render-ready: convert it to
`script.md` (fact block + `{key:format}` placeholders) so QA can check every number.
