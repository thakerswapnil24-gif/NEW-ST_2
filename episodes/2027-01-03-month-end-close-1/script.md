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
  - "The Quick Five-Minute Call (Part {part}/{parts})"
summary: >-
  Month-end close week begins. Mehta Sir needs a quick five-minute call, and Bunty
  has automated the entire close. With one button.
tags: [office comedy, finance humour, month end close, corporate life, intern]
pinned_comment: >-
  Be honest: how long was your last "quick five-minute call"? Part {next_part} is up next.
facts:
  model: constants
  inputs: {part: 1, parts: 3, next_part: 2}
thumbnail:
  style: comedy
  cast: [mehta, priya]
  badge: "PART {part}/{parts}"
  hooks: ["Quick five-minute call?", "Directionally, five minutes"]
overlay: {title: "Month-end close, Day {part} 😅"}
scenes:
  open:
    layout: toon
    heading: "Day one"
    set: office
    cast: [priya]
    stamp: {kicker: "PART {part} OF {parts}", title: "MONTH-END CLOSE", sub: "Nothing can go wrong 🙂"}
  call:
    layout: toon
    heading: "The quick call"
    set: cabin
    cast: [priya, mehta]
    blocking: {priya: {prop: paper, pose: hold}}
  automation:
    layout: toon
    heading: "Bunty automates"
    set: pantry
    cast: [priya, bunty]
  end:
    layout: toon
    end: true
    heading: "Sab theek hai"
    set: office
    cast: [priya]
    stamp: {title: "SAB THEEK HAI.", sub: "Tomorrow: the file 📁"}
    end_kicker: "PART {next_part} NEXT →"
---

[[scene: open]]
PRIYA (happy, med): It's month-end close week. Day one. Nothing can go wrong.

[[scene: call]]
MEHTA (happy, point): Priya! Quick five-minute call?
PRIYA (neutral): Of course, sir.
[beat 1.4: Fifty minutes later...]
MEHTA (smug, explain): And that is why the coffee machine should be its own cost centre.
PRIYA (deadpan, close): Sir, that was fifty minutes.
MEHTA (smug, shrug): Directionally, five.
MEHTA (point): Also, send me the numbers before lunch.
PRIYA (deadpan): Sir, it is lunch.
MEHTA (laugh): Then directionally, breakfast.

[[scene: automation]]
BUNTY (laugh, cheer): Didi, relax. I automated the entire close last night!
PRIYA (shocked): The entire close?
BUNTY (smug, point): Every click. One button.
PRIYA (confused): Which button, Bunty?
BUNTY (happy, explain, react:deadpan): The one that says close.
[beat]
PRIYA (deadpan, close): That's the X on the window.
BUNTY (laugh, cheer): And it works every single time!

[[scene: end]]
PRIYA (deadpan, close): Day one. Sab theek hai.
