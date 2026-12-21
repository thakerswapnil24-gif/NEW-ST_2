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
tags: [hindi comedy, hinglish, office comedy, excel humour, group chat, month end close, corporate life]
pinned_comment: >-
  Office mein sabse worst file name kaunsa dekha hai? Part {next_part} next hai.
facts:
  model: constants
  inputs: {part: 2, parts: 3, next_part: 3}
thumbnail:
  style: comedy
  cast: [sheet, priya]
  badge: "PART {part}/{parts}"
  hooks: ["Final final REAL", "Save nahi kiya!"]
overlay: {title: "File. Final file. Final final file. 😩"}
scenes:
  open:
    layout: toon
    heading: "Day two"
    set: desk
    clock: "9:30"
    cast: [priya]
    stamp: {kicker: "PART {part} OF {parts}", title: "MONTH-END CLOSE", sub: "Doosra din. File khul gayi. Almost."}
  chat:
    layout: toon-chat
    heading: "Finance Fam"
    group: "Finance Fam"
    me: priya
    set: desk
    clock: "11:15"
  crash:
    layout: toon
    heading: "Not responding"
    set: desk                   # Priya's own desk; she shouts across the floor for IT
    clock: "4:40"
    cast: [priya, sheet]
    blocking: {sheet: {on: desk, x: 800}}
  end:
    layout: toon
    end: true
    heading: "Sab theek hai"
    set: desk
    clock: "7:10"
    cast: [priya, sheet]
    blocking: {sheet: {on: desk, x: 800}}
    stamp: {title: "SAB THEEK HAI.", sub: "Almost 🫠"}
    end_kicker: "PART {next_part} NEXT →"
---

[[scene: open]]
PRIYA (happy, med): Month-end close, doosra din. File khul gayi hai. Almost.

[[scene: chat]]
MEHTA: Team, final file share karo please.
BUNTY: Final file share kar raha hoon.
BUNTY: Sorry, woh final final thi.
BUNTY (react:shocked): Yeh wali final final real hai.
BUNTY: Aur yeh FINAL_FINAL_REAL_USE_THIS.
MEHTA: Chaar final files? Chaaron print karke cabin mein lao.
KAVITA (react:deadpan): Reminder! Fun Friday mandatory hai. Attendance optional hai. Par track hogi.
PRIYA (deadpan): Kavita, hum books close kar rahe hain.
KAVITA (react:deadpan): Perfect! Books close hone pe closing ceremony karenge. Attendance lagegi.

[[scene: crash]]
SHEET (nervous): Not responding.
PRIYA (shocked, close): Nahi. Nahi nahi nahi. Maine save nahi kiya.
PRIYA (sad): Please. Bas respond kar de.
SHEET (smug, close, react:shocked): I heard you. I am choosing not to respond.
[beat]
SHEET (happy): Would you like to send feedback?
PRIYA (angry, close): Ravi!

[[scene: end]]
PRIYA (deadpan, close): Sab theek hai. Almost.
