# Reproducibility Package

This directory documents the v1.1.0 data layers and benchmark construction. Computed counts, schema, examples, and provenance are in [the revision facts](../revision_facts_v110.md).

1. [Data audit](../data_audit.md), [raw-data strategy](raw_data_strategy.md), and [normalization rules](normalization_rules.md).
2. [Dataset manifest](dataset_manifest.json), [cognate statistics](cognate_stats.md), and [lineage statistics](lineage_stats.md). The historical links are Old Turkic-attested candidates, not Proto-Turkic reconstructions.
3. [Corpus format](corpus_format.md) and [benchmark generation rules](benchmark_generation_rules.md). Benchmarks derive from the same lexicon and group metadata and are not independent held-out evaluations.
4. [Base verification sheets and sources](../verification/).

The [repository README](../../README.md) gives the commands to rebuild the data layers, corpus, and benchmarks without training a model or running evaluators.

[Model training and evaluation outputs of v1.0.0](legacy_v1.0.0/) are archived for transparency only and do not describe v1.1.0. The v1.1.0 Data in Brief article reports no model results. The old ground-truth reports are also archived because their script requires model vectors and evaluator outputs; v1.1.0 statistics are in [revision_facts_v110.md](../revision_facts_v110.md).
