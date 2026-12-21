import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline import finance, fmt, qa_models, qa_numbers, script  # noqa: E402
from pipeline.transcribe import align  # noqa: E402

EP = Path(__file__).resolve().parent.parent / "episodes" / "2026-12-22-200-a-day-20-years"
SIP = dict(daily_amount=200, days_per_month=30, monthly_rate=0.01, months=240, timing="start")


@pytest.mark.parametrize("x,s", [(0, "₹0"), (999, "₹999"), (1000, "₹1,000"), (149905, "₹1,49,905"),
                                 (1440000, "₹14,40,000"), (14940000, "₹1,49,40,000"),
                                 (5994887.51, "₹59,94,888"), (-25000, "-₹25,000")])
def test_inr_grouping(x, s):
    assert fmt.inr(x) == s


def test_lakh_crore_pct():
    assert fmt.lakh(1440000, 1) == "₹14.4 lakh"
    assert fmt.lakh(5994887.5, 0) == "₹60 lakh"
    assert fmt.crore(12500000, 2) == "₹1.25 crore"
    assert fmt.compact(150000000) == "₹15 crore"
    assert fmt.pct(0.01) == "1%" and fmt.pct(0.126825, 1) == "12.7%"
    assert fmt.multiple(4.1631) == "4.2×"


def test_sip_against_hand_calculation():
    f = finance.sip(SIP)
    # 6000 * ((1.01^240 - 1) / 0.01) * 1.01
    assert f["future_value"] == pytest.approx(6000 * ((1.01 ** 240 - 1) / 0.01) * 1.01)
    assert f["invested"] == 1_440_000
    assert round(f["future_value"]) == 59_94_888


def test_models_agree():
    a, b = finance.sip(SIP), qa_models.sip(SIP)
    for k in ("future_value", "value_at_half", "gain", "multiple", "annual_effective_rate"):
        assert a[k] == pytest.approx(b[k], rel=1e-12)
    assert a["series_value"] == pytest.approx(b["series_value"], rel=1e-12)
    end = dict(SIP, timing="end")
    assert finance.sip(end)["future_value"] == pytest.approx(qa_models.sip(end)["future_value"], rel=1e-12)


def test_template_and_literal_digits():
    facts = finance.sip(SIP)
    shown, used = fmt.render_template("{daily_amount:inr} × {days_per_month} days", facts)
    assert shown == "₹200 × 30 days" and len(used) == 2
    assert fmt.literal_digits("{daily_amount:inr} for 20 years") == ["20"]
    with pytest.raises(KeyError):
        fmt.render_template("{nope:inr}", facts)


def test_number_reader():
    n = qa_numbers.parse("about ₹13.9 lakh and ₹6,000 at 1% for 20 years, 4.2×")
    kinds = [(x["kind"], round(x["value"], 4)) for x in n]
    assert kinds == [("currency", 1390000.0), ("currency", 6000.0), ("percent", 0.01),
                     ("plain", 20.0), ("multiple", 4.2)]
    assert not qa_numbers.parse("₹1,440,000")[0]["grouping_ok"]      # western grouping rejected
    facts = qa_models.sip(SIP)
    assert qa_numbers.match_any(qa_numbers.parse("₹60 lakh")[0], facts, "sip") == ["future_value"]
    assert qa_numbers.match_any(qa_numbers.parse("₹61 lakh")[0], facts, "sip") == []


def test_alignment_flags_skips_and_changes():
    ep = script.load(EP)
    words, t = [], 0.0
    for tok in ep.tokens:
        if tok.sentence == 2:          # reader skipped the 3rd sentence
            continue
        w = tok.text
        if tok.sentence == 4 and tok.norm == "have":
            w = "get"
        words.append({"word": w, "start": t, "end": t + 0.3})
        t += 0.35
    al = align(ep, words)
    st = {i: s["status"] for i, s in enumerate(al["sentences"])}
    assert st[2] == "skipped"
    assert st[0] == "ok"
    assert all(v is not None for v in al["scene_starts"].values())
    assert al["substitutions"] == [{"script": "have", "heard": "get", "at": al["substitutions"][0]["at"]}]
    assert any(c.get("substituted") and c["text"] == "have" for c in al["captions"])


def test_merge_split_numbers():
    from pipeline.transcribe import merge_split_numbers
    ws = [{"word": "13", "start": 0, "end": 1}, {"word": ".9", "start": 1, "end": 2},
          {"word": "lakh", "start": 2, "end": 3}, {"word": "1", "start": 3, "end": 4},
          {"word": "%", "start": 4, "end": 5}]
    assert [w["word"] for w in merge_split_numbers(ws)] == ["13.9", "lakh", "1%"]


def test_dialogue_script_parsing():
    ep = script.load(EP.parent / "2027-01-03-month-end-close-1")
    assert ep.is_dialogue and ep.lines[0]["speaker"] == "priya"
    assert ep.lines[1]["text"] == "Priya, zara cabin mein aana. Quick five-minute meeting. Promise!"
    beats = [l["pause_after"] for l in ep.lines if l["pause_after"]]
    assert beats == [1.4, 0.8, 0.8]
    assert ep.lines[1]["beat_card"] == "Fifty minute baad..."
    assert ep.lines[1]["tags"] == ["happy", "point"]        # MEHTA (happy, point): ...
    assert all(t.line >= 0 for t in ep.tokens)


def test_hinglish_tts_and_fold():
    from pipeline import hinglish
    lex = hinglish.LEXICON
    # Hindi from the lexicon, English in its Indian spelling (British rules said "ka-bin")
    assert hinglish.to_tts("Sir, fifty minute ho gaye.", lex) == "सर, फ़िफ़्टी मिनट हो गए."
    assert hinglish.to_tts("Zara cabin mein aana.", lex) == "ज़रा केबिन में आना."
    assert "ख़" not in hinglish.to_tts("Khud ko restart karke dekha?", lex)   # voice drops ख़
    assert hinglish.english_words("Maine save nahi kiya, xyzzy.", lex) == ["xyzzy"]
    # Hinglish has no fixed spelling; Whisper may also write Devanagari
    for a, b in [("woh", "wo"), ("theek", "thik"), ("nahin", "नहीं"), ("mein", "में"), ("maine", "मैंने"),
                 ("chahiye", "चाहिए"), ("button", "बटन"), ("fifty", "फिफ्टी")]:
        assert hinglish.fold(a) == hinglish.fold(b), (a, b)
    assert hinglish.fold("kal") != hinglish.fold("close")


def test_hinglish_alignment_tolerates_spelling():
    from pipeline.transcribe import align
    ep = script.load(EP.parent / "2027-01-03-month-end-close-3")
    line = ep.lines[0]                         # "Aaj deadline hai. Aur file gayab hai."
    toks = [t for t in ep.tokens if t.line == line["idx"]]
    import dataclasses
    sub = dataclasses.replace(ep, tokens=toks)
    heard = ["Aaj", "deadline", "he.", "Or", "file", "ग़ायब", "hai."]
    al = align(sub, [{"word": w, "start": i * .3, "end": i * .3 + .25} for i, w in enumerate(heard)])
    assert al["sentences"][0]["status"] == "ok", al["sentences"]


def test_scene_clock():
    from pipeline.layouts.toon import clock_times
    assert clock_times(None) == [(6, 58)]
    assert clock_times(["11:50", "12:40"]) == [(11, 50), (0, 40)]


def test_toon_director_plan():
    from pipeline.toon import director
    ep = script.load(EP.parent / "2027-01-03-month-end-close-1")
    chars = ep.series["characters"]
    t, lines = 0.0, []
    for l in ep.lines:
        lines.append({**l, "start": t, "end": t + 2.0})
        t += 2.4 + l["pause_after"]
    cfg = ep.meta["scenes"]["automation"]
    sl = [l for l in lines if l["scene"] == "automation"]
    cast = director.blocking(cfg, sl, (610, 910))
    plan = director.plan(cfg, sl, cast, chars)
    assert plan["shots"][0]["kind"] == "wide"
    beat = next(l for l in sl if l["pause_after"])
    react = [s for s in plan["shots"] if abs(s["t"] - (beat["end"] + 0.15)) < 1e-6]
    assert react and react[0]["who"] == "priya" and react[0]["kind"] == "close"
    assert any(c["kind"] == "sting" for c in plan["sfx"])     # deadpan reaction gets the sting
    with pytest.raises(ValueError):
        director.parse_tags(["furious"])


def test_readable_names_on_dark():
    from pipeline.layouts.comedy import readable_on_dark
    assert readable_on_dark("#2EC4A6") == "#2EC4A6"       # already light
    assert readable_on_dark("#5B6B85") != "#5B6B85"       # grey gets lightened


ROOT = Path(__file__).resolve().parents[1]


def test_same_day_batch_slots():
    from datetime import datetime
    import yaml
    from pipeline import script, upload_pack
    ch = yaml.safe_load((ROOT / "channel.yaml").read_text())
    got = [upload_pack.publish_slot(script.load(ROOT / f"episodes/2027-01-03-month-end-close-{n}"), ch,
                                    now=datetime(2026, 12, 20, tzinfo=upload_pack.IST)).strftime("%a %H:%M")
           for n in (1, 2, 3)]
    assert got == ["Sun 12:00", "Sun 16:00", "Sun 20:00"]


def test_number_words_for_indian_tts():
    from pipeline.tts import number_words, speakable
    assert number_words(speakable("₹13.9 lakh")) == "thirteen point nine lakh rupees"
    assert number_words(speakable("76%")) == "seventy six percent"
    assert number_words(speakable("₹1,49,905")) == "one lakh forty nine thousand nine hundred five rupees"
    assert number_words("2,50,00,000") == "two crore fifty lakh"


def test_speech_bounds_drops_bleed_from_neighbouring_lines(tmp_path):
    """A cut that starts with the tail of the previous line, then silence, then the line."""
    import subprocess
    from pipeline.dialogue import speech_bounds
    wav = tmp_path / "t.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    "aevalsrc='if(lt(t,0.15)+between(t,1.15,1.75)+between(t,2.0,2.6),0.5*sin(2*PI*440*t),0)':d=3.4:s=48000",
                    str(wav)], check=True)
    s, e = speech_bounds(wav, 0.0, 3.4)
    assert 1.05 <= s <= 1.15 and 2.6 <= e <= 2.75, (s, e)     # tail dropped; inner pause kept


def test_delivery_moods_and_shaping(tmp_path):
    """Mood comes from the direction, else the character; shaping moves the pitch, not the length."""
    import subprocess
    from pipeline import delivery
    from pipeline.dialogue import gap_before
    bunty = {"mood": "happy", "voice": {"model": "in-male-2", "pitch": 2, "pace": 0.88, "formant": 1.06}}
    assert delivery.mood(["smug", "point", "react:deadpan"], bunty) == "smug"
    assert delivery.mood(["point"], bunty) == "happy"
    assert delivery.mood([], {}) == "neutral"
    d = delivery.settings(bunty["voice"], "shocked")
    assert d["pace"] == pytest.approx(0.88 / 1.08) and d["pitch"] == pytest.approx(3.8) and d["formant"] == 1.06
    assert delivery.settings({"pitch": -4, "range": 0.7}, "deadpan")["range"] == pytest.approx(0.95 * 0.7)
    assert delivery.settings({"pitch": -4}, "neutral")["formant"] == pytest.approx(2 ** (-1.6 / 12))
    # a gliding tone: range 0 flattens it, pitch +12 doubles its median, length unchanged
    src = tmp_path / "glide.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    "aevalsrc='0.4*sin(2*PI*(150*t+40*t*t))+0.2*sin(4*PI*(150*t+40*t*t))':d=1.5:s=24000",
                    str(src)], check=True)
    flat, up = tmp_path / "flat.wav", tmp_path / "up.wav"
    delivery.shape(src, flat, 0.0, 0.0, 1.0)
    delivery.shape(src, up, 12.0, 1.0, 1.0)
    import parselmouth
    from parselmouth.praat import call
    med = lambda f: call(parselmouth.Sound(str(f)).to_pitch(), "Get quantile", 0, 0, 0.5, "Hertz")  # noqa: E731
    assert delivery.f0_spread(flat) < 0.5 * delivery.f0_spread(src)
    assert med(up) == pytest.approx(2 * med(src), rel=0.08)
    assert parselmouth.Sound(str(up)).duration == pytest.approx(1.5, abs=0.02)
    a, b = {"speaker": "mehta", "text": "Kya?"}, {"speaker": "priya", "text": "Haan."}
    assert gap_before(None, a) == 0 and gap_before(a, b) == 0.3 and gap_before(b, a) == 0.4
    assert gap_before(b, {"speaker": "priya", "text": "Aur."}) == 0.25
