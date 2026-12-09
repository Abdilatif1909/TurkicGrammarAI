"""TurkicLex-7 v1.1.0 rule-based morphological generator.

Generates inflected / derived forms for base lexemes of seven Turkic languages
(uz, tr, az, kk, ky, tk, otk) from explicit phonological and suffixation rules.
Standard library only. No lexicon lookup of target forms is used: every form is
derived from (lemma, part of speech, slot) by the rules below, plus small,
documented lists of lexical exceptions (vowel loss, voicing exceptions).

API:  generate(lang, lemma, pos, slot) -> (form, segmentation, flags) | None
      INVENTORY[lang][pos] -> list of slots
"""

# ---------------------------------------------------------------- inventory
N13 = ["N.PL", "N.ACC", "N.GEN", "N.DAT", "N.LOC", "N.ABL",
       "N.POSS.1SG", "N.POSS.2SG", "N.POSS.3SG", "N.POSS.1PL", "N.POSS.2PL",
       "N.PRIV", "N.PROPR"]
N12 = [s for s in N13 if s != "N.POSS.2PL"]   # kk/ky/tk: 2PL poss. form is polite/plural-ambiguous
INVENTORY = {
    "uz": {"noun": N13, "adjective": ["A.COMP", "A.ABSTR"],
           "verb": ["V.INF", "V.VN", "V.PST.1SG", "V.PST.3SG", "V.PST.1PL", "V.PRS.3SG",
                    "V.PTCP.PST", "V.CVB", "V.EVID", "V.NEG.IMP.2SG"]},
    "tr": {"noun": N13, "adjective": ["A.ABSTR"],
           "verb": ["V.INF", "V.PST.1SG", "V.PST.3SG", "V.PST.1PL", "V.PRS.3SG", "V.CVB",
                    "V.EVID", "V.FUT", "V.NEG.IMP.2SG", "V.AOR.NEG"]},
    "az": {"noun": N13, "adjective": ["A.COMP", "A.ABSTR"],
           "verb": ["V.INF", "V.PST.1SG", "V.PST.3SG", "V.PST.1PL", "V.PRS.3SG", "V.CVB",
                    "V.EVID", "V.FUT", "V.NEG.IMP.2SG", "V.AOR.NEG"]},
    "kk": {"noun": N12, "adjective": ["A.COMP", "A.ABSTR"],
           "verb": ["V.INF", "V.PST.1SG", "V.PST.3SG", "V.PST.1PL", "V.PRS.3SG",
                    "V.PTCP.PST", "V.CVB", "V.NEG.IMP.2SG"]},
    "ky": {"noun": N12, "adjective": ["A.COMP", "A.ABSTR"],
           "verb": ["V.INF", "V.PST.1SG", "V.PST.3SG", "V.PST.1PL", "V.PRS.3SG",
                    "V.PTCP.PST", "V.CVB", "V.NEG.IMP.2SG"]},
    "tk": {"noun": N12, "adjective": ["A.COMP", "A.ABSTR"],
           "verb": ["V.INF", "V.PST.1SG", "V.PST.3SG", "V.PST.1PL", "V.NEG.IMP.2SG"]},
    "otk": {"noun": ["N.PL", "N.GEN", "N.DAT", "N.LOC", "N.POSS.1SG", "N.POSS.3SG",
                     "N.PRIV", "N.PROPR"],
            "adjective": [],
            "verb": ["V.EVID", "V.CVB", "V.AOR.NEG"]},
}

SLOT_GLOSS = {
    "N.PL": "plural", "N.ACC": "accusative", "N.GEN": "genitive", "N.DAT": "dative",
    "N.LOC": "locative", "N.ABL": "ablative",
    "N.POSS.1SG": "possessive 1sg, 'my'", "N.POSS.2SG": "possessive 2sg, 'your'",
    "N.POSS.3SG": "possessive 3sg, 'his/her/its'", "N.POSS.1PL": "possessive 1pl, 'our'",
    "N.POSS.2PL": "possessive 2pl, 'your'", "N.PRIV": "privative, 'without'",
    "N.PROPR": "proprietive, 'having'", "A.COMP": "comparative", "A.ABSTR": "abstract noun",
    "V.INF": "infinitive", "V.VN": "verbal noun", "V.PST.1SG": "past tense 1sg",
    "V.PST.3SG": "past tense 3sg", "V.PST.1PL": "past tense 1pl",
    "V.PRS.3SG": "present/future 3sg", "V.PTCP.PST": "past participle", "V.CVB": "converb",
    "V.EVID": "evidential/perfect participle", "V.FUT": "future", "V.AOR.NEG": "negative aorist",
    "V.NEG.IMP.2SG": "negative imperative 2sg",
}


def _vowels(s, V):
    return [c for c in s if c in V]


def _syll(s, V):
    return len(_vowels(s, V))


# ================================================================ Oghuz: tr / az
class _Oghuz:
    BACK = set("aıou")
    FRONT = set("eiöü")
    ROUND = set("oöuü")
    VOICELESS = set("çfhkpsşt")
    VOWEL_LOSS = {}
    NO_VOICING = set()
    VOICING_MONO = {}
    T_TO_D_VERBS = set()

    @property
    def V(self):
        return self.BACK | self.FRONT

    def last_v(self, s):
        v = _vowels(s, self.V)
        return v[-1] if v else "e"

    def A(self, s, back="a", front="e"):
        return back if self.last_v(s) in self.BACK else front

    def I(self, s):
        v = self.last_v(s)
        if v in self.BACK:
            return "u" if v in self.ROUND else "ı"
        return "ü" if v in self.ROUND else "i"

    def vfinal(self, s):
        return s[-1] in self.V

    def stem_before_vowel(self, s):
        """Stem alternants before a vowel-initial suffix (vowel loss, final voicing)."""
        if s in self.VOWEL_LOSS:
            return self.VOWEL_LOSS[s]
        if s in self.VOICING_MONO:
            return self.VOICING_MONO[s]
        if s in self.NO_VOICING or _syll(s, self.V) < 2:
            return s
        return self.voice(s)

    def voice(self, s):
        return s

    def dt(self, s):
        return "t" if s[-1] in self.VOICELESS else "d"

    # nominal
    def noun(self, s, slot):
        A, I = self.A, self.I
        vf = self.vfinal(s)
        sv = self.stem_before_vowel(s)
        if s == "su" and slot in ("N.ACC", "N.GEN", "N.DAT") + tuple(
                x for x in ("N.POSS.1SG", "N.POSS.2SG", "N.POSS.3SG", "N.POSS.1PL", "N.POSS.2PL")):
            # su 'water' takes a y-stem before vowel-initial and buffer suffixes: suyu, suyun, suyum
            stem, suf = self.noun("suy", slot)
            return stem, suf
        if slot == "N.PL":
            return s, "l" + A(s) + "r"
        if slot == "N.LOC":
            return s, self.loc_d(s) + A(s)
        if slot == "N.ABL":
            return s, self.loc_d(s) + A(s) + "n"
        if slot == "N.PRIV":
            return s, "s" + I(s) + "z"
        if slot == "N.PROPR":
            return s, "l" + I(s)
        if slot == "N.ACC":
            return (s, self.acc_buffer + I(s)) if vf else (sv, I(sv))
        if slot == "N.GEN":
            return (s, self.gen_buffer(s) + I(s) + "n") if vf else (sv, I(sv) + "n")
        if slot == "N.DAT":
            return (s, "y" + A(s)) if vf else (sv, A(sv))
        poss = {"N.POSS.1SG": ("m", ""), "N.POSS.2SG": ("n", ""), "N.POSS.3SG": ("", "s"),
                "N.POSS.1PL": ("m{I}z", ""), "N.POSS.2PL": ("n{I}z", "")}
        if slot in poss:
            tail, buf = poss[slot]
            if vf:
                if slot == "N.POSS.3SG":
                    return s, self.poss3_buffer(s) + I(s)
                return s, tail.replace("{I}", I(s))
            return sv, I(sv) + tail.replace("{I}", I(sv))
        return None

    acc_buffer = "y"

    def gen_buffer(self, s):
        return "n"

    def poss3_buffer(self, s):
        return "s"

    def loc_d(self, s):
        return self.dt(s)


class Turkish(_Oghuz):
    VOWEL_LOSS = {"akıl": "akl", "fikir": "fikr", "şehir": "şehr", "oğul": "oğl", "ağız": "ağz"}
    NO_VOICING = {"internet"}
    VOICING_MONO = {"gök": "göğ"}
    T_TO_D_VERBS = {"git", "et", "tat", "güt"}

    def voice(self, s):
        last = s[-1]
        if last == "k":
            return s[:-1] + ("g" if s[-2:-1] == "n" else "ğ")
        return s[:-1] + {"p": "b", "ç": "c", "t": "d"}.get(last, last)

    def gen_buffer(self, s):
        return "y" if s == "su" else "n"

    def poss3_buffer(self, s):
        return "y" if s == "su" else "s"

    def adj(self, s, slot):
        if slot == "A.ABSTR":
            return s, "l" + self.I(s) + "k"
        return None

    def verb(self, s, slot):
        A, I = self.A, self.I
        vf = self.vfinal(s)
        sv = s[:-1] + "d" if (s in self.T_TO_D_VERBS) else s
        d = self.dt(s)
        if slot == "V.INF":
            return s, "m" + A(s) + "k"
        if slot == "V.NEG.IMP.2SG":
            return s, "m" + A(s)
        if slot == "V.AOR.NEG":
            return s, "m" + A(s) + "z"
        if slot == "V.EVID":
            return s, "m" + I(s) + "ş"
        if slot == "V.PST.3SG":
            return s, d + I(s)
        if slot == "V.PST.1SG":
            return s, d + I(s) + "m"
        if slot == "V.PST.1PL":
            return s, d + I(s) + "k"
        if slot == "V.FUT":
            return (s, "y" + A(s) + "c" + A(s) + "k") if vf else (sv, A(sv) + "c" + A(sv) + "k")
        if slot == "V.CVB":
            return (s, "y" + I(s) + "p") if vf else (sv, I(sv) + "p")
        if slot == "V.PRS.3SG":
            if vf:                      # final low vowel is raised: anla -> anlıyor
                base = s[:-1]
                return base, I(base) + "yor"
            return sv, I(sv) + "yor"
        return None


class Azerbaijani(_Oghuz):
    BACK = set("aıou")
    FRONT = set("eəiöü")
    VOICELESS = set("çfhkpsştqx")
    VOWEL_LOSS = {"ağıl": "ağl", "oğul": "oğl", "fikir": "fikr", "ağız": "ağz"}
    T_TO_D_VERBS = {"get", "et"}
    acc_buffer = "n"

    def A(self, s, back="a", front="ə"):
        return back if self.last_v(s) in self.BACK else front

    def voice(self, s):
        if s[-1] == "k":
            return s[:-1] + "y"
        if s[-1] == "q":
            return s[:-1] + "ğ"
        return s

    def loc_d(self, s):
        return "d"                      # az locative/ablative do not devoice

    def gen_buffer(self, s):
        return "y" if s == "su" else "n"

    def poss3_buffer(self, s):
        return "y" if s == "su" else "s"

    def adj(self, s, slot):
        I = self.I(s)
        if slot == "A.ABSTR":
            return s, "l" + I + ("q" if self.last_v(s) in self.BACK else "k")
        if slot == "A.COMP":
            return s, "r" + self.A(s) + ("q" if self.last_v(s) in self.BACK else "k")
        return None

    def verb(self, s, slot):
        A, I = self.A, self.I
        vf = self.vfinal(s)
        sv = s[:-1] + "d" if s in self.T_TO_D_VERBS else s
        back = self.last_v(s) in self.BACK
        if slot == "V.INF":
            return s, "m" + A(s) + ("q" if back else "k")
        if slot == "V.NEG.IMP.2SG":
            return s, "m" + A(s)
        if slot == "V.AOR.NEG":
            return s, "m" + A(s) + "z"
        if slot == "V.EVID":
            return s, "m" + I(s) + "ş"
        if slot == "V.PST.3SG":
            return s, "d" + I(s)
        if slot == "V.PST.1SG":
            return s, "d" + I(s) + "m"
        if slot == "V.PST.1PL":
            return s, "d" + I(s) + ("q" if back else "k")
        if slot == "V.FUT":
            tail = ("acaq" if back else "əcək")
            return (s, "y" + tail) if vf else (sv, tail)
        if slot == "V.CVB":
            return (s, "y" + I(s) + "b") if vf else (sv, I(sv) + "b")
        if slot == "V.PRS.3SG":
            return (s, "y" + I(s) + "r") if vf else (sv, I(sv) + "r")
        return None


# ================================================================ Uzbek
class Uzbek:
    V = set("aeiouo‘")          # o‘ handled via 'o'
    VOWELS = set("aeiou")
    VOWEL_LOSS = {"o‘g‘il": "o‘g‘l", "shahar": "shahr", "singil": "singl", "og‘iz": "og‘z"}

    def vfinal(self, s):
        return s[-1] in self.VOWELS

    def syll(self, s):
        return sum(c in self.VOWELS for c in s)

    def stem_before_vowel(self, s):
        if s in self.VOWEL_LOSS:
            return self.VOWEL_LOSS[s]
        if self.syll(s) >= 2:
            if s.endswith("k"):
                return s[:-1] + "g"
            if s.endswith("q"):
                return s[:-1] + "g‘"
        return s

    def noun(self, s, slot):
        vf = self.vfinal(s)
        sv = self.stem_before_vowel(s)
        simple = {"N.PL": "lar", "N.ACC": "ni", "N.GEN": "ning", "N.LOC": "da", "N.ABL": "dan",
                  "N.PRIV": "siz", "N.PROPR": "li"}
        if slot in simple:
            return s, simple[slot]
        if slot == "N.DAT":
            if s.endswith("k"):
                return s, "ka"
            if s.endswith("q"):
                return s, "qa"
            return s, "ga"
        poss_v = {"N.POSS.1SG": "m", "N.POSS.2SG": "ng", "N.POSS.3SG": "si",
                  "N.POSS.1PL": "miz", "N.POSS.2PL": "ngiz"}
        poss_c = {"N.POSS.1SG": "im", "N.POSS.2SG": "ing", "N.POSS.3SG": "i",
                  "N.POSS.1PL": "imiz", "N.POSS.2PL": "ingiz"}
        if slot in poss_v:
            return (s, poss_v[slot]) if vf else (sv, poss_c[slot])
        return None

    def adj(self, s, slot):
        if slot == "A.COMP":
            return s, "roq"
        if slot == "A.ABSTR":
            return s, "lik"
        return None

    def verb(self, s, slot):
        vf = self.vfinal(s)
        table = {
            "V.INF": "moq", "V.PST.3SG": "di", "V.PST.1SG": "dim", "V.PST.1PL": "dik",
            "V.PTCP.PST": "gan", "V.NEG.IMP.2SG": "ma",
        }
        if slot in table:
            return s, table[slot]
        if slot == "V.VN":
            return s, "sh" if vf else "ish"
        if slot == "V.PRS.3SG":
            return s, "ydi" if vf else "adi"
        if slot == "V.CVB":
            return s, "b" if vf else "ib"
        if slot == "V.EVID":
            return s, "bdi" if vf else "ibdi"
        return None


# ================================================================ Kazakh
class Kazakh:
    BACK = set("аоұыяу")
    FRONT = set("әеөүіэюи")
    VOWEL_LETTERS = set("аәеоөұүыіиэюя")       # у, й treated as consonantal glides word-finally
    VOICELESS = set("кқптсшщфхцчбвгд")         # suffix-onset class incl. б в г д
    NASAL = set("мнң")
    ZJ = set("зж")
    LIQ = set("лрйу")

    def last_v(self, s):
        v = [c for c in s if c in self.BACK | self.FRONT]
        return v[-1] if v else "е"

    def back(self, s):
        return self.last_v(s) in self.BACK

    def a(self, s):
        return "а" if self.back(s) else "е"

    def y(self, s):
        return "ы" if self.back(s) else "і"

    def q(self, s):
        return "қ" if self.back(s) else "к"

    def g(self, s):
        return "ғ" if self.back(s) else "г"

    def vfinal(self, s):
        return s[-1] in self.VOWEL_LETTERS

    def klass(self, s):
        c = s[-1]
        if c in self.VOWEL_LETTERS:
            return "V"
        if c in self.VOICELESS:
            return "T"
        if c in self.NASAL:
            return "N"
        if c in self.ZJ:
            return "Z"
        if c == "л":
            return "L"
        return "R"          # р й у

    def voice(self, s):
        return s[:-1] + {"к": "г", "қ": "ғ", "п": "б"}.get(s[-1], s[-1])

    def noun(self, s, slot):
        k = self.klass(s)
        a, y = self.a(s), self.y(s)
        sv = self.voice(s)
        if slot == "N.PL":
            on = {"V": "л", "R": "л", "L": "д", "N": "д", "Z": "д", "T": "т"}[k]
            return s, on + a + "р"
        if slot == "N.ACC":
            on = {"V": "н", "T": "т"}.get(k, "д")
            return s, on + y
        if slot == "N.GEN":
            on = {"V": "н", "N": "н", "T": "т"}.get(k, "д")
            return s, on + y + "ң"
        if slot == "N.DAT":
            return s, (self.q(s) if k == "T" else self.g(s)) + a
        if slot == "N.LOC":
            return s, ("т" if k == "T" else "д") + a
        if slot == "N.ABL":
            on = {"N": "н", "T": "т"}.get(k, "д")
            return s, on + a + "н"
        if slot == "N.PRIV":
            return s, "с" + y + "з"
        if slot == "N.PROPR":
            on = {"V": "л", "R": "л", "L": "д", "N": "д", "Z": "д", "T": "т"}[k]
            return s, on + y
        if slot.startswith("N.POSS"):
            v = k == "V"
            if slot == "N.POSS.1SG":
                return (s, "м") if v else (sv, y + "м")
            if slot == "N.POSS.2SG":
                return (s, "ң") if v else (sv, y + "ң")
            if slot == "N.POSS.3SG":
                return (s, "с" + y) if v else (sv, y)
            if slot == "N.POSS.1PL":
                return (s, "м" + y + "з") if v else (sv, y + "м" + y + "з")
        return None

    def adj(self, s, slot):
        k = self.klass(s)
        a, y = self.a(s), self.y(s)
        if slot == "A.COMP":
            if k == "V":
                return s, "р" + a + self.q(s)
            return self.voice(s), y + "р" + a + self.q(s)
        if slot == "A.ABSTR":
            on = {"V": "л", "R": "л", "L": "д", "N": "д", "Z": "д", "T": "т"}[k]
            return s, on + y + self.q(s)
        return None

    def verb(self, s, slot):
        k = self.klass(s)
        a, y = self.a(s), self.y(s)
        d = "т" if k == "T" else "д"
        if slot == "V.PST.3SG":
            return s, d + y
        if slot == "V.PST.1SG":
            return s, d + y + "м"
        if slot == "V.PST.1PL":
            return s, d + y + self.q(s)
        if slot == "V.PTCP.PST":
            return s, (self.q(s) if k == "T" else self.g(s)) + a + "н"
        if slot == "V.NEG.IMP.2SG":
            on = {"V": "м", "R": "м", "L": "м", "N": "б", "Z": "б", "T": "п"}[k]
            return s, on + a
        if slot == "V.INF":
            if k == "V":
                if s[-1] in "ыі":
                    return s[:-1], "у"
                return s, "у"
            return self.voice(s), "у"
        if slot == "V.CVB":
            if k == "V":
                return s, "п"
            if s[-1] == "п":
                return s[:-1] + "у", y + "п"     # тап -> тауып
            return s, y + "п"
        if slot == "V.PRS.3SG":
            if k == "V":
                if s[-1] in "ыі":
                    return s[:-1], "и" + "д" + y
                return s, "й" + "д" + y
            return self.voice(s), a + "-д" + y
        return None


# ================================================================ Kyrgyz
class Kyrgyz:
    VOWELS = set("аеёиоөуүыэюя")
    VOICELESS = set("кпстфхцчшщ")

    def last_v(self, s):
        v = [c for c in s if c in self.VOWELS]
        return v[-1] if v else "е"

    def hi(self, s):
        v = self.last_v(s)
        if v in "аыя":
            return "ы"
        if v in "оуёю":
            return "у"
        if v in "еиэ":
            return "и"
        return "ү"

    def lo(self, s):
        v = self.last_v(s)
        if v in "аыяую":
            return "а"
        if v in "оё":
            return "о"
        if v in "еиэ":
            return "е"
        return "ө"

    def back(self, s):
        return self.last_v(s) in "аыяоуёю"

    def vfinal(self, s):
        return s[-1] in self.VOWELS

    def klass(self, s):
        c = s[-1]
        if c in self.VOWELS:
            return "V"
        if c in self.VOICELESS:
            return "T"
        if c in "рй":
            return "R"
        return "D"          # л м н ң з ж б в г д

    def voice(self, s):
        return s[:-1] + {"к": "г", "п": "б"}.get(s[-1], s[-1])

    def noun(self, s, slot):
        k = self.klass(s)
        I, A = self.hi(s), self.lo(s)
        sv = self.voice(s)
        if slot == "N.PL":
            return s, {"V": "л", "R": "л", "D": "д", "T": "т"}[k] + A + "р"
        if slot == "N.ACC":
            return s, {"V": "н", "T": "т"}.get(k, "д") + I
        if slot == "N.GEN":
            return s, {"V": "н", "T": "т"}.get(k, "д") + I + "н"
        if slot == "N.DAT":
            return s, ("к" if k == "T" else "г") + A
        if slot == "N.LOC":
            return s, ("т" if k == "T" else "д") + A
        if slot == "N.ABL":
            return s, ("т" if k == "T" else "д") + A + "н"
        if slot == "N.PRIV":
            return s, "с" + I + "з"
        if slot == "N.PROPR":
            return s, {"V": "л", "R": "л", "D": "д", "T": "т"}[k] + ("уу" if self.back(s) else "үү")
        if slot.startswith("N.POSS"):
            v = k == "V"
            if slot == "N.POSS.1SG":
                return (s, "м") if v else (sv, I + "м")
            if slot == "N.POSS.2SG":
                return (s, "ң") if v else (sv, I + "ң")
            if slot == "N.POSS.3SG":
                return (s, "с" + I) if v else (sv, I)
            if slot == "N.POSS.1PL":
                return (s, "б" + I + "з") if v else (sv, I + "б" + I + "з")
        return None

    LONG = {"а": "аа", "е": "ээ", "о": "оо", "ө": "өө"}   # Kyrgyz long low vowels (ээ, not ее)

    def adj(self, s, slot):
        k = self.klass(s)
        if slot == "A.COMP":
            if k == "V":
                return s, "р" + self.LONG[self.lo(s)] + "к"
            sv = self.voice(s)
            I = self.hi(s)
            return sv, I + "р" + self.LONG[self.lo(sv + I)] + "к"
        if slot == "A.ABSTR":
            return s, {"V": "л", "R": "л", "D": "д", "T": "т"}[k] + self.hi(s) + "к"
        return None

    def verb(self, s, slot):
        k = self.klass(s)
        I, A = self.hi(s), self.lo(s)
        d = "т" if k == "T" else "д"
        if slot == "V.PST.3SG":
            return s, d + I
        if slot == "V.PST.1SG":
            return s, d + I + "м"
        if slot == "V.PST.1PL":
            return s, d + I + "к"
        if slot == "V.PTCP.PST":
            return s, ("к" if k == "T" else "г") + A + "н"
        if slot == "V.NEG.IMP.2SG":
            return s, ("п" if k == "T" else "б") + A
        if slot == "V.PRS.3SG":
            if k == "V":
                return s, "йт"
            sv = self.voice(s)
            return sv, A + "т"
        if slot == "V.CVB":
            if k == "V":
                return s, "п"
            return self.voice(s), I + "п"
        if slot == "V.INF":
            if k == "V":
                last = s[-1]
                if last == "а":
                    return s[:-1], "оо"
                if last == "е":
                    return s[:-1], "өө"
                if last in "уү":
                    return s, last
                return None
            sv = self.voice(s)
            return sv, ("уу" if self.back(s) else "үү")
        return None


# ================================================================ Turkmen
class Turkmen:
    BACK = set("aouy")
    FRONT = set("eäiöü")
    ROUND = set("oöuü")
    NO_VOICING = {"internet", "uniwersitet", "maglumat"}
    VOICING_MONO = {"süýt": "süýd"}
    VOWEL_LOSS = {"ogul": "ogl", "burun": "burn", "agyz": "agz"}

    @property
    def V(self):
        return self.BACK | self.FRONT

    def last_v(self, s):
        v = _vowels(s, self.V)
        return v[-1] if v else "e"

    def back(self, s):
        return self.last_v(s) in self.BACK

    def A(self, s):
        return "a" if self.back(s) else "e"

    def I(self, s):
        return "y" if self.back(s) else "i"

    def vfinal(self, s):
        return s[-1] in self.V

    def stem_before_vowel(self, s):
        if s in self.VOWEL_LOSS:
            return self.VOWEL_LOSS[s]
        if s in self.VOICING_MONO:
            return self.VOICING_MONO[s]
        if s in self.NO_VOICING or _syll(s, self.V) < 2:
            return s
        return s[:-1] + {"p": "b", "ç": "j", "k": "g", "t": "d"}.get(s[-1], s[-1])

    def link_I(self, stem, word_final):
        """Connecting high vowel right after a consonant-final stem.
        Rounded (u/ü) only after a monosyllabic stem with a rounded vowel, and
        only when the vowel is not word-final (ogluň, gözüm; but ogly, gözi)."""
        vs = _vowels(stem, self.V)
        if len(vs) == 1 and vs[0] in self.ROUND and not word_final:
            return "u" if vs[0] in self.BACK else "ü"
        return self.I(stem)

    def noun(self, s, slot):
        vf = self.vfinal(s)
        A, I = self.A(s), self.I(s)
        sv = self.stem_before_vowel(s)
        if slot == "N.PL":
            return s, "l" + A + "r"
        if slot == "N.LOC":
            return s, "d" + A
        if slot == "N.ABL":
            return s, "d" + A + "n"
        if slot == "N.PRIV":
            return s, "s" + I + "z"
        if slot == "N.PROPR":
            return s, "l" + I
        if slot == "N.ACC":
            return (s, "n" + I) if vf else (sv, self.I(sv))
        if slot == "N.GEN":
            return (s, "n" + I + "ň") if vf else (sv, self.link_I(sv, False) + "ň")
        if slot == "N.DAT":
            if vf:
                new = {"a": "a", "e": "ä", "y": "a", "i": "ä"}.get(s[-1])
                if new is None or new == s[-1]:
                    return None           # vowel-final dative is not distinct in writing
                return s[:-1], new
            return sv, A
        if slot.startswith("N.POSS"):
            if vf:
                return s, {"N.POSS.1SG": "m", "N.POSS.2SG": "ň", "N.POSS.3SG": "s" + I,
                           "N.POSS.1PL": "m" + I + "z"}[slot]
            if slot == "N.POSS.3SG":
                return sv, self.I(sv)
            L = self.link_I(sv, False)
            return sv, {"N.POSS.1SG": L + "m", "N.POSS.2SG": L + "ň",
                        "N.POSS.1PL": L + "m" + self.I(sv) + "z"}[slot]
        return None

    def adj(self, s, slot):
        vf = self.vfinal(s)
        base = s
        flags = []
        if vf and s[-1] == "y" and _vowels(s, self.V)[0] in self.ROUND:
            base = s[:-1] + "u"           # gowy -> gowulyk, uly -> ululyk
        if slot == "A.ABSTR":
            return base, "l" + self.I(s) + ("k"), flags
        if slot == "A.COMP":
            if vf:
                flags.append("tk_vowel_final_comparative")
            return base, "r" + ("a" if self.back(s) else "ä") + "k", flags
        return None

    def verb(self, s, slot):
        A, I = self.A(s), self.I(s)
        flags = []
        vs = _vowels(s, self.V)
        if slot.startswith("V.PST") and len(vs) == 1 and vs[0] in self.ROUND:
            flags.append("tk_rounded_monosyllable_past")
        if slot == "V.INF":
            return s, "m" + A + "k", flags
        if slot == "V.NEG.IMP.2SG":
            return s, "m" + A, flags
        if slot == "V.PST.3SG":
            return s, "d" + I, flags
        if slot == "V.PST.1SG":
            return s, "d" + I + "m", flags
        if slot == "V.PST.1PL":
            return s, "d" + I + "k", flags
        return None


# ================================================================ Old Turkic
class OldTurkic:
    BACK = set("aıou")
    FRONT = set("eiöü")
    ROUND = set("oöuü")
    VOWEL_LOSS = {"oğul": "oğl", "ağız": "ağz"}

    @property
    def V(self):
        return self.BACK | self.FRONT

    def last_v(self, s):
        v = _vowels(s, self.V)
        return v[-1] if v else "e"

    def A(self, s):
        return "a" if self.last_v(s) in self.BACK else "e"

    def I(self, s):
        v = self.last_v(s)
        if v in self.BACK:
            return "u" if v in self.ROUND else "ı"
        return "ü" if v in self.ROUND else "i"

    def vfinal(self, s):
        return s[-1] in self.V

    def noun(self, s, slot):
        vf = self.vfinal(s)
        A, I = self.A(s), self.I(s)
        sv = self.VOWEL_LOSS.get(s, s)
        back = self.last_v(s) in self.BACK
        if slot == "N.PL":
            return s, "l" + A + "r"
        if slot == "N.LOC":
            return s, "d" + A
        if slot == "N.DAT":
            return s, ("q" if back else "k") + A
        if slot == "N.PRIV":
            return s, "s" + I + "z"
        if slot == "N.PROPR":
            return s, "l" + I + "g"
        if slot == "N.GEN":
            return (s, "n" + I + "ŋ") if vf else (sv, self.I(sv) + "ŋ")
        if slot == "N.POSS.1SG":
            return (s, "m") if vf else (sv, self.I(sv) + "m")
        if slot == "N.POSS.3SG":
            # word-final 3SG possessive vowel is 2-way (ı/i), not rounded:
            # DTS (1969) s.v. ÖG I "ögi jetmiš er", "ögi bilgi keŋ" (cf. 1SG "ögüm", ÖG II)
            i2 = "ı" if self.last_v(sv) in self.BACK else "i"
            return (s, "s" + i2) if vf else (sv, i2)
        return None

    def adj(self, s, slot):
        return None

    def verb(self, s, slot):
        vf = self.vfinal(s)
        A, I = self.A(s), self.I(s)
        if slot == "V.EVID":
            # -mIš is 2-way (ı/i), never rounded: runic spelling with the unrounded
            # vowel sign; Tekin (1968) reads e.g. "olurmıš" (KT E1), not "olurmuš".
            return s, "m" + ("ı" if self.last_v(s) in self.BACK else "i") + "š"
        if slot == "V.AOR.NEG":
            return s, "m" + A + "z"
        if slot == "V.CVB":
            return (s, "p") if vf else (s, I + "p")
        return None


ENGINES = {"tr": Turkish(), "az": Azerbaijani(), "uz": Uzbek(), "kk": Kazakh(),
           "ky": Kyrgyz(), "tk": Turkmen(), "otk": OldTurkic()}


def generate(lang, lemma, pos, slot):
    """Return (form, segmentation, flags) or None if the slot does not apply."""
    if slot not in INVENTORY[lang].get(pos, []):
        return None
    eng = ENGINES[lang]
    fn = {"noun": eng.noun, "adjective": eng.adj, "verb": eng.verb}[pos]
    res = fn(lemma, slot)
    if res is None:
        return None
    flags = []
    if len(res) == 3:
        stem, suffix, flags = res
    else:
        stem, suffix = res
    parts = suffix.split("-")            # kk present: stem-a-dy segmentation
    if lang == "ky" and stem.endswith("й") and parts[0].startswith("у"):
        # Kyrgyz spelling: й + у is written ю (ой + ум -> оюм)
        stem, parts[0] = stem[:-1], "ю" + parts[0][1:]
    form = stem + "".join(parts)
    seg = "-".join([stem] + parts)
    return form, seg, list(flags)
