# TurkicLex-7 v1.1.0 Data Audit

The active raw inputs are the seven `*_words.json` files in `data/raw/`, exported from `turkiclex_v110/pipeline_input/`. The loader derives the full language name from each filename. The current counts and complete output-field descriptions are computed in [revision_facts_v110.md](revision_facts_v110.md).

| Language | Code | Records | Base records | Generated records |
|---|---|---:|---:|---:|
| Uzbek | uz | 1,173 | 98 | 1,075 |
| Turkish | tr | 1,117 | 95 | 1,022 |
| Azerbaijani | az | 1,156 | 97 | 1,059 |
| Kazakh | kk | 1,048 | 96 | 952 |
| Kyrgyz | ky | 1,048 | 96 | 952 |
| Turkmen | tk | 995 | 96 | 899 |
| Old Turkic | otk | 480 | 72 | 408 |
| **Total** | | **7,017** | **650** | **6,367** |

The v1.1.0 adapter records the generator slot and segmentation in `notes`, uses the lemma as a root proxy, and preserves rule-based IPA. Frequency is null because corpus word lists were not supplied. No lemma or root fallback was needed in the current export.

After normalization, 385 distinct `(language, surface_form)` pairs occur more than once. Most represent different slots; the Kyrgyz base form `жай` also occurs as two different base lexemes. The records are retained, not deduplicated.

The base-verification sheets and reference sources are in [verification/](verification/). Dataset-wide details and real examples are in the [revision facts](revision_facts_v110.md).
