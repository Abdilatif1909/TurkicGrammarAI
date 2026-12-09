"""Draw the round-2 expert-verification sample for TurkicLex-7 v1.1.0.

Design (per language, seed fixed):
  1. every (language, slot) pair with no item in the round-1 control set
     -> up to 3 random forms from that slot;
  2. every form carrying a rule flag (low-confidence phonology) -> all of them;
  3. random forms not in the control set from the remaining slots, to reach the
     language target (40 for modern languages, 25 for Old Turkic).
Writes validation/round2_sample.json. Standard library only.
"""
import json, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from turkiclex_gen import INVENTORY  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):          # Windows consoles (cp1251 etc.) cannot print ö, š, ŋ
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
SEED = 20261204
TARGET = {"uz": 40, "tr": 40, "az": 40, "kk": 40, "ky": 40, "tk": 40, "otk": 25}
PER_UNCOVERED_SLOT = 3
REVIEWERS = {"uz": "Zebo Yakhshieva", "otk": "Zebo Yakhshieva", "tr": "Abdilatif Meyliyev",
             "az": "Shaxboz Eshqobilov", "kk": "Mironshoh Ortikov", "ky": "Gulmera Pardayeva",
             "tk": "Farrukh Ishkobilov"}


def main():
    rng = random.Random(SEED)
    ctrl = json.loads((ROOT / "validation" / "control_test_report.json").read_text(encoding="utf-8"))
    covered = {(r["lang"], r["slot"]) for r in ctrl["results"] if "slot" in r}
    sample, manifest = {}, {"seed": SEED, "design": __doc__.strip(), "languages": {}}
    for lang, target in TARGET.items():
        recs = json.loads((ROOT / "data" / f"{lang}.json").read_text(encoding="utf-8"))
        pool = [r for r in recs if r["slot"] != "BASE" and r["control"] == "not_in_control_set"]
        chosen, why = [], {}
        slots = [s for p in INVENTORY[lang] for s in INVENTORY[lang][p]]
        for s in slots:
            if (lang, s) in covered:
                continue
            cand = [r for r in pool if r["slot"] == s]
            for r in rng.sample(cand, min(PER_UNCOVERED_SLOT, len(cand))):
                chosen.append(r); why[r["id"]] = "slot_not_in_round1"
        for r in pool:
            if r["rule_flags"] and r["id"] not in why:
                chosen.append(r); why[r["id"]] = "rule_flag:" + ",".join(r["rule_flags"])
        rest = [r for r in pool if r["id"] not in why]
        for r in rng.sample(rest, max(0, target - len(chosen))):
            chosen.append(r); why[r["id"]] = "random_new_item"
        chosen.sort(key=lambda r: r["form"])
        sample[lang] = [{"id": r["id"], "form": r["form"], "lemma": r["lemma"], "slot": r["slot"],
                         "gloss": r["gloss"], "segmentation": r["segmentation"],
                         "reason": why[r["id"]]} for r in chosen]
        manifest["languages"][lang] = {"reviewer": REVIEWERS[lang], "pool_generated_forms":
                                       sum(r["slot"] != "BASE" for r in recs),
                                       "pool_not_in_round1": len(pool), "sample_size": len(chosen)}
    out = {"manifest": manifest, "sample": sample}
    (ROOT / "validation" / "round2_sample.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                                            encoding="utf-8", newline="\n")
    print(json.dumps(manifest["languages"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
