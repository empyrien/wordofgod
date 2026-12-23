"""Check the multiplicities independently from a local copy of Aqiqi and Lawson."""
from collections import Counter
import csv
from hashlib import sha256
import logging
from pathlib import Path
import re
import sys
import unicodedata

from pypdf import PdfReader

SOURCE = "972805cd07a9b7381c22f1d0f15d950d1b92984c80cad1a9c4fbddf5eca21d49"
HERE = Path(__file__).resolve().parent


def labels(filename):
    if sha256(filename.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Use the specified edition")
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    ref = PdfReader(filename)
    # The slide with the sequence in area V capitalizes its first 'Verse'.
    # Handle the runs in both areas by their own introductory words.
    labels, runs = {}, {}
    for slide in range(5, 15):
        t = " ".join(ref.pages[slide - 1].extract_text().split())
        if "following sequence:" in t:
            r = t.split("following sequence:", 1)[1].split(".", 1)[0]
            runs[slide] = [(int(i), int(n)) for i, n in
                           re.findall(r"verse\s*(\d+)[ ,]*\(x(\d+)\)", r, re.I)]
            t = t.replace(r, "")
        pairs = re.findall(r"Verse\s*([1-8]?)\s*\(x(\d+)\)", t)
        if not pairs:
            raise ValueError(f"No labels on {slide}")
        for v, multiplicity in pairs:
            key = (slide, int(v or 1))
            if key in labels:
                raise ValueError(f"Duplicate {key}")
            labels[key] = int(multiplicity)
        # This edition has right-to-left fragments stored in visual order.
        # Check counts of short groups on each slide, without deriving prose.
        chars = unicodedata.normalize("NFKC", t)[::-1]
        earth = len(re.findall("االرض|الارض|الأرض", chars))
        sky = len(re.findall("السموات|السماوات", chars))
        print("slide", slide, "types", len(pairs), "earth", earth, "heavens", sky)
        if earth != sky or earth != len(pairs) + {5: 1, 7: 3}.get(slide, 0):
            raise ValueError("Check the Arabic labels in this PDF extraction")
    if sorted(runs) != [12, 13]:
        raise ValueError("Sequence parsing failed")
    for slide, seq in runs.items():
        counts = Counter()
        for v, n in seq:
            counts[v] += n
        if dict(counts) != {v: value for (s, v), value in labels.items() if s == slide}:
            raise ValueError(f"Sequence contradicts labels on {slide}")
        print("Run check", slide, seq, sorted(counts.items()))
    return labels


def main():
    result = labels(Path(sys.argv[1]))
    with (HERE / "verses.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    printed = {(int(r["slide"]), int(r["number"])): int(r["multiplicity"]) for r in rows}
    if len(rows) != len(printed) or printed != result:
        raise ValueError("Labels mismatch")
    print("All", len(printed), "local type counts agree. Total", sum(result.values()))


if __name__ == "__main__":
    main()
