---
format: short
genre: comedy
series: sab-theek-hai
batch: 1
voice: ai
pillar: office-comedy
layout: chat
music_mood: playful
title_options:
  - "Month-End Close, Day Two | Sab Theek Hai Pvt. Ltd. (Part {part}/{parts})"
  - "FINAL_FINAL_REAL.xlsx (Part {part}/{parts})"
summary: >-
  Day two. The team group chat shares the final file. Then the final final file.
  Kavita announces mandatory fun. The spreadsheet stops responding.
tags: [office comedy, excel humour, group chat, month end close, corporate life]
pinned_comment: >-
  What is the worst file name you have seen at work? Part {next_part} is up next.
facts:
  model: constants
  inputs: {part: 2, parts: 3, next_part: 3}
thumbnail:
  style: comedy
  cast: [sheet, priya]
  badge: "PART {part}/{parts}"
  hooks: ["Final final REAL", "I didn't save"]
scenes:
  open:
    layout: title-card
    heading: "Day two"
    kicker: "PART {part} OF {parts}"
    title: "MONTH-END CLOSE"
    sub: "Day two. The file has opened. Mostly."
  chat:
    layout: chat
    heading: "Finance Fam"
    group: "Finance Fam"
    me: priya
  crash:
    layout: desk
    heading: "Not responding"
    cast: [priya, sheet]
  end:
    layout: title-card
    style: end
    heading: "Sab theek hai"
    title: "SAB THEEK HAI."
    kicker: "PART {next_part} NEXT"
    sub: "Mostly."
---

[[scene: open]]
PRIYA: Month-end close. Day two. The file has opened. Mostly.

[[scene: chat]]
MEHTA: Team, please share the final file.
BUNTY: Sharing final file.
BUNTY: Sorry, that was final final.
BUNTY: Okay, this one is final final real.
MEHTA: Why are there three final files?
BUNTY: Backup, sir.
KAVITA: Reminder! Fun Friday is mandatory. Attendance is optional. It is also tracked.
PRIYA: Kavita, we are closing the books.
KAVITA: Perfect. Close them at the karaoke.

[[scene: crash]]
SHEET: Not responding.
PRIYA: No. No, no, no. I didn't save.
PRIYA: Please. Just respond.
SHEET: I heard you. I am choosing not to respond.
[beat]
SHEET: Would you like to send feedback?
PRIYA: Ravi!

[[scene: end]]
PRIYA: Sab theek hai. Mostly.
