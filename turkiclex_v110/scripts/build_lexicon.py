"""Build the v1.1.0 base lexicon from the expert-verification JSON.

Applies the reviewer decisions of 2026-12-04 and assigns concept IDs.
Standard library only.
"""
import json, re, sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):          # Windows consoles (cp1251 etc.) cannot print ö, š, ŋ
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "validation" / "TurkicLex7_verification_results.json"
OUT = ROOT / "lexicon"

# --- reviewer decisions (2026-12-04) -------------------------------------
# key: (lang, sheet_row_id)  -> replacement fields
LEMMA_CORRECTIONS = {
    ("otk", 20): {"form": "yış", "gloss": "forest; wooded mountain"},
    ("otk", 36): {"form": "ög", "gloss": "mind; intellect"},
    ("otk", 70): {"form": "uq", "gloss": "understand; comprehend"},
    ("ky", 42):  {"gloss": "spring"},
    ("otk", 72): {"form": "saqla", "gloss": "keep; preserve",
                  "source_note": "DTS (1969: 487) s.v. SAQLA- I 'сохранять' (QBN 25; ЛОК 23); "
                                 "SAQLAN- refl. of saqla- (DTS 1969: 487; MK II 247; QBN 187; KP 17). "
                                 "OT saq is an adjective/interjection 'alert, be vigilant' "
                                 "(DTS 1969: 486; MK I 333), not a verb."},
}
PENDING = {}
ADDITIONS = {
    "ky": [{"form": "жай", "pos": "noun", "gloss": "summer",
            "source_note": "added 2026-12-04: Kyrgyz 'summer' = жай (жаз = spring), decision by A. Meyliyev after review by G. Pardayeva"}],
}

# --- concept IDs ----------------------------------------------------------
CONCEPT_MERGE = {
    "earth; place": ["EARTH"], "earth; land": ["EARTH"], "earth": ["EARTH"],
    "do": ["DO"], "do; make": ["DO"],
    "save; keep": ["KEEP"], "keep; preserve": ["KEEP"], "hide; keep": ["KEEP"], "keep; guard": ["KEEP"],
    "science": ["SCIENCE"], "science; subject": ["SCIENCE"],
    "number": ["NUMBER"], "number; digit": ["NUMBER"],
    "food": ["FOOD"], "pilaf; food": ["FOOD"],
    "sun; day": ["SUN", "DAY"], "sun": ["SUN"], "day": ["DAY"],
    "moon; month": ["MOON"], "go; exist": ["GO"], "go": ["GO"],
    "read; study": ["READ"], "read; call": ["READ"],
    "blue": ["BLUE"], "blue; sky-colored": ["BLUE"],
    "forest; wooded mountain": ["FOREST"], "mind; intellect": ["MIND"], "mind": ["MIND"],
    "understand; comprehend": ["UNDERSTAND"], "understand": ["UNDERSTAND"],
    "great": ["BIG"], "big": ["BIG"],
}

def concept_ids(gloss: str):
    if gloss in CONCEPT_MERGE:
        return CONCEPT_MERGE[gloss]
    first = gloss.split(";")[0].strip()
    return [re.sub(r"[^A-Z0-9]+", "_", first.upper()).strip("_")]

OT_TRANSLIT = str.maketrans({"ş": "š", "ç": "č"})

def main():
    data = json.loads(SRC.read_text(encoding="utf-8"))
    OUT.mkdir(exist_ok=True)
    report = {}
    for lang, L in data["languages"].items():
        entries = []
        for row in L["lemmas"]:
            e = {"form": row["form"], "pos": row["pos"], "gloss": row["gloss"],
                 "verification": {"reviewer": L["reviewer"], "sheet_row_id": row["id"],
                                  "status": row["status_code"], "dictionary": row["dictionary"]}}
            key = (lang, row["id"])
            if key in LEMMA_CORRECTIONS:
                old = {"form": e["form"], "gloss": e["gloss"]}
                e.update({k: v for k, v in LEMMA_CORRECTIONS[key].items() if k != "source_note"})
                if "source_note" in LEMMA_CORRECTIONS[key]:
                    e["verification"]["source_note"] = LEMMA_CORRECTIONS[key]["source_note"]
                e["verification"]["corrected_from"] = old
                e["verification"]["reviewer_comment"] = row["comment"]
            if key in PENDING:
                e["status"] = "pending"
                e["verification"]["pending_reason"] = PENDING[key]
                e["verification"]["reviewer_comment"] = row["comment"]
            entries.append(e)
        for add in ADDITIONS.get(lang, []):
            entries.append({"form": add["form"], "pos": add["pos"], "gloss": add["gloss"],
                            "verification": {"status": "added", "note": add["source_note"]}})
        for i, e in enumerate(entries, 1):
            if lang == "otk":
                e["form"] = e["form"].translate(OT_TRANSLIT)
            e["lemma_id"] = f"{lang}:{i:03d}"
            e["concept_ids"] = concept_ids(e["gloss"])
            e.setdefault("status", "active")
        (OUT / f"{lang}.json").write_text(json.dumps(entries, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        report[lang] = {"entries": len(entries), "active": sum(e["status"] == "active" for e in entries),
                        "pending": sum(e["status"] == "pending" for e in entries)}
    print(json.dumps(report, ensure_ascii=False))

if __name__ == "__main__":
    main()
