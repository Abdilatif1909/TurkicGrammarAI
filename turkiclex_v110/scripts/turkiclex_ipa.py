"""Rule-based broad phonemic transcription (IPA) for TurkicLex-7 v1.1.0.

Orthography -> broad IPA by explicit per-language grapheme tables plus a few
context rules. This is a *broad phonemic* transcription derived from spelling:
no stress, no allophony (vowel reduction, palatalisation, final devoicing) is
modelled. Old Turkic IPA is a conventional rendering of the scholarly
transliteration, not a phonetic claim. Standard library only.

API: ipa(lang, form, segmentation=None) -> str
For Uzbek the segmentation is used so that n+g across a morpheme boundary
(o‘rgan-gan) is not read as the digraph ng = /ŋ/.
"""

TR = {"a": "a", "b": "b", "c": "dʒ", "ç": "tʃ", "d": "d", "e": "e", "f": "f", "g": "ɡ", "ğ": "ː",
      "h": "h", "ı": "ɯ", "i": "i", "j": "ʒ", "k": "k", "l": "l", "m": "m", "n": "n", "o": "o",
      "ö": "ø", "p": "p", "r": "ɾ", "s": "s", "ş": "ʃ", "t": "t", "u": "u", "ü": "y", "v": "v",
      "y": "j", "z": "z", "â": "aː", "î": "iː", "û": "uː"}
AZ = {"a": "ɑ", "b": "b", "c": "dʒ", "ç": "tʃ", "d": "d", "e": "e", "ə": "æ", "f": "f", "g": "ɟ",
      "ğ": "ɣ", "h": "h", "x": "x", "ı": "ɯ", "i": "i", "j": "ʒ", "k": "k", "q": "ɡ", "l": "l",
      "m": "m", "n": "n", "o": "o", "ö": "œ", "p": "p", "r": "ɾ", "s": "s", "ş": "ʃ", "t": "t",
      "u": "u", "ü": "y", "v": "v", "y": "j", "z": "z"}
UZ_DI = {"o‘": "o", "g‘": "ʁ", "sh": "ʃ", "ch": "tʃ", "ng": "ŋ"}
UZ = {"a": "ɑ", "b": "b", "d": "d", "e": "e", "f": "f", "g": "ɡ", "h": "h", "i": "i", "j": "dʒ",
      "k": "k", "l": "l", "m": "m", "n": "n", "o": "ɔ", "p": "p", "q": "q", "r": "r", "s": "s",
      "t": "t", "u": "u", "v": "v", "x": "χ", "y": "j", "z": "z", "’": "ʔ"}
KK = {"а": "ɑ", "ә": "æ", "б": "b", "в": "v", "г": "ɡ", "ғ": "ʁ", "д": "d", "е": "e", "ё": "jo",
      "ж": "ʒ", "з": "z", "и": "ij", "й": "j", "к": "k", "қ": "q", "л": "l", "м": "m", "н": "n",
      "ң": "ŋ", "о": "o", "ө": "ø", "п": "p", "р": "r", "с": "s", "т": "t", "ұ": "ʊ", "ү": "ʏ",
      "ф": "f", "х": "χ", "һ": "h", "ц": "ts", "ч": "tʃ", "ш": "ʃ", "щ": "ʃː", "ъ": "", "ы": "ə",
      "і": "ɪ", "ь": "", "э": "e", "ю": "ju", "я": "jɑ"}
KY = {"а": "ɑ", "б": "b", "в": "v", "г": "ɡ", "д": "d", "е": "e", "ё": "jo", "ж": "dʒ", "з": "z",
      "и": "i", "й": "j", "к": "k", "л": "l", "м": "m", "н": "n", "ң": "ŋ", "о": "o", "ө": "ø",
      "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ү": "y", "ф": "f", "х": "χ", "ц": "ts",
      "ч": "tʃ", "ш": "ʃ", "щ": "ʃtʃ", "ъ": "", "ы": "ɯ", "ь": "", "э": "e", "ю": "ju", "я": "jɑ"}
TK = {"a": "ɑ", "b": "b", "ç": "tʃ", "d": "d", "e": "e", "ä": "æ", "f": "f", "g": "ɡ", "h": "h",
      "i": "i", "j": "dʒ", "ž": "ʒ", "k": "k", "l": "l", "m": "m", "n": "n", "ň": "ŋ", "o": "o",
      "ö": "ø", "p": "p", "r": "r", "s": "θ", "ş": "ʃ", "t": "t", "u": "u", "ü": "y", "w": "w", "y": "ɯ",
      "ý": "j", "z": "ð"}
OTK = {"a": "ɑ", "b": "b", "č": "tʃ", "d": "d", "e": "e", "g": "ɡ", "ğ": "ɣ", "ı": "ɯ", "i": "i",
       "k": "k", "l": "l", "m": "m", "n": "n", "ŋ": "ŋ", "o": "o", "ö": "ø", "p": "p", "q": "q",
       "r": "r", "s": "s", "š": "ʃ", "t": "t", "u": "u", "ü": "y", "y": "j", "z": "z"}

TABLES = {"tr": TR, "az": AZ, "uz": UZ, "kk": KK, "ky": KY, "tk": TK, "otk": OTK}
CYR_VOWELS = set("аәеёиоөұүуыіэюя")


def _cyr(form, table, lang):
    out = []
    for i, ch in enumerate(form):
        prev = form[i - 1] if i else ""
        if ch == "е" and (i == 0 or prev in CYR_VOWELS):
            out.append("je")                      # word-initial / post-vocalic е
        elif lang == "kk" and ch == "у":
            out.append("w" if (prev in CYR_VOWELS) else "uw")
        elif lang == "ky" and ch in "аоуөүыиэ" and prev == ch:
            out.append("ː")                       # Kyrgyz long vowels written double
        else:
            out.append(table[ch])
    return "".join(out)


def ipa(lang, form, segmentation=None):
    if lang == "uz" and segmentation and "-" in segmentation:
        return "".join(ipa("uz", part) for part in segmentation.split("-"))
    form = form.lower()
    table = TABLES[lang]
    if lang in ("kk", "ky"):
        return _cyr(form, table, lang)
    if lang == "uz":
        out, i = [], 0
        while i < len(form):
            two = form[i:i + 2]
            if two in UZ_DI:
                out.append(UZ_DI[two]); i += 2
            else:
                out.append(table[form[i]]); i += 1
        return "".join(out)
    if lang == "tr":
        # ğ: glide j between front vowels; lengthens the preceding vowel before a
        # consonant, word-finally, or before the same vowel (ağaç /aːtʃ/); silent
        # in hiatus before a different vowel.
        out, i = [], 0
        while i < len(form):
            ch = form[i]
            if ch == "ğ":
                prv = form[i - 1] if i else ""
                nxt = form[i + 1] if i + 1 < len(form) else ""
                if prv in "eiöü" and nxt in "eiöü" and nxt:
                    out.append("j")
                elif nxt and nxt in "aıoueiöü":
                    if nxt == prv:
                        out.append("ː"); i += 1   # swallow the identical vowel
                    # different vowel: hiatus, nothing written
                else:
                    out.append("ː")
            else:
                out.append(table[ch])
            i += 1
        return "".join(out)
    return "".join(table[ch] for ch in form)
