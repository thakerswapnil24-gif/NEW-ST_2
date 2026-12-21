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
  - "Khud Ko Restart Karke Dekha? (Part {part}/{parts})"
summary: >-
  Deadline day. The file is gone, Ravi suggests a restart, and the intern's
  one-button automation turns out to be the hero nobody expected.
tags: [hindi comedy, hinglish, office comedy, it support humour, deadline day, intern, corporate life]
pinned_comment: >-
  Aapke office ka Bunty kaun hai? Tag karo. Batch one yahin khatam.
facts:
  model: constants
  inputs: {part: 3, parts: 3}
thumbnail:
  style: comedy
  cast: [ravi, priya]
  badge: "PART {part}/{parts}"
  hooks: ["Khud ko restart kiya?", "Intern ne bacha liya"]
overlay: {title: "Deadline ka din. File gayab. 😱"}
scenes:
  open:
    layout: toon
    heading: "Deadline day"
    set: desk
    clock: "9:30"
    cast: [priya]
    stamp: {kicker: "PART {part} OF {parts}", title: "DEADLINE DAY", sub: "File gayab hai 😱"}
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
    set: it
    clock: "5:50"
  rescue:
    layout: toon
    heading: "The rescue"
    set: office
    clock: "5:52"
    cast: [bunty, priya, mehta]
  end:
    layout: toon
    end: true
    heading: "Books closed"
    set: cabin
    clock: "6:00"
    cast: [priya, mehta]
    blocking: {priya: {prop: paper, pose: hold}}   # she hands over the numbers
    stamp: {kicker: "SAB THEEK HAI", title: "BOOKS CLOSED.", sub: "Agle mahine milte hain 🎉"}
---

[[scene: open]]
PRIYA (nervous, med): Deadline ka din. Aur file gayab hai.

[[scene: it]]
RAVI (deadpan, explain): Restart karke dekha?
PRIYA (deadpan): Haan, Ravi.
RAVI (deadpan, close, react:deadpan): Khud ko restart karke dekha?
[beat]
PRIYA (smug, think): Sach bolun? Mann toh hai.
RAVI (neutral, type): Theek hai. Main ticket raise kar deta hoon.
PRIYA (confused): File ke liye?
RAVI (deadpan, close): Aapke liye. Khud ko restart karne ka.

[[scene: ping]]
MEHTA (react:nervous): Priya, ten minute mein numbers. Directionally.
BUNTY (react:shocked): Didi! Backup folder check karo!

[[scene: rescue]]
BUNTY (happy, explain): Meri automation har baar file close karte waqt ek copy save karti hai.
PRIYA (shocked, close): Bunty. Tumne file save ki?
BUNTY (smug, shrug): Maine close automate kiya tha. Save hona toh side effect hai.
PRIYA (happy, cheer): Bunty, tum genius ho!
BUNTY (smug, close, react:deadpan): Pata hai. AI se poocha tha.
[beat]
MEHTA (happy, point): Excellent work! Celebrate karne ke liye ek quick five-minute meeting?
PRIYA (deadpan, close): Nahi, sir.

[[scene: end]]
PRIYA (happy, close): Books close. Sab theek hai.
