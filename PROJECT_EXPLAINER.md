# TurkicLex-7 v1.1.0: Project Explainer

The dataset covers six modern Turkic languages and Old Turkic. Dictionary-verified base lexemes were expanded with the documented rule-based generator; the returned review sheets and dictionary references are in [docs/verification/](docs/verification/). Counts, field definitions, examples, and provenance are in [docs/revision_facts_v110.md](docs/revision_facts_v110.md).

The raw files under `data/raw/` are normalized into a common lexicon. Cognate candidates are deterministic connected groups based on surface forms and lemmas. Lineage links anchor qualifying groups in an attested Old Turkic entry; they do not reconstruct Proto-Turkic or establish historical descent.

The corpus builder creates tagged lines for potential FastText training. The four benchmarks are generated from the same lexicon and metadata: their relationships are not independent held-out evidence. No model was trained or evaluated for the v1.1.0 Data in Brief article. Earlier training and evaluation outputs are in [the v1.0.0 archive](docs/reproducibility/legacy_v1.0.0/) and do not describe the current dataset.

The release fields include rule-based broad IPA, null frequency when corpus counts are unavailable, and a root field that uses the lemma as a proxy. The [repository README](README.md) provides the data and benchmark rebuild commands.
