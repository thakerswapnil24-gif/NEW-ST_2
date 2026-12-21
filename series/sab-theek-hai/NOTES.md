# Open feedback

## 2026-12-21 — Hinglish, picture/words logic, character bible (owner)
- "Make the dialogue Hinglish like the reference videos": all 3 parts rewritten in Roman-script Hinglish
  (`language: hinglish`); Hindi words are voiced from Devanagari (pipeline/hinglish.py).
- "Dialogue says call but the scene is a meeting": the cabin scene is now a meeting, and every scene was
  checked so that the picture matches the words: Priya's own desk for the file scenes, Bunty's laptop for
  the X-button joke, Ravi off the phone when face to face, wall clocks that match the time in the dialogue.
- "Back story of each character, consistent": CHARACTERS.md (backstories, speech, address forms,
  catchphrases, 'Never' lists, checklist). The spreadsheet speaks English only, as a software dialog.
Status: done, awaiting owner review.

## 2026-12-20 — Batch 1 "not so fun to look or sound" (owner)
Status: addressed 2026-12-21 with the full-screen toon style, modelled on 3 reference Shorts the
owner shared (stills only were reviewed; the videos were not watched or heard). Awaiting owner review.
Also changed on request: Priya's hair (long → side braid).

Likely causes to check (my hypotheses, not confirmed with the owner):
- **Sound:** AI voices are flat (Kokoro Indian voices are graded C); no music yet; no SFX
  (keyboard, Teams ping, crash sound); gaps between lines are fixed at 0.4 s, so comic timing is mechanical.
- **Look:** characters are static apart from mouth flaps and blinks; no camera moves, reaction cuts,
  zooms on punchlines or on-screen pop text; office background is plain.
- **Writing:** check whether jokes land when read aloud before fixing production.

First step tomorrow: ask which parts felt least fun (voice, visuals, jokes, pace) and any
reference videos for the target feel.

## 2026-12-21 — "Make the Indian voices sound more natural and expressive"
- Lines are now acted from their mood tag: speed, pitch, pitch range and energy (pipeline/delivery.py).
  Median pitch movement of the AI lines went from 4.4 to 5.1 semitones (SD). Deadpan lines are flatter on purpose.
- Pitch is shifted with Praat PSOLA, with formants following only 40% of the shift. The old ffmpeg asetrate
  shift moved them by the full amount (chipmunk/ogre timbre).
- Conversational gaps (0.25–0.4 s) in place of a fixed 0.4 s. Parts are 0.4–1.8 s shorter.
- Checked: intelligibility unchanged (listen_check); harmonics-to-noise median 13.5 → 12.2 dB (a small cost of
  PSOLA). Before/after clip: samples/comedy-batch1/voices-before-after.m4a.
- Ceiling: Kokoro has no emotion control. A bigger step would be ai4bharat/indic-parler-tts (Apache-2.0,
  gated on Hugging Face: needs the owner's HF token and accepting its terms). Not tried yet.

