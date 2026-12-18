# QA: 2026-12-22-200-a-day-20-years

**Status: PASS**

## Warnings (do not fail the build)

- **Words heard as written**: captions use the script word; check the recording: “earns” heard as “turns” at 9.8s
- **Real voice recording**: voice file is the synthetic TEST voice; replace with your recording before upload
- **Background music from music/**: no track tagged 'calm' in music/ — rendered without music
- **Product link set**: product URL in channel.yaml is still a placeholder

## Checks

| Area | Check | Result | Detail |
|---|---|---|---|
| figures | Pipeline maths = independent re-computation | PASS | all scalar values agree |
| figures | Every on-screen figure re-computed and matched | PASS | 27 items checked, 0 failed |
| figures | Returns labelled as an assumption on screen | PASS | every scene showing a return-based value carries the label |
| figures | Numbers in narration and captions match computed values | PASS | 28 numbers checked, 0 failed |
| voice | No script lines skipped | PASS | all lines read |
| voice | Lines read as written | PASS | all lines match |
| voice | Every scene found in the recording | PASS | ok |
| voice | Words heard as written | WARN | captions use the script word; check the recording: “earns” heard as “turns” at 9.8s |
| captions | Max 2 lines per caption | PASS | 12 cues |
| captions | Caption spelling (script-verified words) | PASS | every caption word comes from the approved script |
| video | Resolution | PASS | 1080×1920 |
| video | Frame rate | PASS | 30.00 fps |
| video | Duration | PASS | 35.3 s (allowed 20–45 s) |
| audio | Integrated loudness -14 LUFS (±1) | PASS | -14.0 LUFS |
| audio | True peak ≤ -1 dBTP | PASS | -3.9 dBTP |
| rules | No government topics (tax, budget, RBI, regulation) | PASS | none found |
| rules | No buy/sell calls | PASS | none found |
| rules | Disclaimer on screen | PASS | Educational only. Not investment advice. |
| rules | Disclaimer in description | PASS |  |
| voice | Real voice recording | WARN | voice file is the synthetic TEST voice; replace with your recording before upload |
| audio | Background music from music/ | WARN | no track tagged 'calm' in music/ — rendered without music |
| thumbnail | Hook is 3–4 words (thumb_a.hook) | PASS | “₹200 a day?” = 3 words |
| thumbnail | Hook is 3–4 words (thumb_b.hook) | PASS | “Small habit, big corpus” = 4 words |
| upload | Title ≤ 100 characters | PASS | 35: What ₹200 a Day Becomes in 20 Years |
| upload | Title ≤ 100 characters | PASS | 39: ₹200 a Day for 20 Years: The Real Maths |
| upload | Title ≤ 100 characters | PASS | 37: The ₹200 Habit That Grows to ₹60 lakh |
| upload | Product link set | WARN | product URL in channel.yaml is still a placeholder |
| variety | At least 4 layouts available | PASS | bar-chart, big-number, comparison, line-chart |
| variety | Hero layout used in the video | PASS | line-chart |
| variety | Script structure not reused within 14 days | PASS | structure: big-number → big-number → line-chart → comparison → big-number |

## On-screen figures vs re-computed

| Where | Fact | On screen | Re-computed | Result |
|---|---|---|---|---|
| hook/number | daily_amount | ₹200 | 200.00 | PASS |
| hook/below | years | 20 | 20.00 | PASS |
| monthly/above | daily_amount | ₹200 | 200.00 | PASS |
| monthly/above | days_per_month | 30 | 30.00 | PASS |
| monthly/number | monthly_amount | ₹6,000 | 6,000.00 | PASS |
| growth/title | years | 20 | 20.00 | PASS |
| growth/series:series_year | series_year | 21 points | 21 points | PASS |
| growth/series:series_value | series_value | 21 points | 21 points | PASS |
| growth/series:series_invested | series_invested | 21 points | 21 points | PASS |
| growth/callout0 | value_at_half | ₹13.9 lakh | 1,394,034.46 | PASS |
| growth/callout1 | future_value | ₹59.9 lakh | 5,994,887.51 | PASS |
| growth/assumption_label | monthly_rate | 1% | 0.01 | PASS |
| growth/assumption_label | annual_effective_rate | 12.7% | 0.13 | PASS |
| compare/left.text | invested | ₹14.4 lakh | 1,440,000.00 | PASS |
| compare/left.bar | invested | bar 1,440,000.00 | 1,440,000.00 | PASS |
| compare/right.text | future_value | ₹59.9 lakh | 5,994,887.51 | PASS |
| compare/right.bar | future_value | bar 5,994,887.51 | 5,994,887.51 | PASS |
| compare/footer | multiple | 4.2× | 4.16 | PASS |
| compare/assumption_label | monthly_rate | 1% | 0.01 | PASS |
| compare/assumption_label | annual_effective_rate | 12.7% | 0.13 | PASS |
| takeaway/number | gain_share | 76% | 0.76 | PASS |
| takeaway/assumption_label | monthly_rate | 1% | 0.01 | PASS |
| takeaway/assumption_label | annual_effective_rate | 12.7% | 0.13 | PASS |
| thumbnail/thumb.number | future_value | ₹60 lakh | 5,994,887.51 | PASS |
| thumbnail/thumb.assumption | monthly_rate | 1% | 0.01 | PASS |
| thumbnail/thumb_a.hook | daily_amount | ₹200 | 200.00 | PASS |
| growth/axis | - | ₹0 | ₹20 lakh | ₹40 lakh | ₹60 lakh | - | PASS |

## Numbers in narration and captions

| Source | Number | Matches | Result |
|---|---|---|---|
| script | ₹200 | daily_amount | PASS |
| script | 20 | years | PASS |
| script | ₹200 | daily_amount | PASS |
| script | 30 | days_per_month | PASS |
| script | ₹6,000 | monthly_amount | PASS |
| script | 1% | monthly_rate | PASS |
| script | 10 | half_years | PASS |
| script | ₹13.9 lakh | value_at_half | PASS |
| script | 10 | half_years | PASS |
| script | ₹46 lakh | gain, second_half_growth | PASS |
| script | ₹14.4 lakh | invested | PASS |
| script | ₹60 lakh | future_value | PASS |
| script | 76% | gain_share | PASS |
| script | ₹200 | daily_amount | PASS |
| captions | ₹200 | daily_amount | PASS |
| captions | 20 | years | PASS |
| captions | ₹200 | daily_amount | PASS |
| captions | 30 | days_per_month | PASS |
| captions | ₹6,000 | monthly_amount | PASS |
| captions | 1% | monthly_rate | PASS |
| captions | 10 | half_years | PASS |
| captions | ₹13.9 lakh | value_at_half | PASS |
| captions | 10 | half_years | PASS |
| captions | ₹46 lakh | gain, second_half_growth | PASS |
| captions | ₹14.4 lakh | invested | PASS |
| captions | ₹60 lakh | future_value | PASS |
| captions | 76% | gain_share | PASS |
| captions | ₹200 | daily_amount | PASS |

## Script lines vs recording

| Scene | Line | Match | Status |
|---|---|---|---|
| hook | What does ₹200 a day become in 20 years? | 100% | ok |
| monthly | ₹200 a day, over 30 days, is ₹6,000 a month. | 100% | ok |
| growth | Let's assume it earns 1% a month. | 86% | ok |
| growth | That's an assumption, not a promise. | 100% | ok |
| growth | After 10 years, you'd have about ₹13.9 lakh. | 100% | ok |
| growth | The next 10 years add about ₹46 lakh more. | 100% | ok |
| compare | In total you put in ₹14.4 lakh, and it grows to about ₹60 lakh. | 100% | ok |
| takeaway | 76% of that is growth, not your money. | 100% | ok |
| takeaway | The real ingredient isn't ₹200. | 100% | ok |
| takeaway | It's time. | 100% | ok |

## Scene timing

| Scene | Start (s) | End (s) |
|---|---|---|
| hook | 0.00 | 4.04 |
| monthly | 4.04 | 8.74 |
| growth | 8.74 | 21.60 |
| compare | 21.60 | 27.62 |
| takeaway | 27.62 | 35.30 |
