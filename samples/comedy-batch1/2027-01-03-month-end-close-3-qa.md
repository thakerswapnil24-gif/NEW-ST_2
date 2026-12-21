# QA: 2027-01-03-month-end-close-3

**Status: PASS**

## Warnings (do not fail the build)

- **Lines read as written**: [open] Aaj deadline hai. (67% match)
- **Real voice recording**: voice file is the synthetic TEST voice; replace with your recording before upload
- **Background music from music/**: no track tagged 'playful' in music/ — rendered without music

## Checks

| Area | Check | Result | Detail |
|---|---|---|---|
| figures | Pipeline maths = independent re-computation | PASS | all scalar values agree |
| figures | Every on-screen figure re-computed and matched | PASS | 4 items checked, 0 failed |
| figures | Returns labelled as an assumption on screen | PASS | every scene showing a return-based value carries the label |
| figures | Numbers in narration and captions match computed values | PASS | 0 numbers checked, 0 failed |
| voice | No script lines skipped | PASS | all lines read |
| voice | Lines read as written | WARN | [open] Aaj deadline hai. (67% match) |
| voice | Every scene found in the recording | PASS | ok |
| captions | Max 2 lines per caption | PASS | 28 cues |
| captions | Caption spelling (script-verified words) | PASS | every caption word comes from the approved script |
| video | Resolution | PASS | 1080×1920 |
| video | Frame rate | PASS | 30.00 fps |
| video | Duration | PASS | 54.3 s (allowed 45–60 s) |
| audio | Integrated loudness -14 LUFS (±1) | PASS | -14.0 LUFS |
| audio | True peak ≤ -1 dBTP | PASS | -4.5 dBTP |
| rules | No government topics (tax, budget, RBI, regulation) | PASS | none found |
| rules | No buy/sell calls | PASS | none found |
| rules | Disclaimer on screen | PASS | Educational only. Not investment advice. |
| rules | Disclaimer in description | PASS |  |
| rules | AI-voiced characters flagged (voice: ai) | PASS | AI voices: Bunty, Mehta Sir, Restart Ravi |
| rules | Fictional-characters note in description | PASS | Characters, company and events are fictional. |
| voice | Hinglish TTS: every word has a pronunciation | PASS | all words covered |
| rules | AI voice only for Shorts | PASS | short |
| rules | AI voice disclosed in description | PASS |  |
| voice | Real voice recording | WARN | voice file is the synthetic TEST voice; replace with your recording before upload |
| audio | Background music from music/ | WARN | no track tagged 'playful' in music/ — rendered without music |
| thumbnail | Hook is 3–4 words (thumb_a.hook) | PASS | “Khud ko restart kiya?” = 4 words |
| thumbnail | Hook is 3–4 words (thumb_b.hook) | PASS | “Intern ne bacha liya” = 4 words |
| upload | Title ≤ 100 characters | PASS | 66: Month-End Close, Deadline Day / Sab Theek Hai Pvt. Ltd. (Part 3/3) |
| upload | Title ≤ 100 characters | PASS | 39: Khud Ko Restart Karke Dekha? (Part 3/3) |
| variety | At least 4 layouts available | PASS | bar-chart, big-number, chat, comparison, desk, line-chart, title-card, toon, toon-chat |
| variety | Hero layout used in the video | PASS | toon |
| variety | Script structure not reused within 14 days | PASS | structure: toon:desk → toon:it → toon-chat:it → toon:office → toon:cabin |
| variety | Hero layout rotates | PASS | previous short: toon-chat (2027-01-03-month-end-close-2) |

## On-screen figures vs re-computed

| Where | Fact | On screen | Re-computed | Result |
|---|---|---|---|---|
| open/stamp_kicker | part | 3 | 3.00 | PASS |
| open/stamp_kicker | parts | 3 | 3.00 | PASS |
| thumbnail/thumb.badge | part | 3 | 3.00 | PASS |
| thumbnail/thumb.badge | parts | 3 | 3.00 | PASS |

## Numbers in narration and captions

| Source | Number | Matches | Result |
|---|---|---|---|

## Script lines vs recording

| Scene | Line | Match | Status |
|---|---|---|---|
| open | Aaj deadline hai. | 67% | changed |
| open | Aur file gayab hai. | 100% | ok |
| it | Haan, Ravi. | 100% | ok |
| it | Teen baar. | 100% | ok |
| it | Sach bolun? | 100% | ok |
| it | Mann toh bahut hai. | 100% | ok |
| it | File ke liye? | 100% | ok |
| rescue | Bunty, tum genius ho! | 100% | ok |
| rescue | Nahi, sir. | 100% | ok |
| end | Books close ho gayi. | 100% | ok |
| end | Sab theek hai. | 100% | ok |

## Scene timing

| Scene | Start (s) | End (s) |
|---|---|---|
| open | 0.00 | 3.77 |
| it | 3.77 | 23.51 |
| ping | 23.51 | 31.76 |
| rescue | 31.76 | 50.36 |
| end | 50.36 | 54.34 |
