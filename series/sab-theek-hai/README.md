# Sab Theek Hai Pvt. Ltd. — office comedy series

A finance team where everything is fine (it isn't). One theme per batch, 3 parts,
45–60 s each: **Part 1 sets up, Part 2 escalates, Part 3 pays off** (with a callback
planted in Part 1). Light-hearted, relatable, never mean. Characters and company are fictional.

## Cast (`series.yaml`)
| Character | Role | Running gag | Voice |
|---|---|---|---|
| Priya | FP&A analyst, narrator (side braid, teal kurta) | The deadpan look | **you** |
| Mehta Sir | Finance head | "Quick five-minute call" (it's 50) / "Directionally…" | AI |
| Bunty | Intern | "I automated it!" — accidentally right | AI |
| Kavita (HR) | Head of Fun | Fun is mandatory, attendance is tracked | AI |
| Restart Ravi | IT | "Have you tried restarting…" | AI |
| FINAL_FINAL_REAL.xlsx | A spreadsheet | Not responding, by choice | AI |

**Setting:** 4th floor, finance bay. Wall clock stuck at 6:58, a coffee machine that's out of order, and the "Finance Fam" group chat.

## Look (`style: toon`)
Full-screen cartoon, modelled on how popular Hindi office-comedy Shorts are put together (original
characters and sets): illustrated **sets** (`office`, `cabin`, `pantry`, `it`), big outlined characters
with **expressions** and **poses**, **camera cuts** (wide → medium → close-up, punch-in, shake on a shock),
a red **title box** on top, outlined **subtitles** with the spoken word in yellow, a **"Wait for the end 😂"**
hook, **stamps** for the open/end titles, **time-skip cards**, and **sound effects** synthesised in code
(whoosh, thud, boing, sting, ding, pop; no downloaded audio).

Layouts: `toon` (a scene on a set) and `toon-chat` (the Finance Fam chat on a phone, Priya reacting
in a bubble). The old `title-card` / `desk` / `chat` layouts still exist for the flat style.

## Script format
```
[[scene: call]]
MEHTA (happy, point): Priya! Quick five-minute call?
PRIYA: Of course, sir.
[beat 1.4: Fifty minutes later...]   # pause with a time-skip card
PRIYA (deadpan, close): Sir, that was fifty minutes.
BUNTY (react:deadpan): The one that says close.
[beat]                                # pause (0.8 s): cut to the listener's reaction
```
Tags in brackets are optional; the director picks sensible defaults.
- **emotion:** neutral happy laugh shocked angry sad smug deadpan confused nervous
- **shot:** wide two med close
- **pose:** rest hips point explain shrug phone facepalm cheer think hold type
- **react:&lt;emotion&gt;:** the listener's face in the reaction shot after a `[beat]`

Scene options in front-matter: `set`, `cast`, `blocking: {sheet: {on: desk, x: 800}, priya: {prop: paper}}`,
`stamp: {kicker, title, sub}`, `end: true`, `end_kicker`. Episode `overlay: {title}` sets the red title box.
Numbers in on-screen text use placeholders (`PART {part} OF {parts}`), the same rule as the finance videos.

## Recording your lines
`voice.m4a` holds **only Priya's lines, in script order**, with a short pause between them. The pipeline
finds each line, cuts it, slots it between the AI lines, and QA flags any line you skipped or changed.
Until you record, a labelled test voice reads Priya (QA warns).

## Two-week cycle (about 90 minutes of your time)
| Day | Step | Command / who |
|---|---|---|
| Wk1 Mon | Pick a theme from the backlog | you, 10 min |
| Wk1 Mon | Scaffold the batch | `make comedy-batch THEME="Appraisal season" WEEK=2027-01-11` |
| Wk1 Tue | Write 3 scripts into the scaffolds (Claude) | — |
| Wk1 Wed | Punch-up: cut weak jokes, add one real office truth | you, 15 min |
| Wk1 Thu | Record Priya's lines for all 3 parts | you, 20 min |
| Wk1 Fri | Build + QA | `make batch B="episodes/*-appraisal-season-*"` |
| Wk1 Sat | Review at 2× speed | you, 15 min |
| Wk1 Sun | Schedule all 3 in Studio from each `out/upload.md`: Part 1 12:00, Part 2 16:00, Part 3 20:00 IST (pin "Part 2 →") | you, 10 min each |
| Wk2 Sun | Retro: which part held viewers; keep the best gag | you + Claude, 10 min |

## Theme backlog
Appraisal season · team offsite · new software rollout · splitting the team-lunch bill on UPI · Diwali
party committee · the reply-all disaster · intern's first week · Excel crashed before saving · annual
planning ("just directionally"). Avoid the word "budget": QA treats it as a government topic.
