# Uyghur Removal Report

Date: 2026-09-09

## Outcome

The active dataset scope is exactly seven languages: Uzbek (`uz`), Turkish (`tr`), Azerbaijani (`az`), Kazakh (`kk`), Kyrgyz (`ky`), Turkmen (`tk`), and Old Turkic (`otk`).

No Uyghur source or derived file existed under the requested `backend/data/` path (which does not exist in this checkout), the actual active `data/` tree, or elsewhere in the repository. Therefore no data file could or needed to be moved. `data/_archive_excluded/ug/README.md` records the exclusion and reserves a non-active location for any historical file recovered later.

The existing MIT `LICENSE` was retained unchanged, as confirmed by the repository owner.

## Rebuild

The complete rebuild and statistics command was:

```text
python scripts/compute_ground_truth_stats.py --rebuild-all
```

It rebuilt the normalized lexicon, cognate groups, Old-Turkic-attested lineage links, tagged corpus, FastText model, all four benchmarks, all main evaluations, the no-tag leakage diagnostic, consolidated result tables, and both ground-truth files. The exact stage commands, input hashes, training time, counts, and metrics are in `GROUND_TRUTH_STATS.md` and `GROUND_TRUTH_STATS.json`.

## Files with repository-content changes

- `README.md`
- `CONTRADICTIONS.md`
- `GROUND_TRUTH_STATS.json`
- `GROUND_TRUTH_STATS.md`
- `PROJECT_EXPLAINER.md`
- `UYGHUR_REMOVAL_REPORT.md`
- `scripts/compute_ground_truth_stats.py`
- `backend/data_pipeline/loader.py`
- `data/_archive_excluded/ug/README.md`
- `docs/data_audit.md`
- `docs/reproducibility/README.md`
- `docs/reproducibility/raw_data_strategy.md`
- `docs/reproducibility/training_config.json`
- `docs/reproducibility/results_embedding_quality.json`
- `docs/reproducibility/results_semantic_search.json`
- `docs/reproducibility/results_rag_retrieval.json`
- `docs/reproducibility/results_qa.json`
- `docs/reproducibility/leakage_diagnosis.json`
- `docs/reproducibility/leakage_diagnosis.md`
- `docs/reproducibility/results_tables.md`

## Regenerated but byte-identical to the tracked revision

- `data/processed/lexicon_master.jsonl`
- `data/processed/lexicon_master_with_cognates.jsonl`
- `data/processed/lexicon_master_full.jsonl`
- `data/processed/cognate_groups.jsonl`
- `data/processed/lineage_links.jsonl`
- `data/processed/fasttext_corpus.txt`
- `data/processed/fasttext_surface_pos_corpus.txt`
- `data/benchmarks/embedding_quality_benchmark.jsonl`
- `data/benchmarks/semantic_search_benchmark.jsonl`
- `data/benchmarks/rag_retrieval_benchmark.jsonl`
- `data/benchmarks/qa_benchmark.jsonl`
- `docs/reproducibility/dataset_manifest.json`
- `docs/reproducibility/cognate_stats.md`
- `docs/reproducibility/lineage_stats.md`
- `docs/reproducibility/corpus_format.md`
- `docs/reproducibility/benchmark_generation_rules.md`

## Locally regenerated model artifacts

These files changed locally but remain excluded by `.gitignore`:

- `models/turkic_fasttext.model`
- `models/turkic_fasttext.model.wv.vectors_ngrams.npy`
- `models/turkic_fasttext.vec`
- `models/turkic_fasttext_surface_pos.model`
- `models/turkic_fasttext_surface_pos.model.wv.vectors_ngrams.npy`
- `models/turkic_fasttext_surface_pos.vec`

## Requested manuscript/report scopes

No `*_REPORT.md` files (before this report), `paper_package/tables/`, `paper_package/figures/`, or `paper_draft/` files exist in this checkout, so there were no manuscript files to update.
