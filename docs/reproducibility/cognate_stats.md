# Cognate Grouping Statistics

Stage: Bosqich 3 - Cognate-aware layer

## Deterministic Rules

- Input is `data/processed/lexicon_master.jsonl`.
- Tier 1 groups entries by cross-language `surface_form` matches.
- Tier 2 groups entries by cross-language `lemma` matches.
- Text comparison applies Unicode NFC, casefolding, whitespace cleanup, Cyrillic-to-Latin character mapping for Kazakh/Kyrgyz-style Cyrillic, Latin diacritic folding, and removal of non-alphanumeric separators.
- A match is accepted when the cleaned strings are exactly equal, the comparison keys are exactly equal, or the comparison keys have edit distance <= 1 with both keys at least 4 characters long, the same first character, and at least one shared non-generic semantic gloss.
- A cognate group must contain at least two distinct languages.
- Edges require matching `pos` to reduce cross-POS homograph merges.
- Tier labels are `tier1`, `tier2`, or `both` depending on which edge types contributed to the final connected component.

## Script Audit

| Language | Latin | Cyrillic | Mixed | Other |
|---|---:|---:|---:|---:|
| `azerbaijani` | 1156 | 0 | 0 | 0 |
| `kazakh` | 0 | 1048 | 0 | 0 |
| `kyrgyz` | 0 | 1048 | 0 | 0 |
| `old_turkic` | 480 | 0 | 0 | 0 |
| `turkish` | 1117 | 0 | 0 | 0 |
| `turkmen` | 995 | 0 | 0 | 0 |
| `uzbek` | 1173 | 0 | 0 | 0 |

## Summary

- Total cognate groups: **167**
- Groups with Tier 1 support: **167**
- Groups with Tier 2 support: **129**
- Tier 1 only groups: **38**
- Tier 2 only groups: **0**
- Groups supported by both tiers: **129**
- Average languages per group: **3.1377**
- Isolated entries with no cognate group: **2112**

## Largest Groups

| Cognate ID | Tier | Languages | Members | Example members |
|---|---|---:|---:|---|
| `COGNATE_77` | `both` | 7 | 149 | azerbaijani:su(su); azerbaijani:sular(su); azerbaijani:suyu(su); azerbaijani:suyun(su); azerbaijani:suya(su); azerbaijani:suda(su); azerbaijani:sudan(su); azerbaijani:suyum(su); ... +141 more |
| `COGNATE_13` | `both` | 7 | 91 | azerbaijani:bilik(bilik); azerbaijani:biliklər(bilik); azerbaijani:biliyi(bilik); azerbaijani:biliyin(bilik); azerbaijani:biliyə(bilik); azerbaijani:bilikdə(bilik); azerbaijani:bilikdən(bilik); azerbaijani:biliyim(bilik); ... +83 more |
| `COGNATE_76` | `both` | 7 | 90 | azerbaijani:söz(söz); azerbaijani:sözlər(söz); azerbaijani:sözü(söz); azerbaijani:sözün(söz); azerbaijani:sözə(söz); azerbaijani:sözdə(söz); azerbaijani:sözdən(söz); azerbaijani:sözüm(söz); ... +82 more |

## Language Pair Cognate Density

| Language pair | Cognate groups shared |
|---|---:|
| `azerbaijani-kazakh` | 29 |
| `azerbaijani-kyrgyz` | 25 |
| `azerbaijani-old_turkic` | 23 |
| `azerbaijani-turkish` | 83 |
| `azerbaijani-turkmen` | 45 |
| `azerbaijani-uzbek` | 40 |
| `kazakh-kyrgyz` | 65 |
| `kazakh-old_turkic` | 28 |
| `kazakh-turkish` | 17 |
| `kazakh-turkmen` | 34 |
| `kazakh-uzbek` | 42 |
| `kyrgyz-old_turkic` | 21 |
| `kyrgyz-turkish` | 21 |
| `kyrgyz-turkmen` | 37 |
| `kyrgyz-uzbek` | 39 |
| `old_turkic-turkish` | 20 |
| `old_turkic-turkmen` | 21 |
| `old_turkic-uzbek` | 30 |
| `turkish-turkmen` | 37 |
| `turkish-uzbek` | 31 |
| `turkmen-uzbek` | 30 |

## Manual Spot-Check

| Cognate ID | Tier | Languages | Members | Review |
|---|---|---:|---:|---|
| `COGNATE_1` | `both` | 5 | 63 | Looks plausible under the deterministic surface/lemma rules; members share visible form or lemma-normalized roots across languages. Example: azerbaijani:ayaq(ayaq); azerbaijani:ayaqlar(ayaq); azerbaijani:ayağı(ayaq); azerbaijani:ayağın(ayaq); azerbaijani:ayağa(ayaq); azerbaijani:ayaqda(ayaq); ... +57 more |
| `COGNATE_50` | `tier1` | 2 | 2 | Looks plausible under the deterministic surface/lemma rules; members share visible form or lemma-normalized roots across languages. Example: azerbaijani:ilim(il); kyrgyz:илим(илим) |
| `COGNATE_77` | `both` | 7 | 149 | Large lemma-driven concept group; useful as a broad cognate signal but may be too coarse for strict historical cognacy. Example: azerbaijani:su(su); azerbaijani:sular(su); azerbaijani:suyu(su); azerbaijani:suyun(su); azerbaijani:suya(su); azerbaijani:suda(su); ... +143 more |
| `COGNATE_13` | `both` | 7 | 91 | Looks plausible under the deterministic surface/lemma rules; members share visible form or lemma-normalized roots across languages. Example: azerbaijani:bilik(bilik); azerbaijani:biliklər(bilik); azerbaijani:biliyi(bilik); azerbaijani:biliyin(bilik); azerbaijani:biliyə(bilik); azerbaijani:bilikdə(bilik); ... +85 more |
| `COGNATE_76` | `both` | 7 | 90 | Looks plausible under the deterministic surface/lemma rules; members share visible form or lemma-normalized roots across languages. Example: azerbaijani:söz(söz); azerbaijani:sözlər(söz); azerbaijani:sözü(söz); azerbaijani:sözün(söz); azerbaijani:sözə(söz); azerbaijani:sözdə(söz); ... +84 more |
