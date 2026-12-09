# Raw Data Strategy

For v1.1.0, the seven JSON files exported under `turkiclex_v110/pipeline_input/` were copied into `data/raw/`.

Copies are portable across Windows setups and do not require symlink privileges or Developer Mode. The export adapter is `turkiclex_v110/scripts/export_to_pipeline.py`.

The loader uses an explicit seven-file allowlist. It ignores `uyghur_words.json` if one is accidentally placed in the active raw directory and rejects other unsupported `*_words.json` files. Adding another language therefore requires an explicit code and scope update followed by a full rebuild.
