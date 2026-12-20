# QA: 2027-01-01-month-end-close-3

**Status: PASS**

## Warnings (do not fail the build)

- **Lines read as written**: [open] Deadline day. (50% match); [it] Yes, Ravi. (50% match); [it] Honestly? (0% match); [end] Books closed. (50% match)
- **Words heard as written**: captions use the script word; check the recording: “Books” heard as “Box” at 15.7s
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
| voice | Lines read as written | WARN | [open] Deadline day. (50% match); [it] Yes, Ravi. (50% match); [it] Honestly? (0% match); [end] Books closed. (50% match) |
| voice | Every scene found in the recording | PASS | ok |
| voice | Words heard as written | WARN | captions use the script word; check the recording: “Books” heard as “Box” at 15.7s |
| captions | Max 2 lines per caption | PASS | 31 cues |
| captions | Caption spelling (script-verified words) | PASS | every caption word comes from the approved script |
| video | Resolution | PASS | 1080×1920 |
| video | Frame rate | PASS | 30.00 fps |
| video | Duration | PASS | 54.8 s (allowed 45–60 s) |
| audio | Integrated loudness -14 LUFS (±1) | PASS | -14.1 LUFS |
| audio | True peak ≤ -1 dBTP | PASS | -4.1 dBTP |
| rules | No government topics (tax, budget, RBI, regulation) | PASS | none found |
| rules | No buy/sell calls | PASS | none found |
| rules | Disclaimer on screen | PASS | Educational only. Not investment advice. |
| rules | Disclaimer in description | PASS |  |
| rules | AI-voiced characters flagged (voice: ai) | PASS | AI voices: Bunty, Mehta Sir, Restart Ravi |
| rules | Fictional-characters note in description | PASS | Characters, company and events are fictional. |
| rules | AI voice only for Shorts | PASS | short |
| rules | AI voice disclosed in description | PASS |  |
| voice | Real voice recording | WARN | voice file is the synthetic TEST voice; replace with your recording before upload |
| audio | Background music from music/ | WARN | no track tagged 'playful' in music/ — rendered without music |
| thumbnail | Hook is 3–4 words (thumb_a.hook) | PASS | “Tried restarting yourself?” = 3 words |
| thumbnail | Hook is 3–4 words (thumb_b.hook) | PASS | “The intern saved us” = 4 words |
| upload | Title ≤ 100 characters | PASS | 66: Month-End Close, Deadline Day / Sab Theek Hai Pvt. Ltd. (Part 3/3) |
| upload | Title ≤ 100 characters | PASS | 46: Have You Tried Restarting Yourself? (Part 3/3) |
| variety | At least 4 layouts available | PASS | bar-chart, big-number, chat, comparison, desk, line-chart, title-card |
| variety | Hero layout used in the video | PASS | desk |
| variety | Script structure not reused within 14 days | PASS | structure: title-card → desk → chat → desk → title-card |
| variety | Hero layout rotates | PASS | previous short: chat (2026-12-30-month-end-close-2) |

## On-screen figures vs re-computed

| Where | Fact | On screen | Re-computed | Result |
|---|---|---|---|---|
| open/kicker | part | 3 | 3.00 | PASS |
| open/kicker | parts | 3 | 3.00 | PASS |
| thumbnail/thumb.badge | part | 3 | 3.00 | PASS |
| thumbnail/thumb.badge | parts | 3 | 3.00 | PASS |

## Numbers in narration and captions

| Source | Number | Matches | Result |
|---|---|---|---|

## Script lines vs recording

| Scene | Line | Match | Status |
|---|---|---|---|
| open | Deadline day. | 50% | changed |
| open | The file is gone. | 100% | ok |
| it | Yes, Ravi. | 50% | changed |
| it | Honestly? | 0% | changed |
| it | Tempting. | 100% | ok |
| it | For the file? | 100% | ok |
| rescue | Bunty. | 100% | ok |
| rescue | You saved the file? | 100% | ok |
| rescue | Bunty, you are a genius. | 100% | ok |
| rescue | No, sir. | 100% | ok |
| end | Books closed. | 50% | changed |
| end | Sab theek hai. | 100% | ok |

## Scene timing

| Scene | Start (s) | End (s) |
|---|---|---|
| open | 0.00 | 3.34 |
| it | 3.34 | 22.05 |
| ping | 22.05 | 28.71 |
| rescue | 28.71 | 49.60 |
| end | 49.60 | 54.79 |
