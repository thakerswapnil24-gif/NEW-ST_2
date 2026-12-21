---
format: short
genre: comedy
series: sab-theek-hai
batch: 1
voice: ai                 # supporting characters use AI voices; Priya is your recording
pillar: office-comedy
layout: toon
music_mood: playful
title_options:
  - "Month-End Close, Day One | Sab Theek Hai Pvt. Ltd. (Part {part}/{parts})"
  - "Sir Ki Quick Five-Minute Meeting 😅 (Part {part}/{parts})"
summary: >-
  Month-end close week begins. Mehta Sir calls a quick five-minute meeting, and Bunty
  has automated the entire close. With one button.
tags: [hindi comedy, hinglish, office comedy, finance humour, month end close, corporate life, intern]
pinned_comment: >-
  Sach batao: aapki last "quick five-minute meeting" kitni lambi thi? Part {next_part} next hai.
facts:
  model: constants
  inputs: {part: 1, parts: 3, next_part: 2}
thumbnail:
  style: comedy
  cast: [mehta, priya]
  badge: "PART {part}/{parts}"
  hooks: ["Bas five-minute meeting?", "Directionally, five hi hai"]
overlay: {title: "Month-end close, Din {part} 😅"}
scenes:
  open:
    layout: toon
    heading: "Day one"
    set: desk
    clock: "9:30"
    cast: [priya]
    stamp: {kicker: "PART {part} OF {parts}", title: "MONTH-END CLOSE", sub: "Iss baar sab plan se hoga 🙂"}
  meeting:
    layout: toon
    heading: "The quick meeting"
    set: cabin
    clock: ["11:50", "12:40"]       # moves on at the "Fifty minutes baad..." card
    cast: [priya, mehta]
    blocking: {priya: {prop: paper, pose: hold}}
  automation:
    layout: toon
    heading: "Bunty automates"
    set: pantry
    cast: [priya, bunty]
    blocking: {bunty: {prop: laptop, pose: hold}}   # the laptop shows the window and its X
  end:
    layout: toon
    end: true
    heading: "Sab theek hai"
    set: office
    clock: "6:58"
    cast: [priya]
    stamp: {title: "SAB THEEK HAI.", sub: "Kal: woh file 📁"}
    end_kicker: "PART {next_part} NEXT →"
---

[[scene: open]]
PRIYA (happy, med): Month-end ka pehla din. Iss baar sab plan ke hisaab se hoga.

[[scene: meeting]]
MEHTA (happy, point): Priya, zara cabin mein aana. Quick five-minute meeting. Promise!
[beat 1.4: Fifty minute baad...]
MEHTA (smug, explain): ...aur isiliye coffee machine ka alag cost centre hona chahiye.
PRIYA (deadpan, close): Sir, fifty minute ho gaye.
MEHTA (smug, shrug): Directionally toh five hi hai.
PRIYA (deadpan): Aur lunch time bhi nikal gaya.
MEHTA (happy, point, react:deadpan): Badhiya! Toh lunch pe ek aur quick meeting kar lete hain.
[beat]

[[scene: automation]]
BUNTY (laugh, cheer): Didi, chill karo! Maine poora close automate kar diya hai!
BUNTY (smug, point): Ek click, aur sab close.
PRIYA (confused): Achha? Dikhao.
BUNTY (happy, explain, react:deadpan): Yeh dekho. Yeh laal wala button.
[beat]
PRIYA (deadpan, close): Bunty... yeh toh window ka cross hai.
BUNTY (laugh, cheer): Aur har baar kaam karta hai!

[[scene: end]]
PRIYA (deadpan, close): Pehla din. Sab theek hai.
