# Raw Data Strategy

For Bosqich 1, raw JSON files from `words/` were copied into `data/raw/`.

Reason: copies are portable across Windows setups and do not require symlink privileges or Developer Mode. This keeps the loader and future reproducibility scripts usable from a fresh checkout without depending on the original `words/` directory layout.

The loader uses an explicit seven-file allowlist. It ignores `uyghur_words.json` if one is accidentally placed in the active raw directory and rejects other unsupported `*_words.json` files. Adding another language therefore requires an explicit code and scope update followed by a full rebuild.
