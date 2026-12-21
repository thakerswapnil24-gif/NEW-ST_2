# QA: 2027-01-03-month-end-close-2

**Status: PASS**

## Warnings (do not fail the build)

- **Real voice recording**: voice file is the synthetic TEST voice; replace with your recording before upload
- **Background music from music/**: no track tagged 'playful' in music/ — rendered without music

## Checks

| Area | Check | Result | Detail |
|---|---|---|---|
| figures | Pipeline maths = independent re-computation | PASS | all scalar values agree |
| figures | Every on-screen figure re-computed and matched | PASS | 5 items checked, 0 failed |
| figures | Returns labelled as an assumption on screen | PASS | every scene showing a return-based value carries the label |
| figures | Numbers in narration and captions match computed values | PASS | 0 numbers checked, 0 failed |
| voice | No script lines skipped | PASS | all lines read |
| voice | Lines read as written | PASS | all lines match |
| voice | Every scene found in the recording | PASS | ok |
| captions | Max 2 lines per caption | PASS | 29 cues |
| captions | Caption spelling (script-verified words) | PASS | every caption word comes from the approved script |
| video | Resolution | PASS | 1080×1920 |
| video | Frame rate | PASS | 30.00 fps |
| video | Duration | PASS | 59.3 s (allowed 45–60 s) |
| audio | Integrated loudness -14 LUFS (±1) | PASS | -14.0 LUFS |
| audio | True peak ≤ -1 dBTP | PASS | -4.7 dBTP |
| rules | No government topics (tax, budget, RBI, regulation) | PASS | none found |
| rules | No buy/sell calls | PASS | none found |
| rules | Disclaimer on screen | PASS | Educational only. Not investment advice. |
| rules | Disclaimer in description | PASS |  |
| rules | AI-voiced characters flagged (voice: ai) | PASS | AI voices: Bunty, FINAL_FINAL_REAL.xlsx, Kavita (HR), Mehta Sir |
| rules | Fictional-characters note in description | PASS | Characters, company and events are fictional. |
| voice | Hinglish TTS: words read as English | PASS | check none of these is a Hindi word (add it to hinglish_words): almost, am, attendance, books, cabin, ceremony, choosing, close, closing, feedback, file, files, final, friday, fun, heard, i, like, mandatory, minute, not, optional, perfect, please, print, real, reminder, respond, responding, save, send, sir, sorry, team, this, to, track, twenty, use, would, you |
| rules | AI voice only for Shorts | PASS | short |
| rules | AI voice disclosed in description | PASS |  |
| voice | Real voice recording | WARN | voice file is the synthetic TEST voice; replace with your recording before upload |
| audio | Background music from music/ | WARN | no track tagged 'playful' in music/ — rendered without music |
| thumbnail | Hook is 3–4 words (thumb_a.hook) | PASS | “Final final REAL” = 3 words |
| thumbnail | Hook is 3–4 words (thumb_b.hook) | PASS | “Save nahi kiya!” = 3 words |
| upload | Title ≤ 100 characters | PASS | 61: Month-End Close, Day Two / Sab Theek Hai Pvt. Ltd. (Part 2/3) |
| upload | Title ≤ 100 characters | PASS | 32: FINAL_FINAL_REAL.xlsx (Part 2/3) |
| variety | At least 4 layouts available | PASS | bar-chart, big-number, chat, comparison, desk, line-chart, title-card, toon, toon-chat |
| variety | Hero layout used in the video | PASS | toon-chat |
| variety | Script structure not reused within 14 days | PASS | structure: toon:desk → toon-chat:desk → toon:desk → toon:desk |
| variety | Hero layout rotates | PASS | previous short: toon (2027-01-03-month-end-close-1) |

## On-screen figures vs re-computed

| Where | Fact | On screen | Re-computed | Result |
|---|---|---|---|---|
| open/stamp_kicker | part | 2 | 2.00 | PASS |
| open/stamp_kicker | parts | 3 | 3.00 | PASS |
| end/end_kicker | next_part | 3 | 3.00 | PASS |
| thumbnail/thumb.badge | part | 2 | 2.00 | PASS |
| thumbnail/thumb.badge | parts | 3 | 3.00 | PASS |

## Numbers in narration and captions

| Source | Number | Matches | Result |
|---|---|---|---|

## Script lines vs recording

| Scene | Line | Match | Status |
|---|---|---|---|
| open | Doosra din. | 100% | ok |
| open | File khul gayi... | 100% | ok |
| open | sirf twenty minute mein. | 100% | ok |
| chat | Kavita, hum books close kar rahe hain. | 100% | ok |
| crash | Nahi... | 100% | ok |
| crash | nahi nahi nahi! | 100% | ok |
| crash | Maine save hi nahi kiya! | 100% | ok |
| crash | Please... | 100% | ok |
| crash | bas ek baar respond kar de. | 100% | ok |
| crash | Ravi! | 100% | ok |
| end | Sab theek hai. | 100% | ok |
| end | Almost. | 100% | ok |

## Scene timing

| Scene | Start (s) | End (s) |
|---|---|---|
| open | 0.00 | 4.48 |
| chat | 4.48 | 37.57 |
| crash | 37.57 | 56.22 |
| end | 56.22 | 59.35 |
