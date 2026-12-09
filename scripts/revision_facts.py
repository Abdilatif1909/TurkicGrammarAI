"""Generate manuscript facts from the rebuilt v1.1.0 layers (stdlib only)."""

from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
import importlib.util
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = {
    "uzbek": "uz",
    "turkish": "tr",
    "azerbaijani": "az",
    "kazakh": "kk",
    "kyrgyz": "ky",
    "turkmen": "tk",
    "old_turkic": "otk",
}
FILES = {
    "lexicon_master_full.jsonl": ROOT / "data" / "processed" / "lexicon_master_full.jsonl",
    "cognate_groups.jsonl": ROOT / "data" / "processed" / "cognate_groups.jsonl",
    "lineage_links.jsonl": ROOT / "data" / "processed" / "lineage_links.jsonl",
    "embedding_quality_benchmark.jsonl": ROOT / "data" / "benchmarks" / "embedding_quality_benchmark.jsonl",
    "semantic_search_benchmark.jsonl": ROOT / "data" / "benchmarks" / "semantic_search_benchmark.jsonl",
    "rag_retrieval_benchmark.jsonl": ROOT / "data" / "benchmarks" / "rag_retrieval_benchmark.jsonl",
    "qa_benchmark.jsonl": ROOT / "data" / "benchmarks" / "qa_benchmark.jsonl",
}
MEANINGS = {
    "surface_form": "Normalized written form.",
    "language": "Language inferred from the raw filename.",
    "lemma": "Normalized lemma; the surface form if missing in raw input.",
    "root": "Normalized root; the surface form if missing in raw input.",
    "pos": "Part-of-speech label from the raw input.",
    "semantic_description": "Normalized raw meaning.",
    "source_metadata": "Raw provenance, IPA, frequency and inference flags.",
    "source_metadata.source": "Normalized raw source string.",
    "source_metadata.notes": "Normalized raw notes, including record ID, slot and segmentation.",
    "source_metadata.ipa": "Normalized IPA transcription from raw input.",
    "source_metadata.frequency": "Raw frequency count, or null when unavailable.",
    "source_metadata.source_file": "Raw input filename.",
    "source_metadata.lemma_inferred": "Whether normalization substituted the surface form for the lemma.",
    "source_metadata.root_inferred": "Whether normalization substituted the surface form for the root.",
    "source_metadata.is_historical": "Whether the language is old_turkic.",
    "cognate_ids": "IDs of cognate groups containing the entry.",
    "lineage_ids": "IDs of anchored lineage links containing the entry.",
    "historical_lineage_metadata": "Lineage metadata list for participants, historical marker dict for unlinked Old Turkic, otherwise null.",
    "historical_lineage_metadata.is_historical": "Historical-language marker for an unlinked Old Turkic entry.",
    "historical_lineage_metadata[].lineage_id": "Anchored lineage identifier.",
    "historical_lineage_metadata[].source_cognate_id": "Cognate group from which the lineage link was built.",
    "historical_lineage_metadata[].anchor_type": "Anchor classification.",
    "historical_lineage_metadata[].old_turkic_form": "Selected Old Turkic anchor form.",
    "historical_lineage_metadata[].old_turkic_lemma": "Selected Old Turkic anchor lemma.",
    "historical_lineage_metadata[].role": "Entry role: ancestor or descendant.",
    "historical_lineage_metadata[].lineage_form_token": "Language-specific lineage token.",
    "historical_lineage_metadata[].proto_turkic_reconstruction": "Whether this is a Proto-Turkic reconstruction; the builder sets false.",
    "cognate_id": "Identifier of the connected cognate group.",
    "member_entries": "Group members, including individual generated forms.",
    "tier": "Whether the group has tier1 edges, tier2 edges, or both.",
    "language_count": "Number of distinct member languages.",
    "member_count": "Number of member entries, including repeated surface forms.",
    "lineage_id": "Identifier of the anchored lineage link.",
    "source_cognate_id": "Identifier of the source cognate group.",
    "old_turkic_form": "Selected Old Turkic anchor surface form.",
    "old_turkic_lemma": "Lemma of the selected Old Turkic anchor.",
    "old_turkic_entries": "Old Turkic members of the cognate group.",
    "descendant_entries": "Non-Old-Turkic members of the cognate group.",
    "anchor_type": "Lineage anchor classification.",
    "lineage_form_tokens": "Map from member language to lineage-form token.",
    "pair_id": "Deterministic embedding-pair identifier.",
    "form_a": "Surface form of the first pair member.",
    "lang_a": "Language of the first pair member.",
    "form_b": "Surface form of the second pair member.",
    "lang_b": "Language of the second pair member.",
    "label": "Positive or negative pair label.",
    "source": "Benchmark construction source.",
    "group_id": "Source cognate group identifier, or null when unavailable.",
    "query_form": "Surface form selected as the query.",
    "query_lang": "Language of the query.",
    "query_lemma": "Lemma of the query entry.",
    "relevant": "Relevant entries selected by the benchmark builder.",
    "question": "Generated question text.",
    "expected_answer": "Expected answer string.",
    "answer_type": "Question template category.",
    "supporting_entries": "Entries used as evidence for the answer.",
}
MEMBER_MEANINGS = {
    "language": "Member language.",
    "surface_form": "Member surface form.",
    "lemma": "Member lemma.",
    "form": "Entry surface form.",
    "lang": "Entry language.",
    "signal": "Retrieval relevance signal: lineage or morphology.",
}


def load_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def source_function(path: Path, name: str) -> str:
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    node = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)
    result = ast.get_source_segment(text, node)
    if result is None:
        raise ValueError(f"Cannot extract {name} from {path}")
    return result


def field_types(rows: list[dict]) -> tuple[dict[str, set[str]], Counter]:
    types: dict[str, set[str]] = defaultdict(set)
    counts: Counter = Counter()

    def walk(value: object, prefix: str = "") -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                path = f"{prefix}.{key}" if prefix else key
                types[path].add(type(child).__name__)
                counts[path] += 1
                walk(child, path)
        elif isinstance(value, list):
            for child in value:
                types[prefix + "[]"].add(type(child).__name__)
                counts[prefix + "[]"] += 1
                walk(child, prefix + "[]")

    for row in rows:
        walk(row)
    return types, counts


def field_meaning(path: str) -> str:
    if path in MEANINGS:
        return MEANINGS[path]
    if path.endswith("[]") and path[:-2] in MEANINGS:
        return "List element: " + MEANINGS[path[:-2]]
    if path.startswith("lineage_form_tokens."):
        language = path.removeprefix("lineage_form_tokens.")
        if language not in LANGUAGES:
            raise ValueError(f"Unknown lineage token language: {language}")
        return f"Lineage-form token for {language}."
    for prefix in ("member_entries[].", "old_turkic_entries[].", "descendant_entries[].",
                   "relevant[].", "supporting_entries[]."):
        if path.startswith(prefix) and path[len(prefix):] in MEMBER_MEANINGS:
            return MEMBER_MEANINGS[path[len(prefix):]]
    raise ValueError(f"Missing field meaning for {path}")


def format_example(row: dict, truncate: bool) -> tuple[str, list[str]]:
    result = dict(row)
    notices = []
    if truncate:
        for field in ("relevant", "supporting_entries"):
            if field in result and len(result[field]) > 3:
                notices.append(f"`{field}`: ... (+{len(result[field]) - 3} more)")
                result[field] = result[field][:3]
    return json.dumps(result, ensure_ascii=False, sort_keys=True), notices


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--integration-commit", required=True, help="HEAD immediately after the integration commit")
    args = parser.parse_args()
    commit = subprocess.check_output(
        ["git", "rev-parse", "--verify", f"{args.integration_commit}^{{commit}}"],
        cwd=ROOT, text=True, encoding="utf-8",
    ).strip()
    rows = {name: load_jsonl(path) for name, path in FILES.items()}
    lexicon = rows["lexicon_master_full.jsonl"]
    groups = rows["cognate_groups.jsonl"]
    links = rows["lineage_links.jsonl"]
    if not all(rows.values()):
        raise ValueError("A required output file is empty")
    if set(entry["language"] for entry in lexicon) != set(LANGUAGES):
        raise ValueError("Lexicon language values do not match the documented mapping")

    by_language = Counter(entry["language"] for entry in lexicon)
    bases: Counter = Counter()
    generated: Counter = Counter()
    for entry in lexicon:
        match = re.search(r"(?:^|; )slot=([^;]+)", entry["source_metadata"]["notes"])
        if not match:
            raise ValueError(f"Missing generator slot in notes: {entry['source_metadata']['notes']!r}")
        (bases if match.group(1) == "BASE" else generated)[entry["language"]] += 1
    pair_counts = Counter((e["language"], e["surface_form"]) for e in lexicon)
    surface_languages: dict[str, set[str]] = defaultdict(set)
    for entry in lexicon:
        surface_languages[entry["surface_form"]].add(entry["language"])
    tier_counts = Counter(group["tier"] for group in groups)
    link_groups = {link["source_cognate_id"] for link in links}
    modern_only = [group for group in groups if group["language_count"] >= 3
                   and all(member["language"] != "old_turkic" for member in group["member_entries"])]
    two_without = [group for group in groups if group["language_count"] == 2
                   and group["cognate_id"] not in link_groups]
    embedding = Counter(row["label"] for row in rows["embedding_quality_benchmark.jsonl"])
    qa = Counter(row["answer_type"] for row in rows["qa_benchmark.jsonl"])
    if set(embedding) != {"positive", "negative"}:
        raise ValueError(f"Unexpected embedding labels: {set(embedding)}")

    generator_path = ROOT / "turkiclex_v110" / "scripts" / "turkiclex_gen.py"
    spec = importlib.util.spec_from_file_location("turkiclex_gen", generator_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {generator_path}")
    generator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generator)

    output = [
        "# TurkicLex-7 v1.1.0 revision facts", "",
        "Generated by `scripts/revision_facts.py` from the rebuilt repository outputs.",
        "Counts are record-based unless stated otherwise; strings are normalized by the existing pipeline.",
        "Benchmarks are generated datasets, not evaluation results. No model was trained or evaluated.", "",
        "## A. Records per language", "",
        "| Language field | Short code | Records |", "|---|---|---:|",
    ]
    for language, code in LANGUAGES.items():
        output.append(f"| {language} | {code} | {by_language[language]} |")
    output += [f"| **Total** | | **{len(lexicon)}** |", "",
               "## B. Base lexemes and generated forms", "",
               "The adapter records `slot=BASE` in notes for bases; all other slots are generated forms.",
               "Counts cover exported records, excluding any `pending` source records.", "",
               "| Language | Code | Base records | Generated records | Total |",
               "|---|---|---:|---:|---:|"]
    for language, code in LANGUAGES.items():
        output.append(f"| {language} | {code} | {bases[language]} | {generated[language]} | {by_language[language]} |")
    output += [f"| **Total** | | **{sum(bases.values())}** | **{sum(generated.values())}** | **{len(lexicon)}** |", "",
               "## C. Lexical statistics", "",
               f"- Unique surface forms: {len(surface_languages)}",
               f"- Distinct lemma values: {len({e['lemma'] for e in lexicon})}",
               f"- Distinct root values: {len({e['root'] for e in lexicon})}",
               f"- Records with `lemma_inferred`: {sum(e['source_metadata']['lemma_inferred'] for e in lexicon)}",
               f"- Records with `root_inferred`: {sum(e['source_metadata']['root_inferred'] for e in lexicon)}",
               f"- Records with either flag true: {sum(e['source_metadata']['lemma_inferred'] or e['source_metadata']['root_inferred'] for e in lexicon)}",
               f"- Surface forms shared by at least 2 languages: {sum(len(v) >= 2 for v in surface_languages.values())}",
               f"- Surface forms shared by at least 3 languages: {sum(len(v) >= 3 for v in surface_languages.values())}",
               f"- Duplicate (language, surface form) pairs: {sum(count > 1 for count in pair_counts.values())}",
               f"- Records beyond the first in those pairs: {sum(count - 1 for count in pair_counts.values() if count > 1)}",
               "- The adapter uses the lemma as a root proxy; this is not an independent root analysis.", "",
               "## D. Cognate layer", "",
               f"- Groups: {len(groups)}",
               f"- Tier1-only: {tier_counts['tier1']}; tier2-only: {tier_counts['tier2']}; both: {tier_counts['both']}",
               f"- Isolated entries (no cognate ID): {sum(not e['cognate_ids'] for e in lexicon)}", "",
               "## E. Lineage layer", "",
               f"- Old Turkic-anchored groups: {len(links)}",
               f"- Modern-only groups with at least 3 languages: {len(modern_only)}",
               f"- Two-language groups without a lineage link: {len(two_without)}",
               f"- Lineage-participating entries: {sum(bool(e['lineage_ids']) for e in lexicon)}",
               "- Modern-only groups are counted from cognate groups; they are not emitted as anchored lineage links.", "",
               "## F. Benchmark sizes", "",
               f"- Embedding positive pairs: {embedding['positive']}; negative pairs: {embedding['negative']}; total: {sum(embedding.values())}",
               f"- Semantic-search queries: {len(rows['semantic_search_benchmark.jsonl'])}",
               f"- RAG retrieval queries: {len(rows['rag_retrieval_benchmark.jsonl'])}",
               f"- QA questions: {sum(qa.values())}", ""]
    for answer_type, count in sorted(qa.items()):
        output.append(f"  - `{answer_type}`: {count}")
    output += ["", "## G. Output fields", "",
               "Types are observed Python JSON-decoding types across all records; `[]` denotes fields inside list elements.",
               "Occurrence counts for nested fields count list elements, not parent records. Meanings follow the builders."]
    for name, data in rows.items():
        output += ["", f"### `{name}`", "", "| Field | Python type(s) | Occurrences | Meaning |",
                   "|---|---|---:|---|"]
        types, counts = field_types(data)
        for path in sorted(types):
            output.append(f"| `{path}` | `{'`, `'.join(sorted(types[path]))}` | {counts[path]} | {field_meaning(path)} |")

    base = next((e for e in lexicon if e["surface_form"] in {"kitob", "kitab"}
                 and "; slot=BASE;" in e["source_metadata"]["notes"]),
                next(e for e in lexicon if "; slot=BASE;" in e["source_metadata"]["notes"]))
    group = min((g for g in groups if g["language_count"] >= 3),
                key=lambda g: (g["member_count"], g["cognate_id"]))
    link = min(links, key=lambda x: (len(x["old_turkic_entries"]) + len(x["descendant_entries"]), x["lineage_id"]))
    examples = {
        "lexicon_master_full.jsonl": base,
        "cognate_groups.jsonl": group,
        "lineage_links.jsonl": link,
        **{name: rows[name][0] for name in FILES if "benchmark" in name},
    }
    output += ["", "## H. Real records", "",
               "JSON is reproduced from the outputs. Benchmark `relevant` and `supporting_entries` lists are truncated only where indicated; the marker is outside the JSON."]
    for name, example in examples.items():
        value, notices = format_example(example, "benchmark" in name)
        output += ["", f"### `{name}`", "", "```json", value, "```"]
        output.extend(notices)

    output += ["", "## I. Exact source and notes values", "",
               "Each JSON line gives the exact decoded string value and its record count; JSON escaping preserves embedded characters."]
    for key in ("source", "notes"):
        counts = Counter(entry["source_metadata"][key] for entry in lexicon)
        output += ["", f"### `source_metadata.{key}`", "",
                   f"Distinct values: {len(counts)}; records: {sum(counts.values())}.", "", "```jsonl"]
        for value, count in sorted(counts.items(), key=lambda item: (item[0] is not None, item[0] or "")):
            output.append(json.dumps({"value": value, "count": count}, ensure_ascii=False))
        output.append("```")

    frequency_path = ROOT / "turkiclex_v110" / "scripts" / "annotate_frequency.py"
    ipa_path = ROOT / "turkiclex_v110" / "scripts" / "turkiclex_ipa.py"
    frequencies = Counter(type(e["source_metadata"]["frequency"]).__name__ for e in lexicon)
    frequency_sources = json.loads(
        (ROOT / "turkiclex_v110" / "data" / "frequency_sources.json").read_text(encoding="utf-8")
    )
    frequency_summary = (
        "All observed values are null, not zero; no synthetic frequency values were exported."
        if set(frequencies) == {"NoneType"}
        else "Observed values include corpus counts; null indicates an unavailable count."
    )
    output += ["", "## J. Frequency and IPA", "",
               f"- Observed frequency Python types and record counts: `{dict(sorted(frequencies.items()))}`.",
               f"- {frequency_summary}",
               "- When word lists exist, `annotate_frequency.py` counts normalized surface-form occurrences from Leipzig `*-words.txt` files; unattested forms get zero. Old Turkic has no such supplied corpus.",
               "- Corpus provenance and missing-corpus reasons are in `turkiclex_v110/data/frequency_sources.json`.",
               f"- Recorded corpus metadata: `{json.dumps(frequency_sources, ensure_ascii=False, sort_keys=True)}`.",
               "- IPA is generated from orthography by language-specific grapheme tables and context rules, not a measured phonetic transcription. Uzbek generated-form segmentation prevents cross-morpheme `ng` being treated as a digraph; Old Turkic is a conventional transliteration rendering.",
               "- `build_dataset.py` calls `ipa(lang, e[\"form\"])` for bases and `ipa(lang, form, seg)` for generated forms.",
               "", "### Frequency code (`annotate_frequency.py`)", "", "```python",
               source_function(frequency_path, "norm"), "", source_function(frequency_path, "load_counts"), "",
               source_function(frequency_path, "main"), "```",
               "", "### IPA code (`turkiclex_ipa.py`; grapheme tables are in the same file)", "", "```python",
               source_function(ipa_path, "_cyr"), "", source_function(ipa_path, "ipa"), "```",
               "", "## K. Generator rules", "",
               "- `turkiclex_v110/scripts/turkiclex_gen.py`, function `generate(lang, lemma, pos, slot)`, dispatches to per-language morphology engines; suffix slots and meanings below are taken from `INVENTORY` and `SLOT_GLOSS`.",
               "- The average is generated records divided by exported base records per language; it includes bases with no generated forms. Generation skips inapplicable or unchanged forms.", "",
               "| Language | Code | Generated / base | Mean generated forms per base |", "|---|---|---:|---:|"]
    for language, code in LANGUAGES.items():
        average = f"{generated[language] / bases[language]:.3f}" if bases[language] else "NOT AVAILABLE (no exported bases)"
        output.append(f"| {language} | {code} | {generated[language]} / {bases[language]} | {average} |")
    for language, code in LANGUAGES.items():
        output += ["", f"### {language} (`{code}`)"]
        for pos, slots in generator.INVENTORY[code].items():
            description = "; ".join(f"`{slot}`: {generator.SLOT_GLOSS[slot]}" for slot in slots) or "none"
            output.append(f"- {pos}: {description}.")
    output += ["", "### Generator dispatch code", "", "```python", source_function(generator_path, "generate"), "```",
               "", "## L. Old Turkic language literal and mapping", "",
               "- `backend/data_pipeline/loader.py::detect_language` strips `_words.json` from the raw filename; thus `old_turkic_words.json` becomes `old_turkic` in the main pipeline.",
               "- `backend/lineage/build_lineage.py` sets `OLD_TURKIC = \"old_turkic\"`. `backend/evaluation/build_embedding_benchmark.py` and `build_semantic_search_benchmark.py` compare to the same literal; RAG and QA consume the lineage fields produced upstream.",
               "- `turkiclex_v110/scripts/run_pipeline_v110.py` is a separate adapter that maps full names to short codes and temporarily changes the lineage literal to `otk`; the main rebuild does not use this adapter.", "",
               "| Main pipeline language | Bundle code |", "|---|---|"]
    output.extend(f"| {language} | {code} |" for language, code in LANGUAGES.items())
    output += ["", "## M. Integration commit", "",
               f"- `git rev-parse HEAD` immediately after the integration commit: `{commit}`.",
               "- The facts and rebuilt outputs are committed separately; their commit necessarily has a different HEAD.", ""]
    target = ROOT / "docs" / "revision_facts_v110.md"
    target.write_text("\n".join(output), encoding="utf-8", newline="\n")
    print(f"Wrote {target} ({target.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
