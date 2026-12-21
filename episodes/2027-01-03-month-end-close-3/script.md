---
format: short
genre: comedy
series: sab-theek-hai
batch: 1
voice: ai
pillar: office-comedy
layout: desk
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
scenes:
  open:
    layout: title-card
    heading: "Deadline day"
    kicker: "PART {part} OF {parts}"
    title: "MONTH-END CLOSE"
    sub: "Deadline day. The file is gone."
  it:
    layout: desk
    heading: "Restart Ravi"
    cast: [priya, ravi]
  ping:
    layout: chat
    heading: "The ping"
    group: "Finance Fam"
    me: priya
  rescue:
    layout: desk
    heading: "The rescue"
    cast: [bunty, priya, mehta]
  end:
    layout: title-card
    style: end
    heading: "Books closed"
    title: "BOOKS CLOSED."
    kicker: "SAB THEEK HAI"
    sub: "See you next month."
---

[[scene: open]]
PRIYA: Deadline day. The file is gone.

[[scene: it]]
RAVI: Have you tried restarting it?
PRIYA: Yes, Ravi.
RAVI: Have you tried restarting yourself?
[beat]
PRIYA: Honestly? Tempting.
RAVI: Okay. I will raise a ticket.
PRIYA: For the file?
RAVI: For you. Restarting yourself.

[[scene: ping]]
MEHTA: Priya, numbers in ten minutes. Directionally.
BUNTY: Didi! Check the backup folder!

[[scene: rescue]]
BUNTY: My automation saves a copy every time it closes the file.
PRIYA: Bunty. You saved the file?
BUNTY: I automated the close. Saving was a side effect.
PRIYA: Bunty, you are a genius.
BUNTY: I know. I asked the AI.
[beat]
MEHTA: Excellent work. Quick five-minute call to celebrate?
PRIYA: No, sir.

[[scene: end]]
PRIYA: Books closed. Sab theek hai.
