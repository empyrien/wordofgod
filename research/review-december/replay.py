"""Replay the selected PR 8–10 commands from their cumulative Git snapshot.

Requires Python >= 3.12 and a Git clone containing REV. No downloads. Creates
a temporary copy of the submitted research files, never overwrites a study.
Run the repaired doubled-letters replay separately, as described in README.md.
"""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import io
import json
import subprocess
import sys
import tarfile

HERE = Path(__file__).resolve().parent
REV = "1bad006e697cffd7b3c22550dea96a5582e57e5e"
HASHES = {
    "inba3": "7d3ac420bb478e3b39873c6dc12775dc2e10483b033e9c26f6d737d093937189",
    "inba29": "4b66895c7ad2398447f46a7b99255b798ff3dc0b430d50fd559dceb993862bcc",
    "quran": "d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4",
}


def commands(args, work):
    c, text, q = args.collection, args.inba3, args.quran
    for s in ("five-modes-rhyme", "names-modes-rhyme", "baha-modes-rhyme"):
        yield s, "measure.py", c
    for sample in ("dev", "test"):
        for name in ("score", "companion"):
            yield "recipient-clues", name + ".py", c, sample
        yield "name-code", "code.py", c, sample
    for task in ("apply", "sample"):
        yield "recipient-clues", task + ".py", c
    yield "recipient-clues", "check.py"
    for task in "predict after selfcheck across across_after census companion".split():
        yield "name-code", task + ".py", c
    yield "number-riddles", "people.py"
    for task in ("score", "score_second", "after", "azim"):
        yield "number-riddles", task + ".py", c

    s = "changed-word-reading"
    hold = work / "held.json"
    rows = work / "held_rows.json"
    for sample in ("dev", "held", "all"):
        yield s, "align.py", text, q, work / (sample + ".json"), "--chapters", sample
    yield s, "extract.py", text, hold, rows
    yield (s, "score.py", text, q, rows, "held-out-score.json",
           work / "reader-lists.txt", "reader-key.json")
    yield s, "tables.py", text, work / "all.json", "."
    pi = "../partial-inventory"
    yield s, "transfer.py", text, q, c, pi, "transfer.json", work / "dev.json", hold
    yield s, "quotes.py", text, q, c, pi, "quotations.json"
    yield (s, "collate.py", text, c, pi, "quotations.json", "quotation-variants.csv",
           "quotation-variants.json")
    yield (s, "second_text.py", text, c, pi, "concordance.csv", "changed-words.csv",
           "quotation-variants.csv", ".")
    ms = "manuscript-check/"
    yield (s, ms + "check.py", ms + "key.json", ms + "readings.json",
           ms + "results.csv", ms + "results.json")
    yield s, "opening_letters.py", text, "second-text-letters.csv", ms + "results.csv", "opening-letters.json"
    s = "forty-two-verses"
    yield s, "census.py", text, "typed-counts.csv", "typed-summary.json"
    yield s, "count.py", text, "readings.json", "second-readings.json", "places.csv", "results.json"

    for task in ("doubled", "stage2", "make_kit"):
        yield "doubled-letters", task + ".py", c
    for task in ("census", "score"):
        yield "doubled-letters", task + ".py"
    for task in ("score", "plant", "concord", "stones"):
        yield "day-register", task + ".py", c
    yield "day-register", "values.py"
    yield "letter-recipes", "screen.py", c
    yield "letter-recipes", "score.py"
    yield "letter-recipes", "after.py", c
    s = "names-photographs"
    yield s, "select.py", args.inba29, "places.json"
    yield s, "score.py", "places.json", "readings.json", "results.csv", "results.json"
    yield s, "geminate.py", "geminate-readings.json", "geminate-result.json"
    for task in ("measure", "sensitivity"):
        yield "persian-modes-rhyme", task + ".py", c


def hashes(root):
    return {p.relative_to(root).as_posix(): sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ("collection", *HASHES):
        parser.add_argument(k, type=lambda s: Path(s).resolve(strict=True))
    args = parser.parse_args()
    for k, wanted in HASHES.items():
        got = sha256(getattr(args, k).read_bytes()).hexdigest()
        if got != wanted:
            parser.error(f"{k} SHA-256 {got} differs from {wanted}")
    archive = subprocess.check_output(["git", "archive", REV, "research"], cwd=HERE.parents[1])
    report = {"revision": REV, "inputs": HASHES, "ran": []}
    with TemporaryDirectory() as folder:
        work = Path(folder)
        with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as src:
            src.extractall(work, filter="data")
        root = work / "research"
        original = hashes(root)
        runs = list(commands(args, work))
        assert len(runs) == 56
        for i, (directory, script, *params) in enumerate(runs, 1):
            label = f"{directory}/{script}"
            print(f"{i:02d} {label}", file=sys.stderr, flush=True)
            result = subprocess.run([sys.executable, "-B", script, *params], cwd=root / directory,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if result.returncode:
                sys.stderr.buffer.write(result.stdout)
                raise SystemExit(result.returncode)
            report["ran"].append(label)
        new = hashes(root)
        report["diff"] = {p: [original.get(p), new.get(p)] for p in sorted(original.keys() | new.keys())
                          if original.get(p) != new.get(p)}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
