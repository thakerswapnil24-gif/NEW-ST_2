---
format: short
genre: comedy
series: sab-theek-hai
batch: 1
voice: ai                 # supporting characters use AI voices; Priya is your recording
pillar: office-comedy
layout: desk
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
scenes:
  open:
    layout: title-card
    heading: "Day one"
    kicker: "PART {part} OF {parts}"
    title: "MONTH-END CLOSE"
    sub: "Day one. Nothing can go wrong."
  call:
    layout: desk
    heading: "The quick call"
    cast: [priya, mehta]
  automation:
    layout: desk
    heading: "Bunty automates"
    cast: [priya, bunty]
    props: [coffee]
  end:
    layout: title-card
    style: end
    heading: "Sab theek hai"
    title: "SAB THEEK HAI."
    kicker: "PART {next_part} NEXT"
    sub: "Tomorrow: the file."
---

[[scene: open]]
PRIYA: It's month-end close week. Day one. Nothing can go wrong.

[[scene: call]]
MEHTA: Priya! Quick five-minute call?
PRIYA: Of course, sir.
[beat 1.0]
MEHTA: And that is why the coffee machine should be its own cost centre.
PRIYA: Sir, that was fifty minutes.
MEHTA: Directionally, five.
MEHTA: Also, send me the numbers before lunch.
PRIYA: Sir, it is lunch.
MEHTA: Then directionally, breakfast.

[[scene: automation]]
BUNTY: Didi, relax. I automated the entire close last night!
PRIYA: The entire close?
BUNTY: Every click. One button.
PRIYA: Which button, Bunty?
BUNTY: The one that says close.
[beat]
PRIYA: That's the X on the window.
BUNTY: And it works every single time!

[[scene: end]]
PRIYA: Day one. Sab theek hai.
