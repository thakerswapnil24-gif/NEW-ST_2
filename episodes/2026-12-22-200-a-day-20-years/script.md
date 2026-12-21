---
format: short                 # short | long
voice: me                     # me | ai  (ai allowed for Shorts only)
pillar: personal-money-maths
layout: line-chart            # hero layout; QA checks it rotates between episodes
music_mood: calm
product: sip-goal-planner
# Anything numeric on screen or in titles is a {key:format} placeholder,
# filled from the computed facts below. Typed digits on screen fail QA.
title_options:
  - "What {daily_amount:inr} a Day Becomes in {years} Years"
  - "{daily_amount:inr} a Day for {years} Years: The Real Maths"
  - "The {daily_amount:inr} Habit That Grows to {future_value:lakh0}"
summary: >-
  {daily_amount:inr} a day is {monthly_amount:inr} a month. Invested for {years} years
  at an assumed {monthly_rate:pct} a month, it grows to about {future_value:lakh1}.
  Most of that is growth, not your own money.
tags: [200 rupees a day, daily savings, sip maths]
pinned_comment: >-
  Assumption check: {monthly_rate:pct} a month is about {annual_effective_rate:pct1} a year.
  Returns are not guaranteed. What daily amount should I run next?
thumbnail:
  number: "{future_value:lakh0}"
  hooks: ["{daily_amount:inr} a day?", "Small habit, big corpus"]
facts:
  model: sip
  inputs:
    daily_amount: 200          # ₹ per day
    days_per_month: 30         # assumption: 30-day month
    monthly_rate: 0.01         # ASSUMED return, 1% a month; not guaranteed
    months: 240                # 20 years
    timing: start              # deposit at the start of each month
scenes:
  hook:
    heading: "The {daily_amount:inr} question"
    layout: big-number
    number: "{daily_amount:inr}"
    above: "A DAILY HABIT OF"
    below: "for {years} years?"
  monthly:
    heading: "From daily to monthly"
    layout: big-number
    above: "{daily_amount:inr} × {days_per_month} days"
    number: "{monthly_amount:inr}"
    below: "every month"
  growth:
    heading: "Compounding at work"
    layout: line-chart
    title: "Value over {years} years"
    x: series_year
    x_label: "Year"
    series:
      - {key: series_value, label: "Value (assumed return)", color: accent2}
      - {key: series_invested, label: "What you put in", color: neutral}
    callouts:
      - {at: half_years, series: series_value, text: "{value_at_half:lakh1}"}
      - {at: years, series: series_value, text: "{future_value:lakh1}"}
  compare:
    heading: "Paid in vs grown to"
    layout: comparison
    left: {label: "You put in", value: invested, text: "{invested:lakh1}", color: neutral}
    right: {label: "It grows to", value: future_value, text: "{future_value:lakh1}", color: accent}
    footer: "{multiple:multiple} what you invested"
  takeaway:
    heading: "The real ingredient"
    layout: big-number
    above: "OF THE FINAL AMOUNT"
    number: "{gain_share:pct0}"
    below: "is growth, not your money"
---

[[scene: hook]]
What does ₹200 a day become in 20 years?

[[scene: monthly]]
₹200 a day, over 30 days, is ₹6,000 a month.

[[scene: growth]]
Let's assume it earns 1% a month. That's an assumption, not a promise.
After 10 years, you'd have about ₹13.9 lakh.
The next 10 years add about ₹46 lakh more.

[[scene: compare]]
In total you put in ₹14.4 lakh, and it grows to about ₹60 lakh.

[[scene: takeaway]]
76% of that is growth, not your money.
The real ingredient isn't ₹200. It's time.
