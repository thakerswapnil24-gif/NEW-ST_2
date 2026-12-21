---
format: short
genre: comedy
series: sab-theek-hai
batch: 1
voice: ai
pillar: office-comedy
layout: toon
music_mood: playful
title_options:
  - "Month-End Close, Deadline Day | Sab Theek Hai Pvt. Ltd. (Part {part}/{parts})"
  - "Have You Tried Restarting Yourself? (Part {part}/{parts})"
summary: >-
  Deadline day. The file is gone, Ravi suggests a restart, and the intern's
  one-button automation turns out to be the hero nobody expected.
tags: [office comedy, it support humour, deadline day, intern, corporate life]
pinned_comment: >-
  Who is the Bunty in your office? Tag them. That's the end of batch one.
facts:
  model: constants
  inputs: {part: 3, parts: 3}
thumbnail:
  style: comedy
  cast: [ravi, priya]
  badge: "PART {part}/{parts}"
  hooks: ["Tried restarting yourself?", "The intern saved us"]
overlay: {title: "Deadline day. The file is gone. 😱"}
scenes:
  open:
    layout: toon
    heading: "Deadline day"
    set: office
    cast: [priya]
    stamp: {kicker: "PART {part} OF {parts}", title: "DEADLINE DAY", sub: "The file is gone 😱"}
  it:
    layout: toon
    heading: "Restart Ravi"
    set: it
    cast: [priya, ravi]
    blocking: {priya: {x: 330}, ravi: {x: 760}}
  ping:
    layout: toon-chat
    heading: "The ping"
    group: "Finance Fam"
    me: priya
    set: office
  rescue:
    layout: toon
    heading: "The rescue"
    set: office
    cast: [bunty, priya, mehta]
  end:
    layout: toon
    end: true
    heading: "Books closed"
    set: cabin
    cast: [priya, mehta]
    stamp: {kicker: "SAB THEEK HAI", title: "BOOKS CLOSED.", sub: "See you next month 🎉"}
---

[[scene: open]]
PRIYA (nervous, med): Deadline day. The file is gone.

[[scene: it]]
RAVI (deadpan, phone): Have you tried restarting it?
PRIYA (deadpan): Yes, Ravi.
RAVI (deadpan, close, react:deadpan): Have you tried restarting yourself?
[beat]
PRIYA (smug, think): Honestly? Tempting.
RAVI (neutral, phone): Okay. I will raise a ticket.
PRIYA (confused): For the file?
RAVI (deadpan, close): For you. Restarting yourself.

[[scene: ping]]
MEHTA (react:nervous): Priya, numbers in ten minutes. Directionally.
BUNTY (react:shocked): Didi! Check the backup folder!

[[scene: rescue]]
BUNTY (happy, explain): My automation saves a copy every time it closes the file.
PRIYA (shocked, close): Bunty. You saved the file?
BUNTY (smug, shrug): I automated the close. Saving was a side effect.
PRIYA (happy, cheer): Bunty, you are a genius.
BUNTY (smug, close, react:deadpan): I know. I asked the AI.
[beat]
MEHTA (happy, point): Excellent work. Quick five-minute call to celebrate?
PRIYA (deadpan, close): No, sir.

[[scene: end]]
PRIYA (happy, close): Books closed. Sab theek hai.
