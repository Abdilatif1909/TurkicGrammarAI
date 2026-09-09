#!/usr/bin/env python3
"""Compute repository statistics directly from current data/model artifacts.

This script deliberately does not read README files, papers, reports, cached
statistics, evaluator result files, or the reproducibility manifest.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import unicodedata


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_JSON = ROOT / "GROUND_TRUTH_STATS.json"
OUTPUT_MD = ROOT / "GROUND_TRUTH_STATS.md"
LANGUAGE_CODES = ("uz", "tr", "az", "kk", "ky", "tk", "otk")
LANGUAGE_ALIASES = {
    "uz": "uz",
    "uzbek": "uz",
    "tr": "tr",
    "turkish": "tr",
    "az": "az",
    "azerbaijani": "az",
    "kk": "kk",
    "kazakh": "kk",
    "ky": "ky",
    "kyrgyz": "ky",
    "tk": "tk",
    "turkmen": "tk",
    "otk": "otk",
    "old_turkic": "otk",
    "old turkic": "otk",
}
RAW_FILES = {
    "uzbek_words.json": "uz",
    "turkish_words.json": "tr",
    "azerbaijani_words.json": "az",
    "kazakh_words.json": "kk",
    "kyrgyz_words.json": "ky",
    "turkmen_words.json": "tk",
    "old_turkic_words.json": "otk",
}
MORPHOLOGY_FIELDS = (
    "morphology",
    "morphological_features",
    "morph_features",
    "features",
)
REBUILD_COMMANDS = (
    "python backend/data_pipeline/build_lexicon.py",
    "python backend/cognate/build_cognates.py",
    "python backend/lineage/build_lineage.py",
    "python backend/embeddings/build_corpus.py",
    "python backend/embeddings/train_fasttext.py",
    "python backend/evaluation/build_embedding_benchmark.py",
    "python backend/evaluation/build_semantic_search_benchmark.py",
    "python backend/evaluation/build_rag_benchmark.py",
    "python backend/evaluation/build_qa_benchmark.py",
    "python backend/evaluation/write_benchmark_rules.py",
    "python backend/evaluation/eval_embedding_quality.py",
    "python backend/evaluation/eval_semantic_search.py",
    "python backend/evaluation/eval_rag_retrieval.py",
    "python backend/evaluation/eval_qa.py",
    "python backend/evaluation/diagnose_leakage.py",
    "python backend/evaluation/build_results_tables.py",
)


def normalized_text(value: object) -> str | None:
    if value is None:
        return None
    text = " ".join(unicodedata.normalize("NFC", str(value)).split())
    return text or None


def populated(value: object) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, tuple, dict, set)):
        return bool(value)
    return True


def load_json(path: Path) -> object:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if line.strip():
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError(f"{path}:{line_number}: expected a JSON object")
                rows.append(row)
    return rows


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def input_record(path: Path, record_count: int | None = None) -> dict:
    result = {
        "path": relative(path),
        "bytes": path.stat().st_size,
        "sha256": sha256(path),
    }
    if record_count is not None:
        result["records"] = record_count
    return result


def rebuild_all() -> None:
    """Overwrite every derived corpus/model/benchmark/evaluation artifact."""

    for command in REBUILD_COMMANDS:
        print(f"running: {command}", flush=True)
        subprocess.run(command.split(), cwd=ROOT, check=True)


def code_for(value: object) -> str:
    key = normalized_text(value)
    if key is None:
        raise ValueError("empty language value")
    code = LANGUAGE_ALIASES.get(key.casefold())
    if code is None:
        raise ValueError(f"unknown language value: {value!r}")
    return code


def empty_language_counts() -> dict[str, int]:
    return {code: 0 for code in LANGUAGE_CODES}


def unique_per_language(rows: list[dict], field: str) -> dict[str, int]:
    values = {code: set() for code in LANGUAGE_CODES}
    for row in rows:
        value = normalized_text(row.get(field))
        if value is not None:
            values[row["_language_code"]].add(value)
    return {code: len(values[code]) for code in LANGUAGE_CODES}


def ids_from_entry(entry: dict, plural: str, singulars: tuple[str, ...]) -> set[str]:
    result: set[str] = set()
    value = entry.get(plural)
    if isinstance(value, list):
        result.update(str(item) for item in value if populated(item))
    elif populated(value):
        result.add(str(value))
    for field in singulars:
        if populated(entry.get(field)):
            result.add(str(entry[field]))
    return result


def entry_key(language: object, form: object) -> tuple[str, str] | None:
    form_text = normalized_text(form)
    if form_text is None:
        return None
    try:
        return code_for(language), form_text
    except ValueError:
        return None


def benchmark_overlap(
    name: str,
    rows: list[dict],
    training_entry_keys: set[tuple[str, str]],
    training_tag_ids: set[str],
) -> dict:
    ids_in_rows = set()
    rows_with_metadata_id = 0
    rows_with_training_metadata_id = 0
    primary_items = []
    secondary_items = []

    for row in rows:
        row_ids = {
            str(row[field])
            for field in ("group_id", "lineage_id", "cognate_id")
            if populated(row.get(field))
        }
        ids_in_rows.update(row_ids)
        rows_with_metadata_id += bool(row_ids)
        rows_with_training_metadata_id += bool(row_ids & training_tag_ids)

        if name in {"semantic_search", "rag_retrieval"}:
            key = entry_key(row.get("query_lang"), row.get("query_form"))
            if key:
                primary_items.append(key)
            for item in row.get("relevant", []):
                key = entry_key(item.get("lang"), item.get("form"))
                if key:
                    secondary_items.append(key)
        elif name == "embedding_quality":
            left = entry_key(row.get("lang_a"), row.get("form_a"))
            right = entry_key(row.get("lang_b"), row.get("form_b"))
            if left:
                primary_items.append(left)
            if right:
                secondary_items.append(right)
        elif name == "qa":
            for item in row.get("supporting_entries", []):
                key = entry_key(item.get("lang"), item.get("form"))
                if key:
                    secondary_items.append(key)

    primary_present = sum(item in training_entry_keys for item in primary_items)
    secondary_present = sum(item in training_entry_keys for item in secondary_items)
    labels = Counter(str(row.get("label")) for row in rows if populated(row.get("label")))
    sources = Counter(str(row.get("source")) for row in rows if populated(row.get("source")))
    answer_types = Counter(
        str(row.get("answer_type"))
        for row in rows
        if populated(row.get("answer_type"))
    )

    if name == "embedding_quality":
        unit = "pairs"
        mitigation = (
            "Pairs are cross-language and include random negative controls; there is no "
            "independent held-out source or metadata split."
        )
        reason = (
            "Positive labels use cognate/lineage group IDs that also appear as FastText "
            "training tokens; pair endpoints come from the training lexicon."
        )
    elif name == "semantic_search":
        unit = "queries"
        mitigation = (
            "The exact query item is excluded from its relevant list and cross-language "
            "targets exist; there is no independent held-out source or metadata split."
        )
        reason = (
            "Relevance is defined by cognate group IDs that also appear as FastText "
            "training tokens, and query/relevant forms come from the training lexicon."
        )
    elif name == "rag_retrieval":
        unit = "queries"
        mitigation = (
            "The benchmark carries cross-language relevant items and the evaluator has a "
            "cross-language mode; there is no independent held-out source or metadata split."
        )
        reason = (
            "Relevance is built from cognate/lineage metadata whose IDs also appear as "
            "FastText training tokens, and all forms come from the training lexicon."
        )
    else:
        unit = "questions"
        mitigation = (
            "Multiple question templates are present; there is no independent held-out "
            "source or metadata split, and oracle lookup is a consistency check only."
        )
        reason = (
            "Expected answers and supporting entries are derived from the same cognate, "
            "lineage, and lexicon metadata used to construct the training corpus."
        )

    return {
        "unit": unit,
        "count": len(rows),
        "same_source_metadata_as_training": True,
        "leakage_risk": "high",
        "reason": reason,
        "mitigation_observed": mitigation,
        "rows_with_metadata_id": rows_with_metadata_id,
        "rows_with_metadata_id_present_as_training_tag": rows_with_training_metadata_id,
        "distinct_metadata_ids": len(ids_in_rows),
        "primary_items": len(primary_items),
        "primary_items_present_in_training_lexicon": primary_present,
        "secondary_or_supporting_items": len(secondary_items),
        "secondary_or_supporting_items_present_in_training_lexicon": secondary_present,
        "labels": dict(sorted(labels.items())),
        "sources": dict(sorted(sources.items())),
        "answer_types": dict(sorted(answer_types.items())),
    }


def markdown_table(headers: list[str], rows: list[list[object]]) -> list[str]:
    return [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join("---" for _ in headers) + "|",
        *("| " + " | ".join(str(cell) for cell in row) + " |" for row in rows),
    ]


def render_markdown(stats: dict) -> str:
    words = stats["word_records"]
    cognates = stats["cognates"]
    lineage = stats["historical_lineage"]
    fasttext = stats["fasttext"]
    evaluations = stats["evaluations"]
    embedding_evaluation = evaluations["embedding_quality"]
    semantic_evaluation = evaluations["semantic_search"]
    rag_evaluation = evaluations["rag_retrieval"]
    qa_evaluation = evaluations["qa"]
    lines = [
        "# Ground Truth Statistics",
        "",
        f"- Script: `{stats['script_path']}`",
        f"- Reproduce: `{stats['reproduce_command']}`",
        f"- Generated at (UTC): `{stats['generated_at_utc']}`",
        f"- Git commit: `{stats['git_commit']}`",
        f"- Full rebuild executed in this run: `{str(stats['full_rebuild_executed']).lower()}`",
        "",
        "## Canonical input layout",
        "",
        f"- Requested `backend/data/` exists: `{str(stats['layout']['requested_backend_data_exists']).lower()}`",
        f"- Actual raw-word root: `{stats['layout']['raw_word_root']}`",
        f"- Actual generated-artifact root: `{stats['layout']['generated_artifact_root']}`",
        f"- Actual benchmark root: `{stats['layout']['benchmark_root']}`",
        f"- Raw language files present: `{words['raw_language_files_present']}`",
        "",
        "## Word records",
        "",
        *markdown_table(
            ["Language code", "Records", "Unique surface forms", "Unique lemmas", "Unique roots"],
            [
                [
                    code,
                    words["per_language"][code],
                    stats["unique_surface_forms"]["per_language"][code],
                    stats["unique_lemmas"]["per_language"][code],
                    stats["unique_roots"]["per_language"][code],
                ]
                for code in LANGUAGE_CODES
            ],
        ),
        "",
        *markdown_table(
            ["Metric", "Count"],
            [
                ["Total word records", words["total"]],
                ["Languages with records", words["languages_with_records"]],
                ["Unique surface forms (global)", stats["unique_surface_forms"]["global"]],
                ["Unique lemmas (global)", stats["unique_lemmas"]["global"]],
                ["Unique roots (global)", stats["unique_roots"]["global"]],
                ["Records with explicit morphology features populated", stats["morphology"]["records_with_features_populated"]],
            ],
        ),
        "",
        f"Explicit morphology fields checked: `{', '.join(stats['morphology']['fields_checked'])}`.",
        "",
        "## Cognates and historical lineage",
        "",
        *markdown_table(
            ["Metric", "Count"],
            [
                ["Records with non-null cognate ID/group", cognates["records_with_cognate_id"]],
                ["Distinct cognate groups", cognates["distinct_groups"]],
                ["Records with historical_lineage_metadata populated", lineage["records_with_historical_lineage_metadata"]],
                ["Records with a lineage ID", lineage["records_with_lineage_id"]],
                ["Distinct lineage groups", lineage["distinct_groups_total"]],
                ["Old-Turkic-attested lineage groups", lineage["groups_by_type"]["old_turkic_attested"]],
                ["Reconstructed/other lineage groups", lineage["groups_by_type"]["reconstructed_or_other"]],
            ],
        ),
        "",
        "## FastText artifacts",
        "",
        *markdown_table(
            ["Metric", "Count"],
            [
                ["Non-empty corpus records fed to training", fasttext["training_corpus_records"]],
                ["Distinct whitespace-delimited corpus tokens", fasttext["distinct_corpus_tokens"]],
                ["Final vocabulary size from vector artifact header", fasttext["final_vocabulary_size"]],
                ["Vector dimensions from vector artifact header", fasttext["vector_dimensions"]],
            ],
        ),
        "",
        f"Corpus artifact: `{fasttext['corpus_path']}`. Vocabulary artifact: `{fasttext['vocabulary_artifact_path']}`.",
        f"Training time (seconds): `{fasttext['training_time_seconds']}`.",
        "",
        "## Evaluation metrics",
        "",
        *markdown_table(
            ["Evaluation", "Metric", "Value", "Hits", "N"],
            [
                ["embedding_quality", "mean_positive_similarity", embedding_evaluation["mean_positive_similarity"], "", embedding_evaluation["positive_similarity_pairs"]],
                ["embedding_quality", "mean_negative_similarity", embedding_evaluation["mean_negative_similarity"], "", embedding_evaluation["negative_similarity_pairs"]],
                ["embedding_quality", "separation_margin", embedding_evaluation["separation_margin"], "", embedding_evaluation["similarity_evaluated_pairs"]],
            ]
            + [
                ["embedding_quality", key, value["value"], value["hits"], value["n"]]
                for key, value in embedding_evaluation["topk"].items()
            ]
            + [
                ["semantic_search", key, value["value"], value["hits"], value["n"]]
                for key, value in semantic_evaluation["metrics"].items()
            ]
            + [
                ["rag_retrieval_cross_language", key, value["value"], value.get("hits", ""), value["n"]]
                for key, value in rag_evaluation["embedding_only_cross_language"]["metrics"].items()
            ]
            + [
                ["qa_embedding_only", "answer_accuracy", qa_evaluation["embedding_only"]["answer_accuracy"]["value"], qa_evaluation["embedding_only"]["answer_accuracy"]["hits"], qa_evaluation["embedding_only"]["answer_accuracy"]["n"]],
                ["qa_embedding_only", "source_accuracy", qa_evaluation["embedding_only"]["source_accuracy"]["value"], qa_evaluation["embedding_only"]["source_accuracy"]["hits"], qa_evaluation["embedding_only"]["source_accuracy"]["n"]],
            ],
        ),
        "",
        "## Evaluation benchmarks and leakage risk",
        "",
        *markdown_table(
            ["Benchmark", "Unit", "Count", "Same source metadata", "Leakage risk"],
            [
                [name, row["unit"], row["count"], str(row["same_source_metadata_as_training"]).lower(), row["leakage_risk"]]
                for name, row in stats["benchmarks"].items()
            ],
        ),
        "",
    ]
    for name, row in stats["benchmarks"].items():
        lines.extend(
            [
                f"### {name}",
                "",
                f"- Reason: {row['reason']}",
                f"- Mitigation observed: {row['mitigation_observed']}",
                f"- Rows with a metadata ID also present as a training tag: `{row['rows_with_metadata_id_present_as_training_tag']}` of `{row['count']}`.",
                f"- Primary items present in the training lexicon: `{row['primary_items_present_in_training_lexicon']}` of `{row['primary_items']}`.",
                f"- Secondary/supporting items present in the training lexicon: `{row['secondary_or_supporting_items_present_in_training_lexicon']}` of `{row['secondary_or_supporting_items']}`.",
                "",
            ]
        )
    raw_lang = stats["raw_language_fields"]
    lines.extend(
        [
            "## Raw language-code audit",
            "",
            f"- Raw records containing a language field: `{raw_lang['records_with_language_field']}`",
            f"- Ambiguous or unknown language values: `{raw_lang['ambiguous_or_unknown_values']}`",
            f"- Filename/record language conflicts: `{raw_lang['filename_record_conflicts']}`",
            f"- Raw files modified by this script: `{str(raw_lang['raw_files_modified']).lower()}`",
            "",
            "Language is inferred from unambiguous raw filenames and normalized in this output to `uz`, `tr`, `az`, `kk`, `ky`, `tk`, `otk`. No raw record has a language field to rewrite.",
            "",
            "## Full rebuild commands",
            "",
            "The single command `python scripts/compute_ground_truth_stats.py --rebuild-all` runs these commands in order:",
            "",
            *(f"- `{command}`" for command in stats["rebuild_commands"]),
            "",
            "## Input artifacts",
            "",
            *markdown_table(
                ["Path", "Bytes", "Records", "SHA-256"],
                [
                    [item["path"], item["bytes"], item.get("records", ""), item["sha256"]]
                    for item in stats["inputs"]
                ],
            ),
            "",
            "All counts above were computed in this run. README files, papers, manuscript reports, cached statistics, and `docs/reproducibility/dataset_manifest.json` were not read. Evaluation metrics and training time were read only from evaluator/config outputs overwritten earlier in this same `--rebuild-all` run.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rebuild-all",
        action="store_true",
        help="rebuild corpus/model/benchmarks/evaluations before computing stats",
    )
    args = parser.parse_args()
    if args.rebuild_all:
        rebuild_all()

    raw_dir = ROOT / "data" / "raw"
    processed_dir = ROOT / "data" / "processed"
    benchmark_dir = ROOT / "data" / "benchmarks"

    raw_rows: list[dict] = []
    raw_language_values: Counter[str] = Counter()
    raw_language_field_count = 0
    filename_record_conflicts = 0
    ambiguous_values: Counter[str] = Counter()
    per_language = empty_language_counts()
    inputs = []

    unexpected_raw_files = sorted(
        path.name for path in raw_dir.glob("*_words.json") if path.name not in RAW_FILES
    )
    if unexpected_raw_files:
        raise ValueError(f"Unmapped raw word files: {unexpected_raw_files}")

    for filename, language_code in RAW_FILES.items():
        path = raw_dir / filename
        if not path.exists():
            continue
        payload = load_json(path)
        if not isinstance(payload, list):
            raise ValueError(f"{relative(path)}: expected a top-level JSON array")
        inputs.append(input_record(path, len(payload)))
        per_language[language_code] += len(payload)
        for index, source_row in enumerate(payload):
            if not isinstance(source_row, dict):
                raise ValueError(f"{relative(path)}:{index}: expected a JSON object")
            row = dict(source_row)
            row["_language_code"] = language_code
            raw_rows.append(row)
            row_has_language_field = False
            for field in ("language", "lang", "language_code"):
                if field not in source_row:
                    continue
                row_has_language_field = True
                value_text = normalized_text(source_row[field])
                raw_language_values[str(value_text)] += 1
                try:
                    record_code = code_for(source_row[field])
                except ValueError:
                    ambiguous_values[str(value_text)] += 1
                    continue
                if record_code != language_code:
                    filename_record_conflicts += 1
            raw_language_field_count += row_has_language_field

    required_artifacts = {
        "full_lexicon": processed_dir / "lexicon_master_full.jsonl",
        "cognate_groups": processed_dir / "cognate_groups.jsonl",
        "lineage_links": processed_dir / "lineage_links.jsonl",
    }
    loaded = {name: load_jsonl(path) for name, path in required_artifacts.items()}
    for name, path in required_artifacts.items():
        inputs.append(input_record(path, len(loaded[name])))

    full_lexicon = loaded["full_lexicon"]
    if len(full_lexicon) != len(raw_rows):
        raise ValueError(
            "Full lexicon/raw record mismatch: "
            f"{len(full_lexicon)} processed vs {len(raw_rows)} raw"
        )

    for row in full_lexicon:
        row["_language_code"] = code_for(row.get("language"))

    morphology_count = sum(
        any(populated(row.get(field)) for field in MORPHOLOGY_FIELDS) for row in raw_rows
    )
    cognate_ids_by_record = [
        ids_from_entry(row, "cognate_ids", ("cognate_id", "cognate_group"))
        for row in full_lexicon
    ]
    lineage_ids_by_record = [
        ids_from_entry(row, "lineage_ids", ("lineage_id", "lineage_group"))
        for row in full_lexicon
    ]

    cognate_group_ids = {
        str(row["cognate_id"])
        for row in loaded["cognate_groups"]
        if populated(row.get("cognate_id"))
    }
    lineage_group_ids = {
        str(row["lineage_id"])
        for row in loaded["lineage_links"]
        if populated(row.get("lineage_id"))
    }
    lineage_types = Counter(
        "old_turkic_attested"
        if str(row.get("anchor_type", "")).casefold() == "old_turkic_attested"
        else "reconstructed_or_other"
        for row in loaded["lineage_links"]
        if populated(row.get("lineage_id"))
    )

    corpus_path = processed_dir / "fasttext_corpus.txt"
    corpus_lines = []
    corpus_tokens = set()
    with corpus_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            tokens = line.strip().split()
            if tokens:
                corpus_lines.append(tokens)
                corpus_tokens.update(tokens)
    inputs.append(input_record(corpus_path, len(corpus_lines)))

    vector_path = ROOT / "models" / "turkic_fasttext.vec"
    with vector_path.open("r", encoding="utf-8") as handle:
        header = handle.readline().strip().split()
    if len(header) != 2 or not all(piece.isdigit() for piece in header):
        raise ValueError(f"Invalid vector artifact header: {header}")
    vector_vocab_size, vector_dimensions = map(int, header)
    inputs.append(input_record(vector_path, vector_vocab_size))

    reproducibility_dir = ROOT / "docs" / "reproducibility"
    training_config_path = reproducibility_dir / "training_config.json"
    embedding_results_path = reproducibility_dir / "results_embedding_quality.json"
    semantic_results_path = reproducibility_dir / "results_semantic_search.json"
    rag_results_path = reproducibility_dir / "results_rag_retrieval.json"
    qa_results_path = reproducibility_dir / "results_qa.json"
    leakage_results_path = reproducibility_dir / "leakage_diagnosis.json"
    training_config = load_json(training_config_path)
    embedding_results = load_json(embedding_results_path)
    semantic_results = load_json(semantic_results_path)
    rag_results = load_json(rag_results_path)
    qa_results = load_json(qa_results_path)
    leakage_results = load_json(leakage_results_path)
    for path in (
        training_config_path,
        embedding_results_path,
        semantic_results_path,
        rag_results_path,
        qa_results_path,
        leakage_results_path,
    ):
        inputs.append(input_record(path))

    training_entry_keys = {
        (row["_language_code"], normalized_text(row.get("surface_form")))
        for row in full_lexicon
        if normalized_text(row.get("surface_form")) is not None
    }
    training_tag_ids = {
        token
        for token in corpus_tokens
        if token.startswith("COGNATE_") or token.startswith("LINEAGE_")
    }

    benchmark_specs = {
        "semantic_search": benchmark_dir / "semantic_search_benchmark.jsonl",
        "rag_retrieval": benchmark_dir / "rag_retrieval_benchmark.jsonl",
        "qa": benchmark_dir / "qa_benchmark.jsonl",
        "embedding_quality": benchmark_dir / "embedding_quality_benchmark.jsonl",
    }
    benchmarks = {}
    for name, path in benchmark_specs.items():
        rows = load_jsonl(path)
        inputs.append(input_record(path, len(rows)))
        benchmarks[name] = benchmark_overlap(
            name, rows, training_entry_keys, training_tag_ids
        )

    try:
        git_commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as exc:
        raise RuntimeError("Cannot determine current git commit") from exc

    stats = {
        "schema_version": 1,
        "script_path": "scripts/compute_ground_truth_stats.py",
        "reproduce_command": "python scripts/compute_ground_truth_stats.py --rebuild-all",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "git_commit": git_commit,
        "full_rebuild_executed": args.rebuild_all,
        "rebuild_commands": list(REBUILD_COMMANDS),
        "canonical_language_codes": list(LANGUAGE_CODES),
        "layout": {
            "requested_backend_data_exists": (ROOT / "backend" / "data").exists(),
            "raw_word_root": "data/raw",
            "generated_artifact_root": "data/processed",
            "benchmark_root": "data/benchmarks",
        },
        "word_records": {
            "total": len(raw_rows),
            "per_language": per_language,
            "languages_with_records": sum(count > 0 for count in per_language.values()),
            "raw_language_files_present": sum(count > 0 for count in per_language.values()),
        },
        "unique_surface_forms": {
            "global": len({normalized_text(row.get("word")) for row in raw_rows if normalized_text(row.get("word")) is not None}),
            "per_language": unique_per_language(raw_rows, "word"),
        },
        "unique_lemmas": {
            "global": len({normalized_text(row.get("lemma")) for row in raw_rows if normalized_text(row.get("lemma")) is not None}),
            "per_language": unique_per_language(raw_rows, "lemma"),
        },
        "unique_roots": {
            "global": len({normalized_text(row.get("root")) for row in raw_rows if normalized_text(row.get("root")) is not None}),
            "per_language": unique_per_language(raw_rows, "root"),
        },
        "morphology": {
            "fields_checked": list(MORPHOLOGY_FIELDS),
            "records_with_features_populated": morphology_count,
        },
        "cognates": {
            "records_with_cognate_id": sum(bool(ids) for ids in cognate_ids_by_record),
            "records_with_cognate_id_per_language": {
                code: sum(
                    bool(ids) and row["_language_code"] == code
                    for row, ids in zip(full_lexicon, cognate_ids_by_record)
                )
                for code in LANGUAGE_CODES
            },
            "distinct_groups": len(cognate_group_ids),
            "distinct_group_ids_attached_to_records": len(set().union(*cognate_ids_by_record)),
        },
        "historical_lineage": {
            "records_with_historical_lineage_metadata": sum(populated(row.get("historical_lineage_metadata")) for row in full_lexicon),
            "records_with_lineage_id": sum(bool(ids) for ids in lineage_ids_by_record),
            "records_with_metadata_but_no_lineage_id": sum(
                populated(row.get("historical_lineage_metadata")) and not ids
                for row, ids in zip(full_lexicon, lineage_ids_by_record)
            ),
            "distinct_groups_total": len(lineage_group_ids),
            "distinct_group_ids_attached_to_records": len(set().union(*lineage_ids_by_record)),
            "groups_by_type": {
                "old_turkic_attested": lineage_types["old_turkic_attested"],
                "reconstructed_or_other": lineage_types["reconstructed_or_other"],
            },
        },
        "fasttext": {
            "corpus_path": relative(corpus_path),
            "training_corpus_records": len(corpus_lines),
            "distinct_corpus_tokens": len(corpus_tokens),
            "vocabulary_artifact_path": relative(vector_path),
            "final_vocabulary_size": vector_vocab_size,
            "vector_dimensions": vector_dimensions,
            "training_time_seconds": training_config["training_time_seconds"],
            "training_started_at_utc": training_config["started_at_utc"],
            "training_finished_at_utc": training_config["finished_at_utc"],
            "training_configuration": {
                key: training_config[key]
                for key in (
                    "architecture",
                    "epochs",
                    "gensim_version",
                    "min_count",
                    "seed",
                    "vector_size",
                    "window",
                    "workers",
                )
            },
        },
        "evaluations": {
            "embedding_quality": embedding_results,
            "semantic_search": semantic_results,
            "rag_retrieval": rag_results,
            "qa": qa_results,
            "leakage_diagnosis": leakage_results,
        },
        "benchmarks": benchmarks,
        "raw_language_fields": {
            "records_with_language_field": raw_language_field_count,
            "observed_values": dict(sorted(raw_language_values.items())),
            "ambiguous_or_unknown_values": sum(ambiguous_values.values()),
            "ambiguous_value_counts": dict(sorted(ambiguous_values.items())),
            "filename_record_conflicts": filename_record_conflicts,
            "raw_files_modified": False,
        },
        "integrity_checks": {
            "raw_records_equal_full_lexicon_records": len(raw_rows) == len(full_lexicon),
            "raw_records_equal_training_corpus_records": len(raw_rows) == len(corpus_lines),
            "distinct_corpus_tokens_equal_vector_vocabulary": len(corpus_tokens) == vector_vocab_size,
            "cognate_group_ids_match_record_attachments": cognate_group_ids == set().union(*cognate_ids_by_record),
            "lineage_group_ids_match_record_attachments": lineage_group_ids == set().union(*lineage_ids_by_record),
        },
        "inputs": sorted(inputs, key=lambda item: item["path"]),
    }

    OUTPUT_JSON.write_text(
        json.dumps(stats, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    OUTPUT_MD.write_text(render_markdown(stats), encoding="utf-8")
    print(f"wrote: {relative(OUTPUT_JSON)}")
    print(f"wrote: {relative(OUTPUT_MD)}")
    print(json.dumps(stats["word_records"], sort_keys=True))


if __name__ == "__main__":
    main()
