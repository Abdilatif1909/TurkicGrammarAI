# TurkicLex-7 v1.1.0 — rule-based regeneration (work in progress, not released)

v1.0.0 inflected/derived forms were produced with AI assistance. v1.1.0 replaces them
with forms produced by an explicit, inspectable rule-based generator. The base lexicon
is the expert-verified concept list (round 1, 2026-12-04) with reviewer decisions applied.

## Layout
| Path | Content |
|---|---|
| `validation/TurkicLex7_verification_results.json` | Round-1 expert verification (6 workbooks, SHA-256 of each) |
| `lexicon/<lang>.json` | Base lexicon v1.1.0 (`scripts/build_lexicon.py`) |
| `scripts/turkiclex_gen.py` | Rule-based generator (phonology + suffix rules, slot inventory) |
| `scripts/control_test.py` | Generator must reproduce every round-1 verified form |
| `scripts/turkiclex_ipa.py` | Rule-based broad phonemic IPA from orthography (per-language grapheme tables) |
| `scripts/annotate_frequency.py` | Corpus frequency from Leipzig Corpora Collection word lists in `corpora/<lang>/` |
| `data/<lang>.json`, `data/STATS.json` | Full dataset + computed statistics (fields incl. `ipa`, `frequency`, `frequency_source`) |
| `data/frequency_sources.json` | Corpus names, file SHA-256, token/type counts per language |
| `scripts/sample_round2.py` | Seeded round-2 verification sample (seed 20261204) |
| `validation/round2_sheets/*.xlsx` | Round-2 reviewer workbooks (built with openpyxl in the build environment) |
| `CHECKSUMS.sha256` | Expected SHA-256 of every generated JSON |

Rebuild and verify (Python ≥ 3.10, standard library only):
```
python scripts/run_all.py
```

The repository's `data/raw/` now contains the v1.1.0 export. To regenerate the
separate v1.0.0/v1.1.0 comparison, supply a directory containing the original
seven v1.0.0 raw files to `scripts/run_pipeline_v110.py --baseline-raw-dir <dir>`.
The comparison script refuses to use the v1.1.0 inputs as its baseline.

## IPA and frequency
- `ipa`: broad phonemic transcription derived from spelling by explicit rules
  (no stress, no allophony). Uzbek uses the morpheme segmentation so that n+g across a
  boundary is not read as ng = /ŋ/. Old Turkic: conventional rendering of the transliteration.
- `frequency`: exact surface-form count in a Leipzig Corpora Collection word list
  (Goldhahn, Eckart & Quasthoff 2012); 0 = not attested in that corpus; null = no corpus
  (always null for Old Turkic). Corpus files are not shipped; their SHA-256 is recorded.

## Reviewer decisions applied (2026-12-04)
- otk: `orman`→`yıš` (forest), `ağıl`→`ög` (mind), `tüşün`→`uq` (understand) — Z. Yakhshieva (DTS 1969; Clauson 1972)
- otk: transliteration convention š/č (not ş/ç); ğ kept
- otk: `saq` ("keep; guard", verb) → `saqla` ("keep; preserve"): DTS (1969: 487) s.v. SAQLA- I 'сохранять' (QBN 25; ЛОК 23); SAQLAN- refl. (MK II 247). OT `saq` is an adjective 'alert' (DTS 1969: 486; MK I 333).
- ky: `жаз` gloss summer→spring (G. Pardayeva); `жай` "summer" added as a separate entry (homograph of `жай` "slow")

## Control test (round-1 forms)
All 280 reviewed forms checked: 279 reproduced exactly (form and segmentation),
0 mismatches, 1 convention item:
- otk `oğul` + 3SG: approved as `oğlu` in round 1; the generator gives `oğlı`, because DTS
  (1969) s.v. ÖG I writes the word-final 3SG possessive unrounded (`ögi jetmiš er`,
  `ögi bilgi keŋ`), which also matches the reviewer's own correction `ögi`.
Old Turkic conventions in the generator: -mIš and word-final 3SG -(s)I are 2-way (ı/i);
other suffix high vowels follow 4-way harmony (`ögüm` DTS s.v. ÖG II; `ödüm`, `közüŋ`
approved in round 1). -mIš: Tekin (1968), e.g. KT E1 "olurmıš".

## Slot inventory
Defined per language in `INVENTORY` (turkiclex_gen.py). Notes:
- tr has no synthetic comparative (A.COMP not generated).
- kk/ky/tk: N.POSS.2PL not generated (form is ambiguous with polite 2SG / plural possessor).
- tk: N.DAT not generated where it is not distinct in writing (a-final stems).
- otk: conservative inventory (PL, GEN, DAT, LOC, POSS.1SG/3SG, PRIV, PROPR; EVID, CVB, AOR.NEG).
- 9 tk forms carry `rule_flags` (rounded monosyllable past; vowel-final comparatives) and are all in the round-2 sample.

## Open items
1. Reviewer confirmation of `oğlı` (DTS convention) instead of the round-1 `oğlu`.
2. Round-2 verification (6 workbooks; 265 forms; 38 language–slot pairs absent from round 1).
3. Adapter to the v1.0.0 pipeline input schema, then cognate/lineage/statistics rerun.
4. Download Leipzig word lists for uz, tr, az, kk, ky, tk into `corpora/<lang>/`, run
   `python scripts/run_all.py --write`, keep the new CHECKSUMS.sha256.
5. IPA tables to be spot-checked by the language reviewers.
