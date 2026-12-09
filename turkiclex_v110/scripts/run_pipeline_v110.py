"""Run the legacy lexicon, cognate and lineage stages without model experiments."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
import sys

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = PACKAGE_ROOT.parent
sys.path.insert(0, str(REPO_ROOT))

from backend.cognate import build_cognates
from backend.data_pipeline import build_lexicon, loader, normalize
from backend.lineage import build_lineage
from scripts.compute_ground_truth_stats import normalized_text

LANGUAGE_CODES = {
    "uzbek": "uz",
    "turkish": "tr",
    "azerbaijani": "az",
    "kazakh": "kk",
    "kyrgyz": "ky",
    "turkmen": "tk",
    "old_turkic": "otk",
}


def run_stages(raw_dir: Path, output_dir: Path | None) -> dict:
    old_turkic_label = build_lineage.OLD_TURKIC
    try:
        build_lineage.OLD_TURKIC = "otk"
        return _run_stages(raw_dir, output_dir)
    finally:
        build_lineage.OLD_TURKIC = old_turkic_label


def _run_stages(raw_dir: Path, output_dir: Path | None) -> dict:
    files = loader.discover_word_files(raw_dir)
    if {path.name for path in files} != set(loader.ACTIVE_LANGUAGE_FILES):
        raise ValueError(f"{raw_dir}: expected all active language files")

    raw_records = loader.load_raw_lexicon(raw_dir)
    frequency_counts = Counter(
        LANGUAGE_CODES[record.language]
        for record in raw_records if record.frequency is not None
    )
    language_counts = {
        LANGUAGE_CODES[language]: count
        for language, count in loader.count_by_language(raw_records).items()
    }
    lexical_entries = [
        replace(entry, language=LANGUAGE_CODES[entry.language])
        for entry in normalize.normalize_lexicon(raw_records)
    ]
    manifest = normalize.build_dataset_manifest(lexical_entries)
    entries = [entry.to_dict() for entry in lexical_entries]
    groups, memberships = build_cognates.build_groups(entries)
    with_cognates = []
    for entry, ids in zip(entries, memberships):
        row = dict(entry)
        row["cognate_ids"] = sorted(ids)
        with_cognates.append(row)
    links, no_anchor_groups = build_lineage.build_lineage_links(groups)
    full_entries = build_lineage.enrich_entries(with_cognates, links)

    if output_dir is not None:
        build_lexicon.write_jsonl(output_dir / "lexicon_master.jsonl", entries)
        build_lexicon.write_json(output_dir / "dataset_manifest.json", manifest)
        build_cognates.write_jsonl(output_dir / "cognate_groups.jsonl", groups)
        build_cognates.write_jsonl(output_dir / "lexicon_master_with_cognates.jsonl", with_cognates)
        cognate_stats = output_dir / "cognate_stats.md"
        build_cognates.write_stats(cognate_stats, groups, entries, memberships)
        stats_text = cognate_stats.read_text(encoding="utf-8")
        default_input = "- Input is `data/processed/lexicon_master.jsonl`."
        if stats_text.count(default_input) != 1:
            raise ValueError(f"{cognate_stats}: expected input-path description not found")
        actual_input = (output_dir / "lexicon_master.jsonl").relative_to(REPO_ROOT)
        cognate_stats.write_text(
            stats_text.replace(default_input, f"- Input is `{actual_input}`."),
            encoding="utf-8",
            newline="\n",
        )
        build_lineage.write_jsonl(output_dir / "lineage_links.jsonl", links)
        build_lineage.write_jsonl(output_dir / "lexicon_master_full.jsonl", full_entries)
        build_lineage.write_stats(
            output_dir / "lineage_stats.md",
            groups=groups,
            lineage_links=links,
            no_anchor_groups=no_anchor_groups,
            enriched_entries=full_entries,
        )

    return {
        "total_records": len(raw_records),
        "per_language_records": dict(sorted(language_counts.items())),
        "unique_surface_forms": len({
            value for record in raw_records
            if (value := normalized_text(record.surface_form)) is not None
        }),
        "unique_lemmas": len({
            value for record in raw_records
            if (value := normalized_text(record.lemma)) is not None
        }),
        "unique_language_form_pairs": len({
            (LANGUAGE_CODES[record.language], value) for record in raw_records
            if (value := normalized_text(record.surface_form)) is not None
        }),
        "records_with_ipa": sum(
            normalized_text(record.ipa) is not None for record in raw_records
        ),
        "per_language_records_with_frequency": {
            language: frequency_counts.get(language, 0)
            for language in sorted(language_counts)
        },
        "cognate_groups": len(groups),
        "old_turkic_anchored_lineage_groups": len(links),
        "lineage_participating_entries": sum(bool(row["lineage_ids"]) for row in full_entries),
    }


def render_comparison(comparison: dict) -> str:
    baseline = comparison["v1.0.0"]
    current = comparison["v1.1.0"]
    lines = [
        "# Dataset comparison",
        "",
        "Surface forms and lemmas are counted globally across languages after Unicode NFC normalization, whitespace collapsing and trimming; comparisons are case-sensitive.",
        "Language/form pairs use the normalized surface form and filename-derived language.",
        "Records with IPA have a nonempty IPA value after the same text normalization.",
        "",
        "| Measure | v1.0.0 | v1.1.0 |",
        "|---|---:|---:|",
    ]
    for label, key in (
        ("Total records", "total_records"),
        ("Unique surface forms", "unique_surface_forms"),
        ("Unique lemmas", "unique_lemmas"),
        ("Unique (lang, form) pairs", "unique_language_form_pairs"),
        ("Records with IPA", "records_with_ipa"),
        ("Cognate groups", "cognate_groups"),
        ("Old Turkic-anchored lineage groups", "old_turkic_anchored_lineage_groups"),
        ("Lineage-participating entries", "lineage_participating_entries"),
    ):
        lines.append(f"| {label} | {baseline[key]} | {current[key]} |")
    for title, key in (
        ("Records per language", "per_language_records"),
        ("Records with non-null frequency per language", "per_language_records_with_frequency"),
    ):
        lines.extend(["", f"## {title}", "", "| Language | v1.0.0 | v1.1.0 |", "|---|---:|---:|"])
        for language in sorted(baseline[key].keys() | current[key].keys()):
            lines.append(f"| {language} | {baseline[key].get(language, 0)} | {current[key].get(language, 0)} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--overwrite", action="store_true", help="replace existing pipeline outputs")
    parser.add_argument(
        "--baseline-raw-dir",
        type=Path,
        default=REPO_ROOT / "data" / "raw",
        help="directory containing the original v1.0.0 raw files",
    )
    args = parser.parse_args()
    output_dir = PACKAGE_ROOT / "pipeline_output"
    if output_dir.exists() and not args.overwrite:
        raise FileExistsError(f"Output directory exists: {output_dir}; use --overwrite")
    baseline_files = loader.discover_word_files(args.baseline_raw_dir)
    if {path.name for path in baseline_files} != set(loader.ACTIVE_LANGUAGE_FILES):
        raise ValueError(f"{args.baseline_raw_dir}: expected all active language files")
    if all(
        json.loads(path.read_text(encoding="utf-8"))
        == json.loads((PACKAGE_ROOT / "pipeline_input" / path.name).read_text(encoding="utf-8"))
        for path in baseline_files
    ):
        raise ValueError(
            "Baseline raw data matches v1.1.0 pipeline input; "
            "supply the original v1.0.0 files with --baseline-raw-dir"
        )
    print("Running v1.0.0 baseline from raw files...", flush=True)
    baseline = run_stages(args.baseline_raw_dir, None)
    print("Running v1.1.0 pipeline...", flush=True)
    current = run_stages(PACKAGE_ROOT / "pipeline_input", output_dir)
    comparison = {"v1.0.0": baseline, "v1.1.0": current}
    build_lexicon.write_json(output_dir / "comparison.json", comparison)
    (output_dir / "comparison.md").write_text(
        render_comparison(comparison), encoding="utf-8", newline="\n"
    )
    print(json.dumps(comparison, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
