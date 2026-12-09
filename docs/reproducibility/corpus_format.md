# FastText Corpus Format



Stage: Bosqich 5 - FastText training corpus



Each line in `data/processed/fasttext_corpus.txt` is one training sentence derived from one `LexicalEntry` in `lexicon_master_full.jsonl`.



Token order:



1. `surface_form`

2. `LANG_<language>`

3. `lemma`, only when `lemma != surface_form`

4. zero or more `COGNATE_<id>` tokens

5. zero or more `LINEAGE_<id>` tokens

6. `POS_<pos>`



The corpus contains one line per lexical entry. Tokens are separated with a single ASCII space.



## Real Examples



```text
kitab LANG_azerbaijani COGNATE_56 POS_noun
```

```text
məktəb LANG_azerbaijani COGNATE_59 POS_noun
```

```text
ev LANG_azerbaijani COGNATE_25 LINEAGE_26 POS_noun
```

```text
iş LANG_azerbaijani COGNATE_53 POS_noun
```

```text
insan LANG_azerbaijani COGNATE_51 POS_noun
```
