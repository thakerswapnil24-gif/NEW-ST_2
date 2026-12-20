# QA: 2026-12-28-month-end-close-1

**Status: FAIL**

## Reasons for FAIL

- **True peak ≤ -1 dBTP**: 1.3 dBTP

## Warnings (do not fail the build)

- **Lines read as written**: [end] Sab theek hai. (67% match)
- **Words heard as written**: captions use the script word; check the recording: “theek” heard as “feek” at 21.0s
- **No unscripted additions**: in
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
| voice | Lines read as written | WARN | [end] Sab theek hai. (67% match) |
| voice | Every scene found in the recording | PASS | ok |
| voice | Words heard as written | WARN | captions use the script word; check the recording: “theek” heard as “feek” at 21.0s |
| voice | No unscripted additions | WARN | in |
| captions | Max 2 lines per caption | PASS | 24 cues |
| captions | Caption spelling (script-verified words) | PASS | every caption word comes from the approved script |
| video | Resolution | PASS | 1080×1920 |
| video | Frame rate | PASS | 30.00 fps |
| video | Duration | PASS | 50.5 s (allowed 45–60 s) |
| audio | Integrated loudness -14 LUFS (±1) | PASS | -14.1 LUFS |
| audio | True peak ≤ -1 dBTP | FAIL | 1.3 dBTP |
| rules | No government topics (tax, budget, RBI, regulation) | PASS | none found |
| rules | No buy/sell calls | PASS | none found |
| rules | Disclaimer on screen | PASS | Educational only. Not investment advice. |
| rules | Disclaimer in description | PASS |  |
| rules | AI-voiced characters flagged (voice: ai) | PASS | AI voices: Bunty, Mehta Sir |
| rules | Fictional-characters note in description | PASS | Characters, company and events are fictional. |
| rules | AI voice only for Shorts | PASS | short |
| rules | AI voice disclosed in description | PASS |  |
| voice | Real voice recording | WARN | voice file is the synthetic TEST voice; replace with your recording before upload |
| audio | Background music from music/ | WARN | no track tagged 'playful' in music/ — rendered without music |
| thumbnail | Hook is 3–4 words (thumb_a.hook) | PASS | “Quick five-minute call?” = 3 words |
| thumbnail | Hook is 3–4 words (thumb_b.hook) | PASS | “Directionally, five minutes” = 3 words |
| upload | Title ≤ 100 characters | PASS | 61: Month-End Close, Day One / Sab Theek Hai Pvt. Ltd. (Part 1/3) |
| upload | Title ≤ 100 characters | PASS | 37: The Quick Five-Minute Call (Part 1/3) |
| variety | At least 4 layouts available | PASS | bar-chart, big-number, chat, comparison, desk, line-chart, title-card |
| variety | Hero layout used in the video | PASS | desk |
| variety | Script structure not reused within 14 days | PASS | structure: title-card → desk → desk → title-card |
| variety | Hero layout rotates | PASS | previous short: line-chart (2026-12-22-200-a-day-20-years) |

## On-screen figures vs re-computed

| Where | Fact | On screen | Re-computed | Result |
|---|---|---|---|---|
| open/kicker | part | 1 | 1.00 | PASS |
| open/kicker | parts | 3 | 3.00 | PASS |
| end/kicker | next_part | 2 | 2.00 | PASS |
| thumbnail/thumb.badge | part | 1 | 1.00 | PASS |
| thumbnail/thumb.badge | parts | 3 | 3.00 | PASS |

## Numbers in narration and captions

| Source | Number | Matches | Result |
|---|---|---|---|

## Script lines vs recording

| Scene | Line | Match | Status |
|---|---|---|---|
| open | It's month-end close week. | 100% | ok |
| open | Day one. | 100% | ok |
| open | Nothing can go wrong. | 100% | ok |
| call | Of course, sir. | 100% | ok |
| call | Sir, that was fifty minutes. | 100% | ok |
| call | Sir, it is lunch. | 100% | ok |
| automation | The entire close? | 100% | ok |
| automation | Which button, Bunty? | 100% | ok |
| automation | That's the X on the window. | 100% | ok |
| end | Day one. | 100% | ok |
| end | Sab theek hai. | 67% | changed |

## Scene timing

| Scene | Start (s) | End (s) |
|---|---|---|
| open | 0.00 | 5.06 |
| call | 5.06 | 28.59 |
| automation | 28.59 | 46.64 |
| end | 46.64 | 50.53 |
