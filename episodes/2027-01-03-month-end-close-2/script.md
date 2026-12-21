---
format: short
genre: comedy
series: sab-theek-hai
batch: 1
voice: ai
pillar: office-comedy
layout: toon-chat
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
overlay: {title: "The file. The final file. 😩"}
scenes:
  open:
    layout: toon
    heading: "Day two"
    set: office
    cast: [priya]
    stamp: {kicker: "PART {part} OF {parts}", title: "MONTH-END CLOSE", sub: "Day two. The file opened. Mostly."}
  chat:
    layout: toon-chat
    heading: "Finance Fam"
    group: "Finance Fam"
    me: priya
    set: office
  crash:
    layout: toon
    heading: "Not responding"
    set: it
    cast: [priya, sheet]
    blocking: {sheet: {on: desk, x: 800}}
  end:
    layout: toon
    end: true
    heading: "Sab theek hai"
    set: it
    cast: [priya, sheet]
    blocking: {sheet: {on: desk, x: 800}}
    stamp: {title: "SAB THEEK HAI.", sub: "Mostly 🫠"}
    end_kicker: "PART {next_part} NEXT →"
---

[[scene: open]]
PRIYA (happy, med): Month-end close. Day two. The file has opened. Mostly.

[[scene: chat]]
MEHTA: Team, please share the final file.
BUNTY: Sharing final file.
BUNTY: Sorry, that was final final.
BUNTY (react:shocked): Okay, this one is final final real.
MEHTA: Why are there three final files?
BUNTY: Backup, sir.
KAVITA (react:deadpan): Reminder! Fun Friday is mandatory. Attendance is optional. It is also tracked.
PRIYA (deadpan): Kavita, we are closing the books.
KAVITA (react:deadpan): Perfect. Close them at the karaoke.

[[scene: crash]]
SHEET (nervous): Not responding.
PRIYA (shocked, close): No. No, no, no. I didn't save.
PRIYA (sad): Please. Just respond.
SHEET (smug, close, react:shocked): I heard you. I am choosing not to respond.
[beat]
SHEET (happy): Would you like to send feedback?
PRIYA (angry, close): Ravi!

[[scene: end]]
PRIYA (deadpan, close): Sab theek hai. Mostly.
