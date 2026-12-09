"""Build the full TurkicLex-7 v1.1.0 dataset from the base lexicon + generator.

Output: data/<lang>.json (one record per base lexeme and per generated form)
        data/STATS.json  (all counts computed here; nothing typed by hand)
Standard library only.
"""
import json, sys, collections
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from turkiclex_gen import generate, INVENTORY, SLOT_GLOSS  # noqa: E402
from turkiclex_ipa import ipa  # noqa: E402
IPA_METHOD = {l: "rule-based broad phonemic transcription from orthography (turkiclex_ipa.py)" for l in ["uz", "tr", "az", "kk", "ky", "tk"]}
IPA_METHOD["otk"] = "conventional IPA rendering of the scholarly transliteration (turkiclex_ipa.py)"

if hasattr(sys.stdout, "reconfigure"):          # Windows consoles (cp1251 etc.) cannot print ö, š, ŋ
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
LANGS = ["uz", "tr", "az", "kk", "ky", "tk", "otk"]


def control_index():
    rep = json.loads((ROOT / "validation" / "control_test_report.json").read_text(encoding="utf-8"))
    idx = {}
    for r in rep["results"]:
        if "slot" in r:
            idx[(r["lang"], r["lemma"], r["slot"])] = r["match"]
    return idx


def main():
    ctrl = control_index()
    stats = {"per_language": {}, "per_slot": {}}
    out_dir = ROOT / "data"
    out_dir.mkdir(exist_ok=True)
    for lang in LANGS:
        lex = json.loads((ROOT / "lexicon" / f"{lang}.json").read_text(encoding="utf-8"))
        recs, n = [], 0
        for e in lex:
            n += 1
            recs.append({"id": f"{lang}:B{n:04d}", "lang": lang, "form": e["form"], "lemma": e["form"],
                         "lemma_id": e["lemma_id"], "pos": e["pos"], "slot": "BASE",
                         "gloss": e["gloss"], "segmentation": e["form"], "ipa": ipa(lang, e["form"]),
                         "ipa_method": IPA_METHOD[lang], "concept_ids": e["concept_ids"],
                         "status": e["status"], "origin": "base_lexicon",
                         "verification": e["verification"]})
        k = 0
        for e in lex:
            if e["status"] != "active":
                continue
            for slot in INVENTORY[lang].get(e["pos"], []):
                g = generate(lang, e["form"], e["pos"], slot)
                if g is None:
                    continue
                form, seg, flags = g
                if form == e["form"]:
                    continue
                k += 1
                c = ctrl.get((lang, e["form"], slot))
                recs.append({"id": f"{lang}:F{k:05d}", "lang": lang, "form": form, "lemma": e["form"],
                             "lemma_id": e["lemma_id"], "pos": e["pos"], "slot": slot,
                             "gloss": f"{e['gloss']} ({SLOT_GLOSS[slot]})", "segmentation": seg,
                             "ipa": ipa(lang, form, seg), "ipa_method": IPA_METHOD[lang],
                             "concept_ids": e["concept_ids"], "status": "active",
                             "origin": "rule_generated_v1.1.0", "rule_flags": flags,
                             "control": {True: "verified_reproduced", "convention_conflict": "convention_conflict"}
                             .get(c, "not_in_control_set")})
        (out_dir / f"{lang}.json").write_text(json.dumps(recs, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        forms = [r for r in recs if r["slot"] != "BASE"]
        slot_counts = collections.Counter(r["slot"] for r in forms)
        stats["per_language"][lang] = {
            "base_lexemes": sum(r["slot"] == "BASE" for r in recs),
            "base_active": sum(r["slot"] == "BASE" and r["status"] == "active" for r in recs),
            "base_pending": sum(r["slot"] == "BASE" and r["status"] == "pending" for r in recs),
            "generated_forms": len(forms),
            "total_records": len(recs),
            "unique_surface_forms": len({r["form"] for r in recs}),
            "forms_flagged_for_review": sum(bool(r["rule_flags"]) for r in forms),
            "forms_reproducing_verified_items": sum(r["control"] == "verified_reproduced" for r in forms),
            "slots": dict(sorted(slot_counts.items())),
        }
        for s, c in slot_counts.items():
            stats["per_slot"].setdefault(s, {})[lang] = c
    pl = stats["per_language"]
    stats["totals"] = {key: sum(v[key] for v in pl.values()) for key in
                       ["base_lexemes", "base_active", "base_pending", "generated_forms", "total_records",
                        "forms_flagged_for_review", "forms_reproducing_verified_items"]}
    stats["totals"]["unique_surface_forms_all_languages"] = len(
        {(lang, r["form"]) for lang in LANGS
         for r in json.loads((out_dir / f"{lang}.json").read_text(encoding="utf-8"))})
    (out_dir / "STATS.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(stats["totals"], ensure_ascii=False))
    for lang in LANGS:
        v = pl[lang]
        print(lang, {k: v[k] for k in ["base_lexemes", "generated_forms", "total_records",
                                        "unique_surface_forms", "forms_flagged_for_review"]})


if __name__ == "__main__":
    main()
