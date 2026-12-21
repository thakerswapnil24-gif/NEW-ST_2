PY ?= python3
EP ?= episodes/2026-12-22-200-a-day-20-years
VOICE ?= norman-medium

.PHONY: tts-setup setup test preview test-voice episode sample comedy-batch batch skills

setup:            ## install Python deps (needs ffmpeg + cairo installed on the system)
	$(PY) -m pip install -r requirements.txt

tts-setup:        ## Indian-English TTS (Kokoro) in its own Python 3.12 venv, CPU-only torch
	uv venv -q -p python3.12 .cache/venv-tts
	VIRTUAL_ENV=.cache/venv-tts uv pip install -q "torch==2.11.0+cpu" "torchaudio==2.11.1+cpu" --index-url https://download.pytorch.org/whl/cpu
	VIRTUAL_ENV=.cache/venv-tts uv pip install -q -r requirements-tts.txt

skills:           ## install the yt-* skills and voice.md into ~/.claude (cloud home is wiped per session)
	mkdir -p $(HOME)/.claude/skills $(HOME)/.claude/youtube
	cp -r .claude/skills/yt-* $(HOME)/.claude/skills/
	cp .claude/youtube/voice.md $(HOME)/.claude/youtube/voice.md

test:             ## unit tests: INR formatting, maths, number parsing, alignment
	$(PY) -m pytest -q tests

preview:          ## still frames of every scene, no voice needed
	$(PY) tools/preview.py $(EP)

test-voice:       ## synthetic test voice (Piper); replaces only an earlier TEST voice, never a recording
	$(PY) tools/make_test_voice.py $(EP) --voice $(VOICE) --force

episode:          ## full build of one episode: make episode EP=episodes/...
	$(PY) -m pipeline build $(EP)

sample: test-voice episode   ## Phase 1 sample end to end

comedy-batch:     ## scaffold 3 comedy parts: make comedy-batch THEME="Appraisal season" WEEK=2027-01-11
	$(PY) tools/new_batch.py --theme "$(THEME)" --week-of $(WEEK)

batch:            ## build several episodes: make batch B="episodes/*-month-end-close-*"
	@for d in $(B); do $(PY) -m pipeline build $$d || true; done
