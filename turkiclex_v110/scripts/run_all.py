"""Rebuild TurkicLex-7 v1.1.0 end to end and verify checksums.

    python scripts/run_all.py            # rebuild + verify against CHECKSUMS.sha256
    python scripts/run_all.py --write    # rebuild + (re)write CHECKSUMS.sha256

Steps: build_lexicon -> control_test (must pass) -> build_dataset -> annotate_frequency
-> sample_round2. After adding corpus files under corpora/<lang>/, data files change:
run once with --write and keep the new CHECKSUMS.sha256 together with the corpus SHA-256
recorded in data/frequency_sources.json.
Standard library only.
"""
import hashlib, subprocess, sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):          # Windows consoles (cp1251 etc.) cannot print ö, š, ŋ
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
STEPS = ["build_lexicon.py", "control_test.py", "build_dataset.py", "annotate_frequency.py", "sample_round2.py"]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    for s in STEPS:
        print(f"== {s}")
        r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / s)])
        if r.returncode != 0:
            print(f"STOP: {s} failed (exit {r.returncode})")
            sys.exit(r.returncode)
    files = sorted([*(ROOT / "lexicon").glob("*.json"), *(ROOT / "data").glob("*.json"),
                    ROOT / "validation" / "control_test_report.json",
                    ROOT / "validation" / "round2_sample.json"], key=str)
    lines = [f"{sha(p)}  {p.relative_to(ROOT).as_posix()}" for p in files]
    ck = ROOT / "CHECKSUMS.sha256"
    if "--write" in sys.argv:
        ck.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        print(f"wrote {ck.name} ({len(lines)} files)")
        return
    expected = dict(l.split("  ", 1)[::-1] for l in ck.read_text(encoding="utf-8").split("\n") if l)
    bad = 0
    for l in lines:
        h, name = l.split("  ", 1)
        ok = expected.get(name) == h
        bad += not ok
        print(("OK      " if ok else "DIFFERS ") + name)
    print("ALL CHECKSUMS MATCH" if not bad else f"{bad} FILE(S) DIFFER")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
