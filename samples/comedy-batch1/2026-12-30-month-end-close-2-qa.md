# QA: 2026-12-30-month-end-close-2

**Status: PASS**

## Warnings (do not fail the build)

- **Lines read as written**: [chat] Kavita, we are closing the books. (83% match); [crash] No, no, no. (33% match); [crash] Ravi! (0% match)
- **Words heard as written**: captions use the script word; check the recording: “Kavita,” heard as “Avita,” at 5.0s; “no,” heard as “yo,” at 9.5s; “no.” heard as “yo,” at 9.9s; “Ravi!” heard as “Revi,” at 14.8s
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
| voice | Lines read as written | WARN | [chat] Kavita, we are closing the books. (83% match); [crash] No, no, no. (33% match); [crash] Ravi! (0% match) |
| voice | Every scene found in the recording | PASS | ok |
| voice | Words heard as written | WARN | captions use the script word; check the recording: “Kavita,” heard as “Avita,” at 5.0s; “no,” heard as “yo,” at 9.5s; “no.” heard as “yo,” at 9.9s; “Ravi!” heard as “Revi,” at 14.8s |
| captions | Max 2 lines per caption | PASS | 29 cues |
| captions | Caption spelling (script-verified words) | PASS | every caption word comes from the approved script |
| video | Resolution | PASS | 1080×1920 |
| video | Frame rate | PASS | 30.00 fps |
| video | Duration | PASS | 50.9 s (allowed 45–60 s) |
| audio | Integrated loudness -14 LUFS (±1) | PASS | -14.1 LUFS |
| audio | True peak ≤ -1 dBTP | PASS | -4.1 dBTP |
| rules | No government topics (tax, budget, RBI, regulation) | PASS | none found |
| rules | No buy/sell calls | PASS | none found |
| rules | Disclaimer on screen | PASS | Educational only. Not investment advice. |
| rules | Disclaimer in description | PASS |  |
| rules | AI-voiced characters flagged (voice: ai) | PASS | AI voices: Bunty, FINAL_FINAL_REAL.xlsx, Kavita (HR), Mehta Sir |
| rules | Fictional-characters note in description | PASS | Characters, company and events are fictional. |
| rules | AI voice only for Shorts | PASS | short |
| rules | AI voice disclosed in description | PASS |  |
| voice | Real voice recording | WARN | voice file is the synthetic TEST voice; replace with your recording before upload |
| audio | Background music from music/ | WARN | no track tagged 'playful' in music/ — rendered without music |
| thumbnail | Hook is 3–4 words (thumb_a.hook) | PASS | “Final final REAL” = 3 words |
| thumbnail | Hook is 3–4 words (thumb_b.hook) | PASS | “I didn't save” = 3 words |
| upload | Title ≤ 100 characters | PASS | 61: Month-End Close, Day Two / Sab Theek Hai Pvt. Ltd. (Part 2/3) |
| upload | Title ≤ 100 characters | PASS | 32: FINAL_FINAL_REAL.xlsx (Part 2/3) |
| variety | At least 4 layouts available | PASS | bar-chart, big-number, chat, comparison, desk, line-chart, title-card |
| variety | Hero layout used in the video | PASS | chat |
| variety | Script structure not reused within 14 days | PASS | structure: title-card → chat → desk → title-card |
| variety | Hero layout rotates | PASS | previous short: desk (2026-12-28-month-end-close-1) |

## On-screen figures vs re-computed

| Where | Fact | On screen | Re-computed | Result |
|---|---|---|---|---|
| open/kicker | part | 2 | 2.00 | PASS |
| open/kicker | parts | 3 | 3.00 | PASS |
| end/kicker | next_part | 3 | 3.00 | PASS |
| thumbnail/thumb.badge | part | 2 | 2.00 | PASS |
| thumbnail/thumb.badge | parts | 3 | 3.00 | PASS |

## Numbers in narration and captions

| Source | Number | Matches | Result |
|---|---|---|---|

## Script lines vs recording

| Scene | Line | Match | Status |
|---|---|---|---|
| open | Month-end close. | 100% | ok |
| open | Day two. | 100% | ok |
| open | The file has opened. | 100% | ok |
| open | Mostly. | 100% | ok |
| chat | Kavita, we are closing the books. | 83% | changed |
| crash | No. | 100% | ok |
| crash | No, no, no. | 33% | changed |
| crash | I didn't save. | 100% | ok |
| crash | Please. | 100% | ok |
| crash | Just respond. | 100% | ok |
| crash | Ravi! | 0% | changed |
| end | Sab theek hai. | 100% | ok |
| end | Mostly. | 100% | ok |

## Scene timing

| Scene | Start (s) | End (s) |
|---|---|---|
| open | 0.00 | 5.04 |
| chat | 5.04 | 30.25 |
| crash | 30.25 | 47.47 |
| end | 47.47 | 50.94 |
