# Sab Theek Hai Pvt. Ltd. — office comedy series

A finance team where everything is fine (it isn't). One theme per batch, 3 parts,
45–60 s each: **Part 1 sets up, Part 2 escalates, Part 3 pays off** (with a callback
planted in Part 1). Light-hearted, relatable, never mean. Characters and company are fictional.

## Cast (`series.yaml`; backstories, speech and rules in [CHARACTERS.md](CHARACTERS.md))
| Character | Role | Running gag | Voice |
|---|---|---|---|
| Priya | FP&A analyst, narrator (side braid, teal kurta) | The deadpan look | **you** |
| Mehta Sir | Finance head | "Quick five-minute meeting" (it's 50) / "Directionally…" | AI |
| Bunty | Intern | "I automated it!" — accidentally right | AI |
| Kavita (HR) | Head of Fun | Fun is compulsory, attendance is tracked | AI |
| Restart Ravi | IT | "Have you tried restarting…" | AI |
| FINAL_FINAL_REAL.xlsx | A spreadsheet | Not responding, by choice | AI |

**Setting:** 4th floor, finance bay. A wall clock that tells the scene's time, a coffee machine that's out of order, and the "Finance Fam" group chat.

## Look (`style: toon`)
Full-screen cartoon, modelled on how popular Hindi office-comedy Shorts are put together (original
characters and sets): illustrated **sets** (`office`, `desk` = Priya's desk, `cabin`, `pantry`, `it`), big outlined characters
with **expressions** and **poses**, **camera cuts** (wide → medium → close-up, punch-in, shake on a shock),
a red **title box** on top, outlined **subtitles** with the spoken word in yellow, a **"Wait for the end 😂"**
hook, **stamps** for the open/end titles, **time-skip cards**, and **sound effects** synthesised in code
(whoosh, thud, boing, sting, ding, pop; no downloaded audio).

Layouts: `toon` (a scene on a set) and `toon-chat` (the Finance Fam chat on a phone, Priya reacting
in a bubble). The old `title-card` / `desk` / `chat` layouts still exist for the flat style.

## Language: Hinglish (`language: hinglish`)
Dialogue is Hinglish in **Roman script**, like popular Hindi office-comedy Shorts; subtitles show it as
written. Hindi words are spoken as Hindi because the TTS reads them from a Devanagari lexicon
(`pipeline/hinglish.py`, plus `hinglish_words` in `series.yaml` for names and new words); any word not in
it is read as English, and `qa.md` lists those words per episode so a missed Hindi word is easy to spot.
English words are voiced from Indian-English spellings (`EN_IN` in the same file: cabin → केबिन), because
Kokoro otherwise reads English with British rules ("ka-bin", "ristaat"). **Check by ear** after any script
change: `python3 tools/listen_check.py episodes/<folder>` voices every line, transcribes it back and lists
words that were not heard as written.
Spell Hindi the common way (`hai, nahi, woh, toh, mein`); avoid Hindi words that are also English words
(`the, to, do, me, is, use`): write `toh`, `mein`.

## How the AI voices act (`pipeline/delivery.py`)

Each line is said in its mood: the first mood in its direction (`MEHTA (smug, explain):`), else the
character's `mood:`. The mood sets speed, pitch, how far the pitch moves, and energy: shocked is quick,
high and swinging; deadpan is slower, lower and flat. So **the direction you write is how the line is
acted**: pick it for the delivery, not only for the face. Moods: neutral, happy, laugh, smug, deadpan,
confused, shocked, nervous, angry.
Per character in `series.yaml`: `range:` narrows or widens every mood (Ravi 0.85, calm; the spreadsheet
0.7, a system dialog), and `formant:` sets the timbre (Bunty 1.06, younger; Ravi 0.92, deeper; same base voice).
Turn-taking: 0.3 s after a question or exclamation, 0.25 s when the same speaker goes on, 0.4 s otherwise.

## Picture and words must agree
Write what the viewer sees: a face-to-face scene is a **meeting**, not a call; a phone line uses
`pose: phone` with the other person off-screen or in `toon-chat`; a line about a screen needs one in shot
(`set: desk`, or `prop: laptop`); set each scene's `clock:` to the time the dialogue implies
(`clock: ["11:50", "12:40"]` moves on at a time-skip card).

## Script format
```
[[scene: meeting]]
MEHTA (happy, point): Priya, zara cabin mein aana. Ek quick five-minute meeting.
PRIYA: Haan sir, bilkul.
[beat 1.4: Fifty minute baad...]    # pause with a time-skip card
PRIYA (deadpan, close): Sir, fifty minute ho gaye.
BUNTY (react:deadpan): Jis pe close likha hai.
[beat]                                # pause (0.8 s): cut to the listener's reaction
```
Tags in brackets are optional; the director picks sensible defaults.
**Punctuation is delivery** (the AI voices follow it; it also tells you how to read Priya's lines):
`...` a pause or trailing off (`Sir, abhi numbers bhejne hain...`), `...` at the start = mid-sentence after a
cut, `!` energy, `?!` disbelief, `,` a breath. One thought per sentence. Hindi grammar: a number keeps
"minute" singular (`fifty minute ho gaye`); use complete spoken forms (`kar diya hai`, `daba deta hai`).
- **emotion:** neutral happy laugh shocked angry sad smug deadpan confused nervous
- **shot:** wide two med close
- **pose:** rest hips point explain shrug phone facepalm cheer think hold type
- **react:&lt;emotion&gt;:** the listener's face in the reaction shot after a `[beat]`

Scene options in front-matter: `set`, `clock`, `cast`, `blocking: {sheet: {on: desk, x: 800}, priya: {prop: paper}}` (props: phone, paper, mug, laptop),
`stamp: {kicker, title, sub}`, `end: true`, `end_kicker`. Episode `overlay: {title}` sets the red title box.
Numbers in on-screen text use placeholders (`PART {part} OF {parts}`), the same rule as the finance videos.

## Recording your lines
`voice.m4a` holds **only Priya's lines, in script order, spoken in Hinglish as written**, with a short pause between them. The pipeline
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
