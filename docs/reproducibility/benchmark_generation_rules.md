# Benchmark Generation Rules

Stage: Bosqich 6 - Benchmark generation

All benchmarks are generated from existing project artifacts. No target counts from the paper are copied. Sizes below are measured from the generated files.

## Embedding Quality Benchmark

- Input: `cognate_groups.jsonl` and `lexicon_master_full.jsonl`.
- Positive pairs: every cross-language member pair inside each cognate group.
- Positive `source` is `lineage` when the cognate group contains an `old_turkic` member, otherwise `cognate`.
- Negative pairs: random cross-language pairs that do not share any `cognate_id`.
- Random seed: `42`.
- Positive pairs: **92239**.
- Negative pairs: **92239**.
- Total rows: **184478**.

## Semantic Search Benchmark

- Input: `cognate_groups.jsonl`.
- One query member is selected per cognate group using deterministic sort order, preferring modern languages over `old_turkic`.
- Relevant results are the other members of the same cognate group.
- Purpose: test whether a surface form retrieves cross-language cognate neighbors.
- Total queries: **167**.

## RAG Retrieval Benchmark

- Input: `lineage_links.jsonl` and `lexicon_master_full.jsonl`.
- One query is selected per Old Turkic-attested lineage group.
- Relevant results include lineage-linked descendants/Old Turkic anchors plus same-language morphological variants sharing the query lemma.
- Difference from semantic search: semantic search uses only cognate group membership, while RAG retrieval combines lineage, cognate, and morphology signals.
- Total queries: **42**.

## QA Benchmark

- Input: `cognate_groups.jsonl`, `lineage_links.jsonl`, and `lexicon_master_full.jsonl`.
- Questions are template-based, not LLM-generated.
- Templates cover shared cognate languages, lemma lookup, and Old Turkic-attested descendant languages.
- Total questions: **216**.
- `lemma_lookup` questions: **7**.
- `lineage_descendant_languages` questions: **42**.
- `shared_cognate_languages` questions: **167**.

## Samples

### Embedding

```json
[
  {
    "form_a": "ayaq",
    "form_b": "аяғы",
    "group_id": "COGNATE_1",
    "label": "positive",
    "lang_a": "azerbaijani",
    "lang_b": "kazakh",
    "pair_id": "EPOS_000001",
    "source": "lineage"
  },
  {
    "form_a": "ayaq",
    "form_b": "аяғым",
    "group_id": "COGNATE_1",
    "label": "positive",
    "lang_a": "azerbaijani",
    "lang_b": "kazakh",
    "pair_id": "EPOS_000002",
    "source": "lineage"
  },
  {
    "form_a": "ayaq",
    "form_b": "аяғымыз",
    "group_id": "COGNATE_1",
    "label": "positive",
    "lang_a": "azerbaijani",
    "lang_b": "kazakh",
    "pair_id": "EPOS_000003",
    "source": "lineage"
  }
]
```

### Semantic Search

```json
[
  {
    "group_id": "COGNATE_1",
    "query_form": "ayaq",
    "query_lang": "azerbaijani",
    "relevant": [
      {
        "form": "ayaqda",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayaqdan",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayaqlar",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayaqlı",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayaqsız",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağa",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağı",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağı",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağım",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağımız",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağın",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağın",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağınız",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "аяғы",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяғым",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяғымыз",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяғың",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқ",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқсыз",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқта",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқтан",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқтар",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқты",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқты",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқтың",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяққа",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "adak",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adakda",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adaklar",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adaklıg",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adakqa",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adaksız",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adakı",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adakım",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adakıŋ",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "ayak",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayaklar",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayaklı",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayaksız",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayakta",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayaktan",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağa",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağı",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağı",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağım",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağımız",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağın",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağın",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağınız",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "aýaga",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýagy",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýagy",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýagym",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýagymyz",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýagyň",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýagyň",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýak",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýakda",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýakdan",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýaklar",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýakly",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýaksyz",
        "lang": "turkmen",
        "lemma": "aýak"
      }
    ],
    "source": "cognate"
  },
  {
    "group_id": "COGNATE_2",
    "query_form": "ağac",
    "query_lang": "azerbaijani",
    "relevant": [
      {
        "form": "ağaca",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacda",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacdan",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağaclar",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağaclı",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacsız",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacı",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacı",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacım",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacımız",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacın",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacın",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacınız",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağaca",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacı",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacı",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacım",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacımız",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacın",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacın",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacınız",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağaç",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağaçlar",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağaçlı",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağaçsız",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağaçta",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağaçtan",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "agaja",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agajy",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agajy",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agajym",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agajymyz",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agajyň",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agajyň",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agaç",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agaçda",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agaçdan",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agaçlar",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agaçly",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agaçsyz",
        "lang": "turkmen",
        "lemma": "agaç"
      }
    ],
    "source": "cognate"
  },
  {
    "group_id": "COGNATE_3",
    "query_form": "ağla",
    "query_lang": "azerbaijani",
    "relevant": [
      {
        "form": "ağlı",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağlı",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağlım",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağlımız",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağlın",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağlın",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağlınız",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağıl",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağılda",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağıldan",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağıllar",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağıllı",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağılsız",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ақыл",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылда",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылдан",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылдар",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылды",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылды",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылдың",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылсыз",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылы",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылым",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылымыз",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылың",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылға",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "акыл",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылга",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылда",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылдан",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылдар",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылдуу",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылды",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылдын",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылсыз",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылы",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылыбыз",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылым",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылың",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "akla",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklı",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklı",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklım",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklımız",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklın",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklın",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklınız",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akıl",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akılda",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akıldan",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akıllar",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akıllı",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akılsız",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akyl",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akyla",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylda",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akyldan",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akyllar",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylly",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylsyz",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akyly",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akyly",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylym",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylymyz",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylyň",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylyň",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "aqli",
        "lang": "uzbek",
        "lemma": "aql"
      },
      {
        "form": "aqlim",
        "lang": "uzbek",
        "lemma": "aql"
      },
      {
        "form": "aqlimiz",
        "lang": "uzbek",
        "lemma": "aql"
      }
    ],
    "source": "cognate"
  }
]
```

### RAG Retrieval

```json
[
  {
    "anchor_type": "old_turkic_attested",
    "group_id": "COGNATE_1",
    "lineage_id": "LINEAGE_1",
    "query_form": "ayaq",
    "query_lang": "azerbaijani",
    "query_lemma": "ayaq",
    "relevant": [
      {
        "form": "adak",
        "lang": "old_turkic",
        "lemma": "adak",
        "signal": "lineage"
      },
      {
        "form": "adakda",
        "lang": "old_turkic",
        "lemma": "adak",
        "signal": "lineage"
      },
      {
        "form": "adaklar",
        "lang": "old_turkic",
        "lemma": "adak",
        "signal": "lineage"
      },
      {
        "form": "adaklıg",
        "lang": "old_turkic",
        "lemma": "adak",
        "signal": "lineage"
      },
      {
        "form": "adakqa",
        "lang": "old_turkic",
        "lemma": "adak",
        "signal": "lineage"
      },
      {
        "form": "adaksız",
        "lang": "old_turkic",
        "lemma": "adak",
        "signal": "lineage"
      },
      {
        "form": "adakı",
        "lang": "old_turkic",
        "lemma": "adak",
        "signal": "lineage"
      },
      {
        "form": "adakım",
        "lang": "old_turkic",
        "lemma": "adak",
        "signal": "lineage"
      },
      {
        "form": "adakıŋ",
        "lang": "old_turkic",
        "lemma": "adak",
        "signal": "lineage"
      },
      {
        "form": "ayaqda",
        "lang": "azerbaijani",
        "lemma": "ayaq",
        "signal": "lineage"
      },
      {
        "form": "ayaqdan",
        "lang": "azerbaijani",
        "lemma": "ayaq",
        "signal": "lineage"
      },
      {
        "form": "ayaqlar",
        "lang": "azerbaijani",
        "lemma": "ayaq",
        "signal": "lineage"
      },
      {
        "form": "ayaqlı",
        "lang": "azerbaijani",
        "lemma": "ayaq",
        "signal": "lineage"
      },
      {
        "form": "ayaqsız",
        "lang": "azerbaijani",
        "lemma": "ayaq",
        "signal": "lineage"
      },
      {
        "form": "ayağa",
        "lang": "azerbaijani",
        "lemma": "ayaq",
        "signal": "lineage"
      },
      {
        "form": "ayağı",
        "lang": "azerbaijani",
        "lemma": "ayaq",
        "signal": "lineage"
      },
      {
        "form": "ayağım",
        "lang": "azerbaijani",
        "lemma": "ayaq",
        "signal": "lineage"
      },
      {
        "form": "ayağımız",
        "lang": "azerbaijani",
        "lemma": "ayaq",
        "signal": "lineage"
      },
      {
        "form": "ayağın",
        "lang": "azerbaijani",
        "lemma": "ayaq",
        "signal": "lineage"
      },
      {
        "form": "ayağınız",
        "lang": "azerbaijani",
        "lemma": "ayaq",
        "signal": "lineage"
      },
      {
        "form": "аяғы",
        "lang": "kazakh",
        "lemma": "аяқ",
        "signal": "lineage"
      },
      {
        "form": "аяғым",
        "lang": "kazakh",
        "lemma": "аяқ",
        "signal": "lineage"
      },
      {
        "form": "аяғымыз",
        "lang": "kazakh",
        "lemma": "аяқ",
        "signal": "lineage"
      },
      {
        "form": "аяғың",
        "lang": "kazakh",
        "lemma": "аяқ",
        "signal": "lineage"
      },
      {
        "form": "аяқ",
        "lang": "kazakh",
        "lemma": "аяқ",
        "signal": "lineage"
      },
      {
        "form": "аяқсыз",
        "lang": "kazakh",
        "lemma": "аяқ",
        "signal": "lineage"
      },
      {
        "form": "аяқта",
        "lang": "kazakh",
        "lemma": "аяқ",
        "signal": "lineage"
      },
      {
        "form": "аяқтан",
        "lang": "kazakh",
        "lemma": "аяқ",
        "signal": "lineage"
      },
      {
        "form": "аяқтар",
        "lang": "kazakh",
        "lemma": "аяқ",
        "signal": "lineage"
      },
      {
        "form": "аяқты",
        "lang": "kazakh",
        "lemma": "аяқ",
        "signal": "lineage"
      },
      {
        "form": "аяқтың",
        "lang": "kazakh",
        "lemma": "аяқ",
        "signal": "lineage"
      },
      {
        "form": "аяққа",
        "lang": "kazakh",
        "lemma": "аяқ",
        "signal": "lineage"
      },
      {
        "form": "ayak",
        "lang": "turkish",
        "lemma": "ayak",
        "signal": "lineage"
      },
      {
        "form": "ayaklar",
        "lang": "turkish",
        "lemma": "ayak",
        "signal": "lineage"
      },
      {
        "form": "ayaklı",
        "lang": "turkish",
        "lemma": "ayak",
        "signal": "lineage"
      },
      {
        "form": "ayaksız",
        "lang": "turkish",
        "lemma": "ayak",
        "signal": "lineage"
      },
      {
        "form": "ayakta",
        "lang": "turkish",
        "lemma": "ayak",
        "signal": "lineage"
      },
      {
        "form": "ayaktan",
        "lang": "turkish",
        "lemma": "ayak",
        "signal": "lineage"
      },
      {
        "form": "ayağa",
        "lang": "turkish",
        "lemma": "ayak",
        "signal": "lineage"
      },
      {
        "form": "ayağı",
        "lang": "turkish",
        "lemma": "ayak",
        "signal": "lineage"
      },
      {
        "form": "ayağım",
        "lang": "turkish",
        "lemma": "ayak",
        "signal": "lineage"
      },
      {
        "form": "ayağımız",
        "lang": "turkish",
        "lemma": "ayak",
        "signal": "lineage"
      },
      {
        "form": "ayağın",
        "lang": "turkish",
        "lemma": "ayak",
        "signal": "lineage"
      },
      {
        "form": "ayağınız",
        "lang": "turkish",
        "lemma": "ayak",
        "signal": "lineage"
      },
      {
        "form": "aýaga",
        "lang": "turkmen",
        "lemma": "aýak",
        "signal": "lineage"
      },
      {
        "form": "aýagy",
        "lang": "turkmen",
        "lemma": "aýak",
        "signal": "lineage"
      },
      {
        "form": "aýagym",
        "lang": "turkmen",
        "lemma": "aýak",
        "signal": "lineage"
      },
      {
        "form": "aýagymyz",
        "lang": "turkmen",
        "lemma": "aýak",
        "signal": "lineage"
      },
      {
        "form": "aýagyň",
        "lang": "turkmen",
        "lemma": "aýak",
        "signal": "lineage"
      },
      {
        "form": "aýak",
        "lang": "turkmen",
        "lemma": "aýak",
        "signal": "lineage"
      },
      {
        "form": "aýakda",
        "lang": "turkmen",
        "lemma": "aýak",
        "signal": "lineage"
      },
      {
        "form": "aýakdan",
        "lang": "turkmen",
        "lemma": "aýak",
        "signal": "lineage"
      },
      {
        "form": "aýaklar",
        "lang": "turkmen",
        "lemma": "aýak",
        "signal": "lineage"
      },
      {
        "form": "aýakly",
        "lang": "turkmen",
        "lemma": "aýak",
        "signal": "lineage"
      },
      {
        "form": "aýaksyz",
        "lang": "turkmen",
        "lemma": "aýak",
        "signal": "lineage"
      }
    ],
    "source": "lineage+cognate+morphology"
  },
  {
    "anchor_type": "old_turkic_attested",
    "group_id": "COGNATE_10",
    "lineage_id": "LINEAGE_2",
    "query_form": "baş",
    "query_lang": "azerbaijani",
    "query_lemma": "baş",
    "relevant": [
      {
        "form": "bašda",
        "lang": "old_turkic",
        "lemma": "baš",
        "signal": "lineage"
      },
      {
        "form": "bašlar",
        "lang": "old_turkic",
        "lemma": "baš",
        "signal": "lineage"
      },
      {
        "form": "bašqa",
        "lang": "old_turkic",
        "lemma": "baš",
        "signal": "lineage"
      },
      {
        "form": "bašsız",
        "lang": "old_turkic",
        "lemma": "baš",
        "signal": "lineage"
      },
      {
        "form": "bašım",
        "lang": "old_turkic",
        "lemma": "baš",
        "signal": "lineage"
      },
      {
        "form": "bašıŋ",
        "lang": "old_turkic",
        "lemma": "baš",
        "signal": "lineage"
      },
      {
        "form": "başa",
        "lang": "azerbaijani",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başda",
        "lang": "azerbaijani",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başdan",
        "lang": "azerbaijani",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başlar",
        "lang": "azerbaijani",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başlı",
        "lang": "azerbaijani",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başsız",
        "lang": "azerbaijani",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başı",
        "lang": "azerbaijani",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başım",
        "lang": "azerbaijani",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başımız",
        "lang": "azerbaijani",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başın",
        "lang": "azerbaijani",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başınız",
        "lang": "azerbaijani",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "бас",
        "lang": "kazakh",
        "lemma": "бас",
        "signal": "lineage"
      },
      {
        "form": "бассыз",
        "lang": "kazakh",
        "lemma": "бас",
        "signal": "lineage"
      },
      {
        "form": "баста",
        "lang": "kazakh",
        "lemma": "бас",
        "signal": "lineage"
      },
      {
        "form": "бастан",
        "lang": "kazakh",
        "lemma": "бас",
        "signal": "lineage"
      },
      {
        "form": "бастар",
        "lang": "kazakh",
        "lemma": "бас",
        "signal": "lineage"
      },
      {
        "form": "басты",
        "lang": "kazakh",
        "lemma": "бас",
        "signal": "lineage"
      },
      {
        "form": "бастың",
        "lang": "kazakh",
        "lemma": "бас",
        "signal": "lineage"
      },
      {
        "form": "басы",
        "lang": "kazakh",
        "lemma": "бас",
        "signal": "lineage"
      },
      {
        "form": "басым",
        "lang": "kazakh",
        "lemma": "бас",
        "signal": "lineage"
      },
      {
        "form": "басымыз",
        "lang": "kazakh",
        "lemma": "бас",
        "signal": "lineage"
      },
      {
        "form": "басың",
        "lang": "kazakh",
        "lemma": "бас",
        "signal": "lineage"
      },
      {
        "form": "басқа",
        "lang": "kazakh",
        "lemma": "бас",
        "signal": "lineage"
      },
      {
        "form": "baş",
        "lang": "turkish",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başa",
        "lang": "turkish",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başlar",
        "lang": "turkish",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başlı",
        "lang": "turkish",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başsız",
        "lang": "turkish",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başta",
        "lang": "turkish",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "baştan",
        "lang": "turkish",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başı",
        "lang": "turkish",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başım",
        "lang": "turkish",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başımız",
        "lang": "turkish",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başın",
        "lang": "turkish",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başınız",
        "lang": "turkish",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "baş",
        "lang": "turkmen",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başa",
        "lang": "turkmen",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başda",
        "lang": "turkmen",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başdan",
        "lang": "turkmen",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başlar",
        "lang": "turkmen",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başly",
        "lang": "turkmen",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başsyz",
        "lang": "turkmen",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başy",
        "lang": "turkmen",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başym",
        "lang": "turkmen",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başymyz",
        "lang": "turkmen",
        "lemma": "baş",
        "signal": "lineage"
      },
      {
        "form": "başyň",
        "lang": "turkmen",
        "lemma": "baş",
        "signal": "lineage"
      }
    ],
    "source": "lineage+cognate+morphology"
  },
  {
    "anchor_type": "old_turkic_attested",
    "group_id": "COGNATE_102",
    "lineage_id": "LINEAGE_3",
    "query_form": "yer",
    "query_lang": "azerbaijani",
    "query_lemma": "yer",
    "relevant": [
      {
        "form": "yer",
        "lang": "old_turkic",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerde",
        "lang": "old_turkic",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yeri",
        "lang": "old_turkic",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerim",
        "lang": "old_turkic",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yeriŋ",
        "lang": "old_turkic",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerke",
        "lang": "old_turkic",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerler",
        "lang": "old_turkic",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerlig",
        "lang": "old_turkic",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yersiz",
        "lang": "old_turkic",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerdə",
        "lang": "azerbaijani",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerdən",
        "lang": "azerbaijani",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yeri",
        "lang": "azerbaijani",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerim",
        "lang": "azerbaijani",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerimiz",
        "lang": "azerbaijani",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerin",
        "lang": "azerbaijani",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yeriniz",
        "lang": "azerbaijani",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerli",
        "lang": "azerbaijani",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerlər",
        "lang": "azerbaijani",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yersiz",
        "lang": "azerbaijani",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerə",
        "lang": "azerbaijani",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yer",
        "lang": "turkish",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerde",
        "lang": "turkish",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerden",
        "lang": "turkish",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yere",
        "lang": "turkish",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yeri",
        "lang": "turkish",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerim",
        "lang": "turkish",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerimiz",
        "lang": "turkish",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerin",
        "lang": "turkish",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yeriniz",
        "lang": "turkish",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerler",
        "lang": "turkish",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerli",
        "lang": "turkish",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yersiz",
        "lang": "turkish",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "ýer",
        "lang": "turkmen",
        "lemma": "ýer",
        "signal": "lineage"
      },
      {
        "form": "ýerde",
        "lang": "turkmen",
        "lemma": "ýer",
        "signal": "lineage"
      },
      {
        "form": "ýerden",
        "lang": "turkmen",
        "lemma": "ýer",
        "signal": "lineage"
      },
      {
        "form": "ýere",
        "lang": "turkmen",
        "lemma": "ýer",
        "signal": "lineage"
      },
      {
        "form": "ýeri",
        "lang": "turkmen",
        "lemma": "ýer",
        "signal": "lineage"
      },
      {
        "form": "ýerim",
        "lang": "turkmen",
        "lemma": "ýer",
        "signal": "lineage"
      },
      {
        "form": "ýerimiz",
        "lang": "turkmen",
        "lemma": "ýer",
        "signal": "lineage"
      },
      {
        "form": "ýeriň",
        "lang": "turkmen",
        "lemma": "ýer",
        "signal": "lineage"
      },
      {
        "form": "ýerler",
        "lang": "turkmen",
        "lemma": "ýer",
        "signal": "lineage"
      },
      {
        "form": "ýerli",
        "lang": "turkmen",
        "lemma": "ýer",
        "signal": "lineage"
      },
      {
        "form": "ýersiz",
        "lang": "turkmen",
        "lemma": "ýer",
        "signal": "lineage"
      },
      {
        "form": "yer",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerda",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerdan",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerga",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yeri",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerim",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerimiz",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yering",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yeringiz",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerlar",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerli",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerni",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yerning",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      },
      {
        "form": "yersiz",
        "lang": "uzbek",
        "lemma": "yer",
        "signal": "lineage"
      }
    ],
    "source": "lineage+cognate+morphology"
  }
]
```

### QA

```json
[
  {
    "answer_type": "shared_cognate_languages",
    "expected_answer": "kazakh, old_turkic, turkish, turkmen",
    "group_id": "COGNATE_1",
    "question": "Which language(s) share a cognate with 'ayaq' (azerbaijani)?",
    "supporting_entries": [
      {
        "form": "ayaq",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayaqlar",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağı",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağın",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağa",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayaqda",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayaqdan",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağım",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağın",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağı",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağımız",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayağınız",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayaqsız",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "ayaqlı",
        "lang": "azerbaijani",
        "lemma": "ayaq"
      },
      {
        "form": "аяқ",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқтар",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқты",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқтың",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяққа",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқта",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқтан",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяғым",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяғың",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяғы",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяғымыз",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқсыз",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "аяқты",
        "lang": "kazakh",
        "lemma": "аяқ"
      },
      {
        "form": "adak",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adaklar",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adakıŋ",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adakqa",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adakda",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adakım",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adakı",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adaksız",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "adaklıg",
        "lang": "old_turkic",
        "lemma": "adak"
      },
      {
        "form": "ayak",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayaklar",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağı",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağın",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağa",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayakta",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayaktan",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağım",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağın",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağı",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağımız",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayağınız",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayaksız",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "ayaklı",
        "lang": "turkish",
        "lemma": "ayak"
      },
      {
        "form": "aýak",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýaklar",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýagy",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýagyň",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýaga",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýakda",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýakdan",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýagym",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýagyň",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýagy",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýagymyz",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýaksyz",
        "lang": "turkmen",
        "lemma": "aýak"
      },
      {
        "form": "aýakly",
        "lang": "turkmen",
        "lemma": "aýak"
      }
    ]
  },
  {
    "answer_type": "shared_cognate_languages",
    "expected_answer": "turkish, turkmen",
    "group_id": "COGNATE_2",
    "question": "Which language(s) share a cognate with 'ağac' (azerbaijani)?",
    "supporting_entries": [
      {
        "form": "ağac",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağaclar",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacı",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacın",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağaca",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacda",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacdan",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacım",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacın",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacı",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacımız",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacınız",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağacsız",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağaclı",
        "lang": "azerbaijani",
        "lemma": "ağac"
      },
      {
        "form": "ağaç",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağaçlar",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacı",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacın",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağaca",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağaçta",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağaçtan",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacım",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacın",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacı",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacımız",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağacınız",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağaçsız",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "ağaçlı",
        "lang": "turkish",
        "lemma": "ağaç"
      },
      {
        "form": "agaç",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agaçlar",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agajy",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agajyň",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agaja",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agaçda",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agaçdan",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agajym",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agajyň",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agajy",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agajymyz",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agaçsyz",
        "lang": "turkmen",
        "lemma": "agaç"
      },
      {
        "form": "agaçly",
        "lang": "turkmen",
        "lemma": "agaç"
      }
    ]
  },
  {
    "answer_type": "shared_cognate_languages",
    "expected_answer": "kazakh, kyrgyz, turkish, turkmen, uzbek",
    "group_id": "COGNATE_3",
    "question": "Which language(s) share a cognate with 'ağla' (azerbaijani)?",
    "supporting_entries": [
      {
        "form": "ağıl",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağıllar",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağlı",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağlın",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağla",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağılda",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağıldan",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağlım",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağlın",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağlı",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağlımız",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağlınız",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağılsız",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ağıllı",
        "lang": "azerbaijani",
        "lemma": "ağıl"
      },
      {
        "form": "ақыл",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылдар",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылды",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылдың",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылға",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылда",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылдан",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылым",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылың",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылы",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылымыз",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылсыз",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "ақылды",
        "lang": "kazakh",
        "lemma": "ақыл"
      },
      {
        "form": "акыл",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылдар",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылды",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылдын",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылга",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылда",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылдан",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылым",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылың",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылы",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылыбыз",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылсыз",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "акылдуу",
        "lang": "kyrgyz",
        "lemma": "акыл"
      },
      {
        "form": "akıl",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akıllar",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklı",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklın",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akla",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akılda",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akıldan",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklım",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklın",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklı",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklımız",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "aklınız",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akılsız",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akıllı",
        "lang": "turkish",
        "lemma": "akıl"
      },
      {
        "form": "akyl",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akyllar",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akyly",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylyň",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akyla",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylda",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akyldan",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylym",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylyň",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akyly",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylymyz",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylsyz",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "akylly",
        "lang": "turkmen",
        "lemma": "akyl"
      },
      {
        "form": "aqlim",
        "lang": "uzbek",
        "lemma": "aql"
      },
      {
        "form": "aqli",
        "lang": "uzbek",
        "lemma": "aql"
      },
      {
        "form": "aqlimiz",
        "lang": "uzbek",
        "lemma": "aql"
      }
    ]
  }
]
```
