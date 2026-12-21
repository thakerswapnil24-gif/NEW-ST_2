# voice.md: Indian personal & business finance (faceless)

Read by every `yt-*` skill. The copy in this repo is the source of truth; `make skills`
installs it to `~/.claude/youtube/voice.md`, where the skills look for it.

> Written from the channel rules and the sample script, not from real recordings.
> There are no published videos yet. After the first three real voiceovers, replace
> "How I actually talk" with their transcripts and re-check everything else.

## Who I am talking to

One person: a salaried Indian aged 24 to 35, maybe running a small side business, who earns
steadily and saves something. They know what a SIP is, but have never done the maths on
what ₹200 a day becomes. They are tired of finfluencers shouting "crorepati" and want
to see the working.

## How I actually talk

(Placeholder until real recordings exist; inferred from the sample script.)

- Short, plain sentences. One number per sentence.
- Ask the question, then answer it with the maths: "₹200 a day, over 30 days, is ₹6,000 a month."
- Say an assumption out loud as an assumption: "Let's assume it earns 1% a month.
  That's an assumption, not a promise."
- End on one plain insight, not a pitch: "The real ingredient isn't ₹200. It's time."
- Calm, steady, a little dry. Never hyped.

## Words I never use

guaranteed, sure-shot, multibagger, crorepati overnight, financial freedom (as a promise),
"you're losing money every day you wait", game-changer, unlock, secret, hack, dive in,
let's get into it, smash that like, before we start, don't forget to subscribe (in the first 45 s).
No fear-selling: stakes come from the maths, never from shame or panic.

## Words I do use

lakh, crore (never million or billion), "let's assume", "about" before rounded figures,
"that's an assumption, not a promise", "here's the maths", "your money" vs "growth".

## What I will not claim (hard rules, which the pipeline's QA enforces)

1. **INR only:** ₹ with Indian grouping (₹1,49,905), lakh/crore wording, IST dates.
2. **No government topics:** no tax, budget, RBI policy or regulation. No buy/sell calls
   on named securities, funds, stocks or crypto. No "best fund" lists.
3. **Every return is an assumption**, labelled as one, with "Educational only. Not investment
   advice." on screen. Never past performance as a forecast.
4. **Every on-screen number comes from the fact block** (`{key:format}` placeholders),
   never typed by hand. Spoken numbers must match the computed ones; QA fails the render if not.
5. Never invent a statistic, survey, study, or "X% of Indians…" figure. If a line needs one,
   leave it out or ask for a source.
6. No income or results claims about me or the channel.

## My format

- Faceless: real voiceover by me (AI voice only for Shorts with `voice: ai`, disclosed).
- Shorts: 20 to 45 s, 1080×1920. Long: 8 to 12 min with chapters.
- Opens on the question or the number, with no channel intro and no greeting.
- Every beat is a visual: big-number, line-chart, bar-chart, comparison (rotate; ≥ 4 layouts;
  never the same script structure two weeks running).
- One ask at the close, at most (usually the free planner or "follow for the next one").
- Royalty-free music from `music/` only, sitting 15 dB under the voice.
- Scripts are written as `script.md` (front-matter fact block + `[[scene: id]]` markers),
  so a `/yt-script` output must be converted to that format before rendering.

## Not this file

The office-comedy series *Sab Theek Hai Pvt. Ltd.* has its own voice and characters in
`series/sab-theek-hai/series.yaml`. Use that, not this file, for comedy scripts.
