"""Hinglish dialogue: Roman-script Hindi mixed with English (series `language: hinglish`).

* Scripts and subtitles stay in Roman script, as Hinglish Shorts are usually captioned.
* For TTS, Hindi words are swapped for Devanagari from LEXICON (plus the series'
  `hinglish_words`), so Kokoro's Hindi G2P says them as Hindi; English words get
  an Indian-English Devanagari spelling from EN_IN ("cabin" -> केबिन). A word in
  neither is read with British English rules and sounds off, so QA lists them.
  Check new lines by ear with tools/listen_check.py.
* Matching speech to script uses fold(): Hinglish has no fixed spelling
  (woh/wo, theek/thik, nahi/nahin), so both sides are reduced to a rough
  consonant skeleton before comparing.

Left out of LEXICON on purpose, because they are also common English words:
the, to, do, me, is, us, use, log, bat, bus, door, so, no. Write the Hindi ones as
toh (to), mein (me), logon/log (add per series if you need it), and keep English
"the/to/do" for English.
"""
from __future__ import annotations

import re
import unicodedata

LEXICON = {
    # pronouns
    "main": "मैं", "mai": "मैं", "mujhe": "मुझे", "mujhse": "मुझसे", "mera": "मेरा", "meri": "मेरी", "mere": "मेरे",
    "maine": "मैंने", "hum": "हम", "humne": "हमने", "hamara": "हमारा", "hamari": "हमारी", "humein": "हमें",
    "tum": "तुम", "tumne": "तुमने", "tumhe": "तुम्हें", "tumhara": "तुम्हारा", "tumhari": "तुम्हारी",
    "aap": "आप", "aapne": "आपने", "aapko": "आपको", "aapka": "आपका", "aapki": "आपकी", "aapke": "आपके",
    "tu": "तू", "tujhe": "तुझे", "tera": "तेरा", "teri": "तेरी",
    "iss": "इस", "yeh": "ये", "ye": "ये", "woh": "वो", "wo": "वो", "isko": "इसको", "usko": "उसको", "iska": "इसका",
    "uska": "उसका", "iski": "इसकी", "uski": "उसकी", "inko": "इनको", "unko": "उनको", "unhe": "उन्हें",
    "khud": "ख़ुद", "sab": "सब", "sabko": "सबको", "koi": "कोई", "kuch": "कुछ", "kuchh": "कुछ",
    # question words
    "kya": "क्या", "kyun": "क्यों", "kyon": "क्यों", "kaise": "कैसे", "kaisa": "कैसा", "kaisi": "कैसी",
    "kab": "कब", "kahan": "कहाँ", "kaun": "कौन", "kaunsa": "कौनसा", "kaunsi": "कौनसी", "kitna": "कितना",
    "kitne": "कितने", "kitni": "कितनी", "kyunki": "क्योंकि",
    # postpositions and particles
    "ka": "का", "ki": "की", "ke": "के", "ko": "को", "se": "से", "mein": "में", "pe": "पे", "par": "पर",
    "ne": "ने", "tak": "तक", "liye": "लिए", "saath": "साथ", "baad": "बाद", "pehle": "पहले",
    "toh": "तो", "bhi": "भी", "hi": "ही", "na": "ना", "nahi": "नहीं", "nahin": "नहीं", "mat": "मत",
    "haan": "हाँ", "han": "हाँ", "ji": "जी", "aur": "और", "ya": "या", "lekin": "लेकिन", "magar": "मगर",
    "phir": "फिर", "fir": "फिर", "ab": "अब", "abhi": "अभी", "jab": "जब", "tab": "तब", "agar": "अगर",
    "bas": "बस", "sirf": "सिर्फ़", "bilkul": "बिल्कुल", "zaroor": "ज़रूर", "jaldi": "जल्दी", "sach": "सच",
    "sachchi": "सच्ची", "bahut": "बहुत", "zyada": "ज़्यादा", "kam": "कम", "thoda": "थोड़ा", "thodi": "थोड़ी",
    "ekdum": "एकदम", "pakka": "पक्का", "waise": "वैसे", "aise": "ऐसे", "jaise": "जैसे", "itna": "इतना",
    "utna": "उतना", "wala": "वाला", "wali": "वाली", "wale": "वाले", "jis": "जिस", "jo": "जो",
    "isiliye": "इसी लिए",   # two words: heard as "isiliye", not "isteelye"
    "isliye": "इसलिए", "yahan": "यहाँ", "wahan": "वहाँ", "andar": "अंदर", "bahar": "बाहर",
    # be / have
    "hai": "है", "hain": "हैं", "hoon": "हूँ", "hu": "हूँ", "ho": "हो", "tha": "था", "thi": "थी",
    "hoga": "होगा", "hogi": "होगी", "honge": "होंगे", "hona": "होना", "hone": "होने", "hota": "होता", "hoti": "होती",
    "hote": "होते", "hua": "हुआ", "hui": "हुई", "hue": "हुए",
    # verbs (common forms)
    "kar": "कर", "karo": "करो", "karna": "करना", "karne": "करने", "karte": "करते", "karta": "करता",
    "karti": "करती", "karke": "करके", "kiya": "किया", "ki_": "की", "kiye": "किए", "karunga": "करूँगा",
    "karungi": "करूँगी", "karenge": "करेंगे", "kijiye": "कीजिए",
    "raha": "रहा", "rahi": "रही", "rahe": "रहे", "gaya": "गया", "gayi": "गई", "gaye": "गए",
    "chuka": "चुका", "chuki": "चुकी", "chuke": "चुके", "diya": "दिया", "di": "दी", "de": "दे", "dena": "देना",
    "do_": "दो", "deta": "देता", "deti": "देती", "dekh": "देख", "dekha": "देखा", "dekho": "देखो",
    "dekhna": "देखना", "dikhao": "दिखाओ", "dikha": "दिखा", "le": "ले", "lo": "लो", "lena": "लेना", "liya": "लिया", "lete": "लेते",
    "bhej": "भेज", "bhejo": "भेजो", "bhejna": "भेजना", "bhejne": "भेजने", "bheja": "भेजा", "bol": "बोल", "bolo": "बोलो",
    "bola": "बोला", "bolun": "बोलूँ", "bolna": "बोलना", "sun": "सुन", "suno": "सुनो", "suna": "सुना",
    "poocha": "पूछा", "poocho": "पूछो", "puchho": "पूछो", "chal": "चल", "chalo": "चलो", "chala": "चला",
    "chalega": "चलेगा", "aa": "आ", "aao": "आओ", "lao": "लाओ", "laao": "लाओ", "aaya": "आया", "aayi": "आई", "aaye": "आए", "ja": "जा", "aana": "आना", "nikal": "निकल", "nikla": "निकला", "daba": "दबा", "zara": "ज़रा",
    "jao": "जाओ", "jaana": "जाना", "jayega": "जाएगा", "sakta": "सकता", "sakti": "सकती", "sakte": "सकते",
    "chahiye": "चाहिए", "chahenge": "चाहेंगे", "chahte": "चाहते", "pata": "पता", "samjha": "समझा",
    "samjho": "समझो", "khul": "खुल", "khula": "खुला", "khuli": "खुली", "band": "बंद", "rakh": "रख",
    "rakho": "रखो", "mila": "मिला", "mili": "मिली", "milega": "मिलेगा", "baith": "बैठ", "baitho": "बैठो",
    "ruko": "रुको", "dabata": "दबाता", "dabao": "दबाओ", "ruk": "रुक", "socho": "सोचो", "socha": "सोचा", "lagta": "लगता", "lagti": "लगती",
    "laga": "लगा", "lagega": "लगेगा", "lagegi": "लगेगी", "bana": "बना", "banna": "बनना", "banaya": "बनाया", "padh": "पढ़", "likha": "लिखा", "likho": "लिखो",
    # nouns and adjectives
    "din": "दिन", "raat": "रात", "aaj": "आज", "kal": "कल", "subah": "सुबह", "shaam": "शाम",
    "waqt": "वक़्त", "samay": "समय", "baar": "बार", "har": "हर", "ek": "एक", "pehla": "पहला",
    "pehli": "पहली", "doosra": "दूसरा", "doosri": "दूसरी", "teesra": "तीसरा", "teesri": "तीसरी",
    "teen": "तीन", "chaar": "चार", "chaaron": "चारों", "teeno": "तीनों", "poora": "पूरा", "poori": "पूरी", "kaam": "काम", "baat": "बात", "naukri": "नौकरी",
    "paisa": "पैसा", "paise": "पैसे", "ghar": "घर", "dost": "दोस्त", "galat": "ग़लत", "sahi": "सही",
    "theek": "ठीक", "thik": "ठीक", "accha": "अच्छा", "achha": "अच्छा", "acha": "अच्छा", "achhi": "अच्छी",
    "bura": "बुरा", "naya": "नया", "nayi": "नई", "purana": "पुराना", "bada": "बड़ा", "badi": "बड़ी",
    "chhota": "छोटा", "alag": "अलग", "apna": "अपना", "apni": "अपनी", "apne": "अपने", "gayab": "ग़ायब",
    "mann": "मन", "dimaag": "दिमाग़", "sawaal": "सवाल", "jawaab": "जवाब", "tension": "टेंशन",
    "mushkil": "मुश्किल", "hisaab": "हिसाब", "laal": "लाल", "matlab": "मतलब", "aaram": "आराम", "khushi": "ख़ुशी",
    # address, exclamations
    "didi": "दीदी", "bhaiya": "भैया", "bhai": "भाई", "yaar": "यार", "arre": "अरे", "arey": "अरे",
    "haye": "हाय", "uff": "उफ़", "wah": "वाह", "badhiya": "बढ़िया", "shabaash": "शाबाश", "chup": "चुप",
}
# keys with "_" are alternative spellings that clash with English; kept for reference only
LEXICON = {k: v for k, v in LEXICON.items() if not k.endswith("_")}
# Kokoro drops or garbles the Urdu sounds x (ख़) and ɣ (ग़): "ख़ुद" was heard as "ud"/"hood",
# "खुद" as "khud" (listen check, 21 Dec 2026). Most speakers merge them anyway.
LEXICON = {k: v.replace("ख़", "ख").replace("ख\u093c", "ख").replace("ग़", "ग").replace("ग\u093c", "ग")
           for k, v in LEXICON.items()}

# English words as Indians say them, in Devanagari. Left in Latin, Kokoro's Hindi
# pipeline reads English with British rules: "cabin" -> "ka-bin", "restart" -> "ristaat",
# "window" -> "vindu", no r in "centre" (listen check, 21 Dec 2026). The Devanagari
# spellings were heard as intended.
EN_IN = {
    # office and work
    "office": "ऑफ़िस", "cabin": "केबिन", "meeting": "मीटिंग", "meetings": "मीटिंग्स", "call": "कॉल",
    "boss": "बॉस", "manager": "मैनेजर", "team": "टीम", "sir": "सर", "madam": "मैडम", "client": "क्लाइंट",
    "project": "प्रोजेक्ट", "report": "रिपोर्ट", "deadline": "डेडलाइन", "ticket": "टिकट",
    "file": "फ़ाइल", "files": "फ़ाइल्स", "folder": "फ़ोल्डर", "backup": "बैकअप", "laptop": "लैपटॉप",
    "system": "सिस्टम", "email": "ईमेल", "excel": "एक्सेल", "sheet": "शीट", "data": "डेटा",
    "button": "बटन", "window": "विंडो", "cross": "क्रॉस", "click": "क्लिक", "print": "प्रिंट",
    "save": "सेव", "restart": "रीस्टार्ट", "automate": "ऑटोमेट", "automation": "ऑटोमेशन",
    "check": "चेक", "share": "शेयर", "send": "सेंड", "feedback": "फ़ीडबैक", "update": "अपडेट",
    "numbers": "नंबर्स", "number": "नंबर", "books": "बुक्स", "close": "क्लोज़", "closing": "क्लोज़िंग",
    "month": "मंथ", "end": "एंड", "plan": "प्लान", "cost": "कॉस्ट", "centre": "सेंटर", "center": "सेंटर",
    "salary": "सैलरी", "bonus": "बोनस", "leave": "लीव", "appraisal": "अप्रेज़ल", "intern": "इंटर्न",
    "coffee": "कॉफ़ी", "machine": "मशीन", "lunch": "लंच", "breakfast": "ब्रेकफ़ास्ट", "time": "टाइम",
    "attendance": "अटेंडेंस", "reminder": "रिमाइंडर", "ceremony": "सेरेमनी", "friday": "फ़्राइडे",
    "fun": "फ़न", "mandatory": "मैन्डेट्री", "compulsory": "कम्पल्सरी", "optional": "ऑप्शनल", "track": "ट्रैक", "raise": "रेज़",
    "folder_": "", "ai": "एआई", "genius": "जीनियस", "celebrate": "सेलिब्रेट", "party": "पार्टी",
    # talk
    "okay": "ओके", "ok": "ओके", "please": "प्लीज़", "sorry": "सॉरी", "thank": "थैंक", "thanks": "थैंक्स",
    "yes": "यस", "hello": "हेलो", "chill": "चिल", "quick": "क्विक", "promise": "प्रॉमिस",
    "perfect": "परफ़ेक्ट", "excellent": "एक्सीलेंट", "urgent": "अर्जेंट", "almost": "ऑलमोस्ट",
    "real": "रियल", "final": "फ़ाइनल", "directionally": "डायरेक्शनली", "respond": "रिस्पॉन्ड",
    "responding": "रिस्पॉन्डिंग", "use": "यूज़", "this": "दिस", "minute": "मिनट", "minutes": "मिनट्स",
    "five": "फ़ाइव", "ten": "टेन", "twenty": "ट्वेंटी", "fifty": "फ़िफ़्टी", "x": "एक्स",
    # the spreadsheet's software English
    "not": "नॉट", "i": "आई", "heard": "हर्ड", "you": "यू", "am": "ऐम", "choosing": "चूज़िंग",
    "to": "टू", "would": "वुड", "like": "लाइक",
}
EN_IN = {k: v for k, v in EN_IN.items() if v}

WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def is_hinglish(series: dict | None) -> bool:
    return (series or {}).get("language") == "hinglish"


def lexicon(series: dict | None) -> dict:
    extra = {k.lower(): v for k, v in ((series or {}).get("hinglish_words") or {}).items()}
    return LEXICON | extra


def to_tts(text: str, lex: dict) -> str:
    """Hindi words to Devanagari; English words to their Indian-English Devanagari spelling
    (EN_IN); anything else is left as written (read with British English rules)."""
    def sub(m):
        w = m.group(0).lower()
        return lex.get(w) or EN_IN.get(w) or m.group(0)
    return WORD_RE.sub(sub, text)


def english_words(text: str, lex: dict) -> list[str]:
    """Words with no pronunciation entry: the TTS reads them with British English rules
    (for the QA check list; add an Indian spelling to the series' hinglish_words)."""
    return [w for w in WORD_RE.findall(text) if w.lower() not in lex and w.lower() not in EN_IN]


def hindi_words(text: str, lex: dict) -> list[str]:
    return [w for w in WORD_RE.findall(text) if w.lower() in lex]


# Devanagari consonants and independent vowels to Latin, for fold() only.
_DEVA = {
    "क": "k", "ख": "k", "ग": "g", "घ": "g", "ङ": "n", "च": "ch", "छ": "ch", "ज": "j", "झ": "j", "ञ": "n",
    "ट": "t", "ठ": "t", "ड": "d", "ढ": "d", "ण": "n", "त": "t", "थ": "t", "द": "d", "ध": "d", "न": "n",
    "प": "p", "फ": "p", "ब": "b", "भ": "b", "म": "m", "य": "y", "र": "r", "ल": "l", "व": "w", "श": "s",
    "ष": "s", "स": "s", "ह": "h", "ं": "n", "ँ": "n",
    "अ": "a", "आ": "a", "इ": "i", "ई": "i", "उ": "u", "ऊ": "u", "ए": "e", "ऐ": "e", "ओ": "o", "औ": "o",
    "ऑ": "o", "ऋ": "r",
    "ा": "a", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "े": "e", "ै": "e", "ो": "o", "ौ": "o", "ॉ": "o",
    "ृ": "r",
}
_CONS = set("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह")
_MATRA = set("ािीुूेैोौॉृंँ")
_DEVA_RE = re.compile(r"[\u0900-\u097F]")


def _deva_latin(w: str) -> str:
    """Rough romanisation: inherent 'a' after a bare consonant, except at the word end."""
    w = unicodedata.normalize("NFD", w).replace("\u093c", "")   # क़ -> क (nukta dropped)
    w = re.sub(r"[\u0901\u0902]$", "", w)   # final nasal (में, हैं) is dropped, as for Latin "mein"
    out = []
    for i, ch in enumerate(w):
        out.append(_DEVA.get(ch, ""))
        nxt = w[i + 1] if i + 1 < len(w) else ""
        if ch in _CONS and nxt and nxt not in _MATRA and nxt != "\u094d":
            out.append("a")
    return "".join(out)


def fold(w: str) -> str:
    """Rough spelling-independent key: lower case, Latin, no vowels after the first
    letter, no aspiration h, doubled letters collapsed. Digits are kept as they are."""
    if not w:
        return w
    deva = bool(_DEVA_RE.search(w))
    if deva:
        w = _deva_latin(w)
    if any(c.isdigit() for c in w):
        return w
    w = w.lower()
    w = w.replace("au", "o").replace("rh", "dh")             # aur/और; barhiya/badhiya (ढ़)
    w = re.sub(r"c(?=[eiy])", "s", w)                        # centre: soft c
    w = w.replace("ch", "C").replace("sh", "s").replace("ph", "p").replace("f", "p").replace("x", "ks")
    w = re.sub(r"(?<=[bcdgjklmnpqrstvwxyzC])h", "", w)      # kh, gh, th, dh, bh
    w = w.replace("c", "k").replace("q", "k").replace("C", "c").replace("v", "w").replace("z", "j")
    w = re.sub(r"(.)\1+", r"\1", w)                         # mann/man, pakka/paka
    w = re.sub(r"(?<=[aeiou])n$", "", w)                   # nahin/nahi, hain/hai
    w = re.sub(r"h$", "", w) if len(w) > 1 else w           # woh/wo, yeh/ye
    head, rest = w[:1], re.sub(r"[aeiouy]", "", w[1:])
    w = head + rest
    return re.sub(r"(.)\1+", r"\1", w)
