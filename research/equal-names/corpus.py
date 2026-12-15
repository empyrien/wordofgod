"""Normalize the pinned, public research collection locally. The cache is private."""

import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "partial-inventory"))
from inventory import normalize, paragraphs, records  # noqa: E402


def sample(folder):
    drop = set((ROOT / "two-names" / "exposed.txt").read_text().splitlines())
    drop.update(["BB00003", "BB00005", "BB00016"])
    raw = {k: v for k, _, v in records(folder) if k not in drop}
    seen = set()
    for author in ["BB", "BH"]:
        for part in ["train", "reserve"]:
            for k in sorted(raw):
                if k[:2] != author or (k[-1] in "89") != (part == "reserve"):
                    continue
                for n, p in enumerate(paragraphs(raw[k]), 1):
                    if n == 1:
                        continue
                    t = normalize(p)
                    h = hashlib.sha256(t.encode()).digest()
                    if not t or h in seen:
                        continue
                    seen.add(h)
                    yield k, n, part, t


if __name__ == "__main__":
    with Path(sys.argv[2]).open("w", encoding="utf-8") as out:
        for pin, n, part, text in sample(Path(sys.argv[1])):
            print(pin, n, part, text, sep="\t", file=out)
