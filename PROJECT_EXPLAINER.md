# TurkicGrammarAI: Plain-Language Project Explainer

## 1. What data exists today

The repository has seven raw JSON word files under `data/raw/`, not the requested `backend/data/` layout. The dataset scope is exactly Uzbek (`uz`), Turkish (`tr`), Azerbaijani (`az`), Kazakh (`kk`), Kyrgyz (`ky`), Turkmen (`tk`), and Old Turkic (`otk`). Each file is a JSON list of flat word records with a surface word, lemma, root, part of speech, pronunciation-like text, English meaning, frequency-like value, source description, and notes. The exact current totals, per-language counts, unique forms, input hashes, and artifact sizes are in [`GROUND_TRUTH_STATS.md`](GROUND_TRUTH_STATS.md). Derived JSONL files are under `data/processed/`; benchmarks are under `data/benchmarks/`; a local trained vector export is under `models/`. The model files are git-ignored, while the raw data, processed data, corpus, and benchmark files are tracked.

## 2. What the pipeline does

### Morphology and normalization

The first stage reads every `data/raw/*_words.json` file, derives the language from the filename, applies Unicode NFC and whitespace cleanup, renames `word` to `surface_form` and `meaning` to `semantic_description`, and preserves source details as metadata. If a future record lacks a lemma or root, the code falls back to its surface form. In the current data all records already have lemma, root, and part-of-speech values. There is no explicit morphology feature object in any raw record; later code calls same-lemma word variants “morphology,” but it does not run a morphological analyzer.

### Cognates

The cognate stage compares surface forms and lemmas across languages. It case-folds and transliterates selected characters, then connects entries when cleaned strings match or are within a tightly limited edit distance, with matching part of speech and a shared non-generic English gloss for near matches. Connected entries spanning at least two languages become a cognate group. These are deterministic, automatically generated candidate groups, not expert-verified historical cognate judgments.

### Historical lineage

The lineage stage takes a cognate group only when it contains both an Old Turkic record and at least one modern-language record. It chooses an Old Turkic member as the anchor and labels the other members descendants. This produces Old-Turkic-attested continuity links. It does not reconstruct Proto-Turkic, establish dates, or prove descent. The ground-truth audit finds no reconstructed/other lineage groups.

### Embedding corpus construction

The corpus builder writes one line per processed lexical record. A line contains the surface form, a language tag, the lemma when different from the surface form, any cognate and lineage IDs, and a part-of-speech tag. Those artificial group tags deliberately put related records into similar training contexts. The corpus size and its exact hash are recorded in the ground-truth file.

### FastText training

The trainer uses Gensim FastText in skip-gram mode with 300-dimensional vectors, window 5, minimum count 1, 20 epochs, and seed 42. It saves a model and a word2vec-format vector file. The ground-truth script does not trust the old training report: it counts the non-empty corpus lines and reads the vocabulary and dimension values from the current vector artifact itself.

### Semantic search

Semantic search asks the vectors for nearest neighboring surface forms. Its benchmark selects one query from every generated cognate group and treats the remaining group members as relevant. Recall at several cutoffs is calculated. This checks whether the trained geometry recovers relationships generated earlier by the same pipeline; it is not an external semantic-search test.

### RAG retrieval

The component called RAG evaluates retrieval only. For each Old-Turkic-attested lineage group it chooses one modern form as a query. Relevant items combine members of that lineage with same-language, same-lemma variants. An oracle mode accepts the metadata answer set directly, while embedding modes rank vector neighbors; one mode removes same-language relevant items. There is no document collection, generative language model, citation generator, or end-user RAG application in this repository.

### QA

QA questions are generated from fixed templates: shared-cognate languages, lemma lookup, and modern languages linked to an Old Turkic form. The simple engine recognizes those templates with regular expressions. Oracle mode looks answers up in the same lexicon/group files. Embedding mode uses the ten nearest forms to infer language lists and skips exact lemma questions. This is closed-template database/retrieval QA, not open-ended question answering.

## 3. What is validated and what is not

Validated or mechanically checked now:

- The ground-truth script re-reads every current raw record and required derived artifact, records SHA-256 hashes, and checks raw, processed, and corpus record counts agree.
- Every current cognate and lineage ID attached to a record matches a group artifact.
- The distinct corpus-token count agrees with the vector artifact’s vocabulary header.
- Benchmark sizes and their overlap with the training lexicon/tags are counted directly.
- Pipeline outputs are deterministic where the code uses fixed rules; random embedding negatives use seed 42.
- The seven-language corpus, FastText model, four benchmarks, all evaluators, and the no-tag leakage diagnostic were rebuilt in one recorded command for this audit.

Heuristic, synthetic, or not independently validated:

- Raw lists describe themselves as curated expansions, but the repository does not provide source citations, collection scripts, annotator protocol, or an external license for the underlying lexical content.
- Many inflected/derived records, meanings, frequency-like scores, pronunciations, cognate groups, lineage links, benchmarks, and QA questions are generated or rule-based.
- No explicit morphology features are present, and no linguistic morphology analysis has been validated.
- Cognate and lineage assignments have no published expert annotation or inter-annotator agreement.
- Old Turkic links are attestation-based heuristics, not Proto-Turkic reconstructions or demonstrated family trees.
- There is no independent held-out corpus, external benchmark, human QA study, or generalization test.
- No automated test suite is present. The evaluation scripts ran successfully, but this is pipeline execution rather than unit/integration test coverage.
- FastText uses 12 workers in the recorded run, so setting seed 42 does not guarantee bit-for-bit identical vectors or metrics across retraining runs.

## 4. Benchmark leakage risk

All four benchmarks have high same-source leakage risk, quantified per file in the ground-truth audit. Embedding-quality positives use the same cognate/lineage IDs placed into training lines; cross-language pairs and random negatives help comparison but do not create an independent split. Semantic-search relevance comes from those same cognate groups; excluding the exact query and including cross-language targets does not remove group-label leakage. RAG uses the same lineage/cognate metadata and training entries; its cross-language evaluation mode removes an easy same-language route but not shared-source leakage. QA expected answers and supporting records come from the training metadata; multiple templates and an embedding-only path do not make the answer source independent. Oracle RAG and QA are consistency checks, not model-generalization evidence.

## 5. License and availability status

The owner confirmed the existing MIT `LICENSE`, and README declares MIT; the license file did not need modification. Code, raw JSON, processed JSONL, the training corpus, and benchmarks are tracked in git. Trained model artifacts are ignored, so another clone must rebuild them and cannot verify the current vector hash unless the exact model is separately published. Before paper submission, the project still needs documented provenance and reuse rights for every lexical source, a stable public repository/release identifier, a published model artifact or documented rebuild guarantee, and an external or properly held-out evaluation plan.
