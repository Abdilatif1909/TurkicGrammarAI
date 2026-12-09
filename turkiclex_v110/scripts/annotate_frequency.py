"""Annotate data/<lang>.json with corpus frequencies (Leipzig Corpora Collection).

Put the extracted Leipzig word list(s) for a language under
    corpora/<lang>/...-words.txt        (e.g. corpora/uz/uzb_community_2017-words.txt)
Format of a Leipzig *-words.txt line: <id> TAB <word> TAB <frequency>
(the last column is taken as the count; the second as the word).

For each record: frequency = number of occurrences of the exact surface form in the
corpus word list after normalisation (0 = not attested in that corpus);
frequency_source = corpus name(s). Languages without a corpus keep frequency = null.
Old Turkic has no corpus of this kind -> always null.
Writes data/frequency_sources.json with file SHA-256, token and type counts.
Standard library only. Run after build_dataset.py.
"""
import hashlib, json, re, sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
LANGS = ["uz", "tr", "az", "kk", "ky", "tk", "otk"]
UZ_APOS = re.compile(r"([og])['`ʻʼ‘’]", re.I)
OTHER_APOS = re.compile(r"['`ʻʼ‘]")


def norm(lang, w):
    if lang in ("tr", "az"):
        w = w.replace("I", "ı").replace("İ", "i")
    w = w.lower()
    if lang == "uz":
        w = UZ_APOS.sub(lambda m: m.group(1) + "‘", w)
        w = OTHER_APOS.sub("’", w)
    return w


def load_counts(lang, files):
    counts, tokens = {}, 0
    for f in files:
        with open(f, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                cols = line.rstrip("\n").split("\t")
                if len(cols) < 3 or not cols[-1].isdigit():
                    continue
                n = int(cols[-1])
                w = norm(lang, cols[1])
                counts[w] = counts.get(w, 0) + n
                tokens += n
    return counts, tokens


def main():
    meta = {}
    for lang in LANGS:
        files = sorted((ROOT / "corpora" / lang).rglob("*-words.txt")) if lang != "otk" else []
        path = ROOT / "data" / f"{lang}.json"
        recs = json.loads(path.read_text(encoding="utf-8"))
        if not files:
            note = ("no corpus of this kind exists for Old Turkic" if lang == "otk"
                    else "no corpus file provided under corpora/" + lang)
            for r in recs:
                r["frequency"], r["frequency_source"] = None, None
            meta[lang] = {"corpus": None, "note": note}
            print(f"{lang}: frequency = null ({note})")
        else:
            counts, tokens = load_counts(lang, files)
            names = [f.name.replace("-words.txt", "") for f in files]
            for r in recs:
                r["frequency"] = counts.get(norm(lang, r["form"]), 0)
                r["frequency_source"] = "Leipzig Corpora Collection: " + ", ".join(names)
            attested = sum(r["frequency"] > 0 for r in recs)
            meta[lang] = {"corpus": names,
                          "files": [{"name": f.name,
                                     "sha256": hashlib.sha256(f.read_bytes()).hexdigest()} for f in files],
                          "corpus_tokens": tokens, "corpus_types": len(counts),
                          "records": len(recs), "records_attested": attested}
            print(f"{lang}: {names} tokens={tokens} records={len(recs)} attested={attested}")
        path.write_text(json.dumps(recs, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    (ROOT / "data" / "frequency_sources.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
