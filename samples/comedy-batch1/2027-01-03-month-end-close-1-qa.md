# QA: 2027-01-03-month-end-close-1

**Status: PASS**

## Warnings (do not fail the build)

- **Lines read as written**: [automation] Bunty, yeh window ka X hai. (83% match)
- **Words heard as written**: captions use the script word; check the recording: “window” heard as “Vindu” at 20.3s
- **No unscripted additions**: hu
- **Real voice recording**: voice file is the synthetic TEST voice; replace with your recording before upload
- **Background music from music/**: no track tagged 'playful' in music/ — rendered without music

## Checks

| Area | Check | Result | Detail |
|---|---|---|---|
| figures | Pipeline maths = independent re-computation | PASS | all scalar values agree |
| figures | Every on-screen figure re-computed and matched | PASS | 9 items checked, 0 failed |
| figures | Returns labelled as an assumption on screen | PASS | every scene showing a return-based value carries the label |
| figures | Numbers in narration and captions match computed values | PASS | 0 numbers checked, 0 failed |
| voice | No script lines skipped | PASS | all lines read |
| voice | Lines read as written | WARN | [automation] Bunty, yeh window ka X hai. (83% match) |
| voice | Every scene found in the recording | PASS | ok |
| voice | Words heard as written | WARN | captions use the script word; check the recording: “window” heard as “Vindu” at 20.3s |
| voice | No unscripted additions | WARN | hu |
| captions | Max 2 lines per caption | PASS | 26 cues |
| captions | Caption spelling (script-verified words) | PASS | every caption word comes from the approved script |
| video | Resolution | PASS | 1080×1920 |
| video | Frame rate | PASS | 30.00 fps |
| video | Duration | PASS | 57.1 s (allowed 45–60 s) |
| audio | Integrated loudness -14 LUFS (±1) | PASS | -14.0 LUFS |
| audio | True peak ≤ -1 dBTP | PASS | -4.5 dBTP |
| rules | No government topics (tax, budget, RBI, regulation) | PASS | none found |
| rules | No buy/sell calls | PASS | none found |
| rules | Disclaimer on screen | PASS | Educational only. Not investment advice. |
| rules | Disclaimer in description | PASS |  |
| rules | AI-voiced characters flagged (voice: ai) | PASS | AI voices: Bunty, Mehta Sir |
| rules | Fictional-characters note in description | PASS | Characters, company and events are fictional. |
| voice | Hinglish TTS: words read as English | PASS | check none of these is a Hindi word (add it to hinglish_words): automate, cabin, centre, chill, click, close, coffee, cost, directionally, end, fifty, five, lunch, machine, meeting, minute, minutes, month, numbers, plan, promise, quick, sir, window, x |
| rules | AI voice only for Shorts | PASS | short |
| rules | AI voice disclosed in description | PASS |  |
| voice | Real voice recording | WARN | voice file is the synthetic TEST voice; replace with your recording before upload |
| audio | Background music from music/ | WARN | no track tagged 'playful' in music/ — rendered without music |
| thumbnail | Hook is 3–4 words (thumb_a.hook) | PASS | “Bas five-minute meeting?” = 3 words |
| thumbnail | Hook is 3–4 words (thumb_b.hook) | PASS | “Directionally, five hi hai” = 4 words |
| upload | Title ≤ 100 characters | PASS | 61: Month-End Close, Day One / Sab Theek Hai Pvt. Ltd. (Part 1/3) |
| upload | Title ≤ 100 characters | PASS | 45: Sir Ki Quick Five-Minute Meeting 😅 (Part 1/3) |
| variety | At least 4 layouts available | PASS | bar-chart, big-number, chat, comparison, desk, line-chart, title-card, toon, toon-chat |
| variety | Hero layout used in the video | PASS | toon |
| variety | Script structure not reused within 14 days | PASS | structure: toon:desk → toon:cabin → toon:pantry → toon:office |
| variety | Hero layout rotates | PASS | previous short: line-chart (2026-12-22-200-a-day-20-years) |

## On-screen figures vs re-computed

| Where | Fact | On screen | Re-computed | Result |
|---|---|---|---|---|
| open/title | part | 1 | 1.00 | PASS |
| open/stamp_kicker | part | 1 | 1.00 | PASS |
| open/stamp_kicker | parts | 3 | 3.00 | PASS |
| meeting/title | part | 1 | 1.00 | PASS |
| automation/title | part | 1 | 1.00 | PASS |
| end/title | part | 1 | 1.00 | PASS |
| end/end_kicker | next_part | 2 | 2.00 | PASS |
| thumbnail/thumb.badge | part | 1 | 1.00 | PASS |
| thumbnail/thumb.badge | parts | 3 | 3.00 | PASS |

## Numbers in narration and captions

| Source | Number | Matches | Result |
|---|---|---|---|

## Script lines vs recording

| Scene | Line | Match | Status |
|---|---|---|---|
| open | Month-end ka pehla din. | 100% | ok |
| open | Iss baar sab plan ke hisaab se hoga. | 100% | ok |
| meeting | Sir, numbers bhejne hain. | 100% | ok |
| meeting | Sir, fifty minutes ho gaye. | 100% | ok |
| meeting | Aur lunch bhi ho gaya. | 100% | ok |
| automation | Dikhao. | 100% | ok |
| automation | Bunty, yeh window ka X hai. | 83% | changed |
| end | Pehla din. | 100% | ok |
| end | Sab theek hai. | 100% | ok |

## Scene timing

| Scene | Start (s) | End (s) |
|---|---|---|
| open | 0.00 | 5.26 |
| meeting | 5.26 | 36.67 |
| automation | 36.67 | 53.58 |
| end | 53.58 | 57.10 |
