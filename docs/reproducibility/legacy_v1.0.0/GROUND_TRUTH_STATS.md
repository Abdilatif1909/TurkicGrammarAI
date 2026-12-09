# Ground Truth Statistics

- Script: `scripts/compute_ground_truth_stats.py`
- Reproduce: `python scripts/compute_ground_truth_stats.py --rebuild-all`
- Generated at (UTC): `2026-09-09T05:23:40.388574+00:00`
- Git commit: `d2e2eade07822b1169c21749cd1588913f26cca6`
- Full rebuild executed in this run: `true`

## Canonical input layout

- Requested `backend/data/` exists: `false`
- Actual raw-word root: `data/raw`
- Actual generated-artifact root: `data/processed`
- Actual benchmark root: `data/benchmarks`
- Raw language files present: `7`

## Word records

| Language code | Records | Unique surface forms | Unique lemmas | Unique roots |
|---|---|---|---|---|
| uz | 1741 | 1741 | 98 | 98 |
| tr | 909 | 909 | 95 | 95 |
| az | 937 | 937 | 97 | 97 |
| kk | 1294 | 1294 | 96 | 96 |
| ky | 1375 | 1375 | 95 | 95 |
| tk | 869 | 869 | 96 | 96 |
| otk | 719 | 719 | 72 | 72 |

| Metric | Count |
|---|---|
| Total word records | 7844 |
| Languages with records | 7 |
| Unique surface forms (global) | 7193 |
| Unique lemmas (global) | 520 |
| Unique roots (global) | 520 |
| Records with explicit morphology features populated | 0 |

Explicit morphology fields checked: `morphology, morphological_features, morph_features, features`.

## Cognates and historical lineage

| Metric | Count |
|---|---|
| Records with non-null cognate ID/group | 5374 |
| Distinct cognate groups | 147 |
| Records with historical_lineage_metadata populated | 2552 |
| Records with a lineage ID | 2238 |
| Distinct lineage groups | 43 |
| Old-Turkic-attested lineage groups | 43 |
| Reconstructed/other lineage groups | 0 |

## FastText artifacts

| Metric | Count |
|---|---|
| Non-empty corpus records fed to training | 7844 |
| Distinct whitespace-delimited corpus tokens | 7394 |
| Final vocabulary size from vector artifact header | 7394 |
| Vector dimensions from vector artifact header | 300 |

Corpus artifact: `data/processed/fasttext_corpus.txt`. Vocabulary artifact: `models/turkic_fasttext.vec`.
Training time (seconds): `6.994377699971665`.

## Evaluation metrics

| Evaluation | Metric | Value | Hits | N |
|---|---|---|---|---|
| embedding_quality | mean_positive_similarity | 0.9013599694306105 |  | 102947 |
| embedding_quality | mean_negative_similarity | 0.6582103058594037 |  | 102947 |
| embedding_quality | separation_margin | 0.24314966357120682 |  | 205894 |
| embedding_quality | top_10_accuracy | 0.10158625312053775 | 10458 | 102947 |
| embedding_quality | top_1_accuracy | 0.009082343341719526 | 935 | 102947 |
| embedding_quality | top_5_accuracy | 0.04578083868398302 | 4713 | 102947 |
| semantic_search | recall_at_1 | 0.8707482993197279 | 128 | 147 |
| semantic_search | recall_at_10 | 0.9251700680272109 | 136 | 147 |
| semantic_search | recall_at_5 | 0.9115646258503401 | 134 | 147 |
| rag_retrieval_cross_language | mrr | 0.7217054263565891 |  | 43 |
| rag_retrieval_cross_language | recall_at_1 | 0.6046511627906976 | 26 | 43 |
| rag_retrieval_cross_language | recall_at_10 | 0.9302325581395349 | 40 | 43 |
| rag_retrieval_cross_language | recall_at_5 | 0.8837209302325582 | 38 | 43 |
| qa_embedding_only | answer_accuracy | 0.3 | 57 | 190 |
| qa_embedding_only | source_accuracy | 0.9421052631578948 | 179 | 190 |

## Evaluation benchmarks and leakage risk

| Benchmark | Unit | Count | Same source metadata | Leakage risk |
|---|---|---|---|---|
| semantic_search | queries | 147 | true | high |
| rag_retrieval | queries | 43 | true | high |
| qa | questions | 197 | true | high |
| embedding_quality | pairs | 205894 | true | high |

### semantic_search

- Reason: Relevance is defined by cognate group IDs that also appear as FastText training tokens, and query/relevant forms come from the training lexicon.
- Mitigation observed: The exact query item is excluded from its relevant list and cross-language targets exist; there is no independent held-out source or metadata split.
- Rows with a metadata ID also present as a training tag: `147` of `147`.
- Primary items present in the training lexicon: `147` of `147`.
- Secondary/supporting items present in the training lexicon: `5227` of `5227`.

### rag_retrieval

- Reason: Relevance is built from cognate/lineage metadata whose IDs also appear as FastText training tokens, and all forms come from the training lexicon.
- Mitigation observed: The benchmark carries cross-language relevant items and the evaluator has a cross-language mode; there is no independent held-out source or metadata split.
- Rows with a metadata ID also present as a training tag: `43` of `43`.
- Primary items present in the training lexicon: `43` of `43`.
- Secondary/supporting items present in the training lexicon: `2198` of `2198`.

### qa

- Reason: Expected answers and supporting entries are derived from the same cognate, lineage, and lexicon metadata used to construct the training corpus.
- Mitigation observed: Multiple question templates are present; there is no independent held-out source or metadata split, and oracle lookup is a consistency check only.
- Rows with a metadata ID also present as a training tag: `196` of `197`.
- Primary items present in the training lexicon: `0` of `0`.
- Secondary/supporting items present in the training lexicon: `7619` of `7619`.

### embedding_quality

- Reason: Positive labels use cognate/lineage group IDs that also appear as FastText training tokens; pair endpoints come from the training lexicon.
- Mitigation observed: Pairs are cross-language and include random negative controls; there is no independent held-out source or metadata split.
- Rows with a metadata ID also present as a training tag: `102947` of `205894`.
- Primary items present in the training lexicon: `205894` of `205894`.
- Secondary/supporting items present in the training lexicon: `205894` of `205894`.

## Raw language-code audit

- Raw records containing a language field: `0`
- Ambiguous or unknown language values: `0`
- Filename/record language conflicts: `0`
- Raw files modified by this script: `false`

Language is inferred from unambiguous raw filenames and normalized in this output to `uz`, `tr`, `az`, `kk`, `ky`, `tk`, `otk`. No raw record has a language field to rewrite.

## Full rebuild commands

The single command `python scripts/compute_ground_truth_stats.py --rebuild-all` runs these commands in order:

- `python backend/data_pipeline/build_lexicon.py`
- `python backend/cognate/build_cognates.py`
- `python backend/lineage/build_lineage.py`
- `python backend/embeddings/build_corpus.py`
- `python backend/embeddings/train_fasttext.py`
- `python backend/evaluation/build_embedding_benchmark.py`
- `python backend/evaluation/build_semantic_search_benchmark.py`
- `python backend/evaluation/build_rag_benchmark.py`
- `python backend/evaluation/build_qa_benchmark.py`
- `python backend/evaluation/write_benchmark_rules.py`
- `python backend/evaluation/eval_embedding_quality.py`
- `python backend/evaluation/eval_semantic_search.py`
- `python backend/evaluation/eval_rag_retrieval.py`
- `python backend/evaluation/eval_qa.py`
- `python backend/evaluation/diagnose_leakage.py`
- `python backend/evaluation/build_results_tables.py`

## Input artifacts

| Path | Bytes | Records | SHA-256 |
|---|---|---|---|
| data/benchmarks/embedding_quality_benchmark.jsonl | 36947008 | 205894 | 22e758e01ca608e762c14690115659245e9710ad022deaedf7891baa208160d2 |
| data/benchmarks/qa_benchmark.jsonl | 507012 | 197 | 2d069a9b0c1dda0c9ac8ccb8f8824e41ebb5157e528dc34307ff70f2360f366d |
| data/benchmarks/rag_retrieval_benchmark.jsonl | 185355 | 43 | ded6c916dca7a7fb09b2022eaa6b4400ef97c355c906b02cdff04ef3d10a5d04 |
| data/benchmarks/semantic_search_benchmark.jsonl | 338837 | 147 | eca2926948720b45daad1478877d2f36a5a725ac167bedb8a61fb2bd4cde3bc6 |
| data/processed/cognate_groups.jsonl | 411084 | 147 | 0727c3b8f2070755aa3dc796af376834595f825962065d7aa9450cfb07e5f303 |
| data/processed/fasttext_corpus.txt | 390743 | 7844 | b456feaffd73e5e4379e69cb99198bffbacd1c6e6e4e83e2b0f9881655dcf4f2 |
| data/processed/lexicon_master_full.jsonl | 5116983 | 7844 | 6fbae7db37470cbe32fc5a3ff72b4514ebfeff027e8ada8e16085a2c948a7290 |
| data/processed/lineage_links.jsonl | 176344 | 43 | f7e206617646dd16ea14f303548c7411d9236b3bdb32160becb00f6f72fa864d |
| data/raw/azerbaijani_words.json | 332470 | 937 | 71ca1e451d270f7427a8e1919a09e10e67f1b1594e93aec967c613d58589088e |
| data/raw/kazakh_words.json | 471698 | 1294 | 1b7733e040a300b11b53be040cc5335217393555a1ac31dce2bddcf9f3b8d400 |
| data/raw/kyrgyz_words.json | 503256 | 1375 | 5fe7c81d3c757dc59b321254c5b37145015797f38dac8b629eb21c824be45e75 |
| data/raw/old_turkic_words.json | 269105 | 719 | b0ce6230849d50bff091da41f9a86559e0e33714d89ed00df20928ca043877a1 |
| data/raw/turkish_words.json | 317425 | 909 | a72c99ea9e69057407a8314b8eb50543c1e225b0d71a2c7cb02d7747683a69bf |
| data/raw/turkmen_words.json | 303505 | 869 | d76a65532f3a46bcfee607f94a1c5d0ac6d4731b16048692addb0dca6964b0ef |
| data/raw/uzbek_words.json | 612358 | 1741 | eef4c54553fe169d6cda913d20471464e263e2d6305c6bf2b451ec282c11ae90 |
| docs/reproducibility/leakage_diagnosis.json | 8946 |  | bb4392be20a84916b44a67e9170886b1171690cbdda0586342e9ba8f9a6000d8 |
| docs/reproducibility/results_embedding_quality.json | 1276 |  | c7845393e04ff6492fd0a96a34a6ed0554e8a575b593cb1b90dd1b510bb5d6ab |
| docs/reproducibility/results_qa.json | 2603 |  | ea79cda3fd6edc40206130dba47166d440d2b4d95509541f8fd37ea76d34d536 |
| docs/reproducibility/results_rag_retrieval.json | 3071 |  | c484c761f4efbbb28ccebaa30fe33819f4e952e4ea3176aa9812e3b535921222 |
| docs/reproducibility/results_semantic_search.json | 864 |  | ba60c87caf43c2ca0d9f8778767608fabcd2079678fe6671bca7ce048509e552 |
| docs/reproducibility/training_config.json | 548 |  | 1fd5d733974f0eddfd2158349606eb4fe9421f7f9655bf28497fcaadd0f4a964 |
| models/turkic_fasttext.vec | 26051367 | 7394 | b19b4f8649d87c3c87cf27286043fad59dc6900c480efa302ad61cb3440f19e4 |

All counts above were computed in this run. README files, papers, manuscript reports, cached statistics, and `docs/reproducibility/dataset_manifest.json` were not read. Evaluation metrics and training time were read only from evaluator/config outputs overwritten earlier in this same `--rebuild-all` run.
