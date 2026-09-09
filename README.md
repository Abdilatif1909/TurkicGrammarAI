# TurkicGrammarAI

TurkicGrammarAI is a reproducible lexical pipeline for building cognate-aware FastText embeddings, Old Turkic-attested lineage links, retrieval benchmarks, and template-based QA evaluations for Turkic language resources.

<<<<<<< HEAD
The current dataset contains **7,844 lexical records across 7 language files**: Azerbaijani, Kazakh, Kyrgyz, Old Turkic, Turkish, Turkmen, and Uzbek.
=======
The current dataset contains **7,844 lexical records across exactly 7 languages**: Azerbaijani, Kazakh, Kyrgyz, Old Turkic, Turkish, Turkmen, and Uzbek.

## Current Dataset Statistics

These values are generated directly from the current artifacts by `python scripts/compute_ground_truth_stats.py`. See [GROUND_TRUTH_STATS.md](GROUND_TRUTH_STATS.md) for input hashes, definitions, and per-benchmark leakage checks.

| Language code | Records | Unique surface forms | Unique lemmas | Unique roots |
|---|---:|---:|---:|---:|
| `uz` | 1741 | 1741 | 98 | 98 |
| `tr` | 909 | 909 | 95 | 95 |
| `az` | 937 | 937 | 97 | 97 |
| `kk` | 1294 | 1294 | 96 | 96 |
| `ky` | 1375 | 1375 | 95 | 95 |
| `tk` | 869 | 869 | 96 | 96 |
| `otk` | 719 | 719 | 72 | 72 |

| Metric | Count |
|---|---:|
| Total word records | 7844 |
| Languages with records | 7 |
| Unique surface forms (global) | 7193 |
| Unique lemmas (global) | 520 |
| Unique roots (global) | 520 |
| Records with explicit morphology features populated | 0 |
| Records with a cognate ID/group | 5374 |
| Distinct cognate groups | 147 |
| Records with historical lineage metadata | 2552 |
| Records with a lineage ID | 2238 |
| Distinct lineage groups | 43 |
| Old-Turkic-attested lineage groups | 43 |
| Reconstructed/other lineage groups | 0 |
| FastText training corpus records | 7844 |
| FastText final vocabulary size | 7394 |
| Semantic-search queries | 147 |
| RAG-retrieval queries | 43 |
| QA questions | 197 |
| Embedding-quality pairs | 205894 |
>>>>>>> 12be1a4 (Audit seven-language dataset and rebuild evaluations)

## Installation

Python 3.10 or a compatible newer Python 3 release is recommended.

```bash
pip install -r requirements.txt
```

Run every command below from the repository root.

## Rebuild the pipeline from scratch

The order matters because every stage consumes artifacts produced by the preceding stage.

1. Normalize the raw lexical files and generate the dataset manifest.

   ```bash
   python backend/data_pipeline/build_lexicon.py
   ```

2. Build deterministic cross-language cognate groups.

   ```bash
   python backend/cognate/build_cognates.py
   ```

3. Build Old Turkic-attested lineage links.

   ```bash
   python backend/lineage/build_lineage.py
   ```

4. Build the tagged FastText training corpus.

   ```bash
   python backend/embeddings/build_corpus.py
   ```

5. Train the tagged FastText model and export its vectors.

   ```bash
   python backend/embeddings/train_fasttext.py
   ```

6. Generate all four benchmarks, then refresh their generation-rules document.

   ```bash
   python backend/evaluation/build_embedding_benchmark.py
   python backend/evaluation/build_semantic_search_benchmark.py
   python backend/evaluation/build_rag_benchmark.py
   python backend/evaluation/build_qa_benchmark.py
   python backend/evaluation/write_benchmark_rules.py
   ```

7. Run every evaluator, followed by the leakage diagnostic. The RAG and QA evaluators emit separate oracle and embedding-based results; the diagnostic also trains and evaluates the Surface+POS no-tag comparison model.

   ```bash
   python backend/evaluation/eval_embedding_quality.py
   python backend/evaluation/eval_semantic_search.py
   python backend/evaluation/eval_rag_retrieval.py
   python backend/evaluation/eval_qa.py
   python backend/evaluation/diagnose_leakage.py
   ```

8. Build the consolidated results tables.

   ```bash
   python backend/evaluation/build_results_tables.py
   ```

## Main results

These are selected headline values. See the complete [results tables](docs/reproducibility/results_tables.md) and the [reproducibility package guide](docs/reproducibility/README.md) for definitions, confidence intervals, and limitations.

| Evaluation | Result |
|---|---:|
| Embedding positive/negative similarity margin | 0.243150 |
| Semantic search Recall@1 / Recall@5 / Recall@10 | 87.07% / 91.16% / 92.52% |
| RAG embedding-only cross-language Recall@1 / Recall@5 / Recall@10 | 60.47% / 88.37% / 93.02% |
| RAG embedding-only cross-language MRR | 0.721705 |
| QA embedding-only answer accuracy | 30.00% |
| QA embedding-only source accuracy | 94.21% |

Oracle RAG and template QA both score 100%, but these values are pipeline-consistency checks and must not be presented as model generalization results.

## Methodological notes

### Old Turkic-attested lineage, not Proto-Turkic

The historical layer links cognate groups containing an attested Old Turkic member to modern-language members. It does **not** reconstruct Proto-Turkic and must be described as **Old Turkic-attested lineage**.

### Oracle versus embedding-based evaluation

Oracle/metadata modes directly reuse metadata-derived relationships and verify internal data and template consistency. Embedding-only modes retrieve vector neighbors and are the relevant model-performance measurements. The stricter RAG result excludes same-language morphological matches. See the [leakage diagnosis](docs/reproducibility/leakage_diagnosis.md) for the tagged-versus-no-tag comparison.

### Current scale

<<<<<<< HEAD
The project currently covers 7,844 records and 7 language files, including Old Turkic as the historical source. RAG evaluation has 43 Old Turkic-attested queries and QA has 197 generated template questions, of which 190 can be evaluated in embedding-only mode.
=======
The project currently covers 7,844 records and exactly 7 languages, including Old Turkic as the historical source. RAG evaluation has 43 Old Turkic-attested queries and QA has 197 generated template questions, of which 190 can be evaluated in embedding-only mode.
>>>>>>> 12be1a4 (Audit seven-language dataset and rebuild evaluations)

## License

This project is released under the [MIT License](LICENSE). Copyright (c) 2026 TurkicGrammarAI Contributors.
