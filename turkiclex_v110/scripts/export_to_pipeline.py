"""Export TurkicLex v1.1.0 records in the legacy raw-lexicon schema."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = PACKAGE_ROOT.parent
sys.path.insert(0, str(REPO_ROOT))

from backend.data_pipeline.loader import load_language_file


LANGUAGE_FILES = {
    "uz": "uzbek_words.json",
    "tr": "turkish_words.json",
    "az": "azerbaijani_words.json",
    "kk": "kazakh_words.json",
    "ky": "kyrgyz_words.json",
    "tk": "turkmen_words.json",
    "otk": "old_turkic_words.json",
}
POS_MAP = {"noun": "noun", "adjective": "adjective", "verb": "verb"}


def export_record(record: dict, language: str) -> dict:
    if record["lang"] != language:
        raise ValueError(f"{record['id']}: language does not match {language}")
    pos = record["pos"]
    if pos not in POS_MAP:
        raise ValueError(f"{record['id']}: unsupported POS {pos!r}")

    flags = record.get("rule_flags", [])
    if not isinstance(flags, list) or not all(isinstance(flag, str) for flag in flags):
        raise ValueError(f"{record['id']}: rule_flags must be a list of strings")
    notes = f"id={record['id']}; slot={record['slot']}; seg={record['segmentation']}"
    if flags:
        notes += "; flags=" + ", ".join(flags)
    notes += f"; ipa_method={record['ipa_method']}"
    if record["frequency_source"] is not None:
        notes += f"; frequency_source={record['frequency_source']}"

    if record["slot"] == "BASE":
        verification = record["verification"]
        source = verification.get("dictionary") or verification.get("note")
    else:
        source = "rule-generated v1.1.0 (turkiclex_gen.py)"

    if not isinstance(source, str) or not source.strip():
        raise ValueError(f"{record['id']}: source is missing")
    frequency = record["frequency"]
    if frequency is not None and type(frequency) is not int:
        raise ValueError(f"{record['id']}: frequency must be an integer or null")

    return {
        "word": record["form"],
        "lemma": record["lemma"],
        # No separate root analysis exists in v1.1.0; use the lemma as a proxy.
        "root": record["lemma"],
        "pos": POS_MAP[pos],
        "ipa": record["ipa"],
        "meaning": record["gloss"],
        "frequency": frequency,
        "source": source,
        "notes": notes,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--overwrite", action="store_true", help="replace existing exported files")
    args = parser.parse_args()
    data_dir = PACKAGE_ROOT / "data"
    output_dir = PACKAGE_ROOT / "pipeline_input"
    with (data_dir / "STATS.json").open(encoding="utf-8") as handle:
        stats = json.load(handle)

    exports = {}
    for language, filename in LANGUAGE_FILES.items():
        with (data_dir / f"{language}.json").open(encoding="utf-8") as handle:
            records = json.load(handle)
        exported = [
            export_record(record, language)
            for record in records
            if record["status"] != "pending"
        ]
        expected = stats["per_language"][language]["total_records"]
        if len(exported) != expected:
            raise ValueError(f"{language}: exported {len(exported)}, expected {expected}")
        exports[filename] = (language, exported)

    output_dir.mkdir(parents=True, exist_ok=True)
    if not args.overwrite:
        existing = [filename for filename in exports if (output_dir / filename).exists()]
        if existing:
            raise FileExistsError(f"Export files already exist: {existing}; use --overwrite")
    for filename, (language, rows) in exports.items():
        path = output_dir / filename
        with path.open("w" if args.overwrite else "x", encoding="utf-8", newline="\n") as handle:
            json.dump(rows, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        loaded = load_language_file(path)
        if len(loaded) != len(rows):
            raise ValueError(f"{path}: loader returned {len(loaded)} of {len(rows)} rows")
        print(f"{language}: exported={len(rows)} loaded={len(loaded)} path={path}")


if __name__ == "__main__":
    main()
