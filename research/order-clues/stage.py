"""Extract the pinned text locally. Keep every paragraph, including openings."""

import sys
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "partial-inventory"))
from inventory import normalize, paragraphs, records


def make(folder):
    for k, _, raw in records(folder):
        for i, t in enumerate(paragraphs(raw), 1):
            s = normalize(t)
            if s:
                yield k, i, s


def read(cache):
    with open(cache, encoding="utf8") as f:
        for row in f:
            k, n, s = row.rstrip().split("\t")
            yield k, int(n), s


if __name__ == "__main__":
    counts = Counter()
    with open(sys.argv[2], "w", encoding="utf8") as out:
        for k, i, s in make(Path(sys.argv[1])):
            print(k, i, s, file=out, sep="\t")
            counts[k[:2]] += len(s.split())
    print(counts)
