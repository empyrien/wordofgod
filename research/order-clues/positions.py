"""Enumerate first, last and middle letters in the pre-existing name-part list."""

import sys, json
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from stage import ROOT, read
from predict import COMPONENTS

sys.path.insert(0, str(ROOT / "equal-names"))
from partners import val


def screen(s):
    w = s.replace(" ", "")
    return w[0] + w[-1] + w[len(w) // 2] if len(w) % 2 else None


def sum202(s):
    return val(s.replace(" ", "")) == 202


def subset(rows):
    keys = ["".join(x) for x in permutations("عدم")]
    matches = [x for x in rows if screen(x) == "عدم"]
    return dict(
        all=len(rows),
        odd=sum(screen(x) != None for x in rows),
        seven=sum(len(x.replace(" ", "")) == 7 for x in rows),
        n202=sum(map(sum202, rows)),
        positions={k: sorted(s for s in rows if screen(s) == k) for k in keys},
        length7=sorted(s for s in matches if len(s.replace(" ", "")) == 7),
        sum202=sorted(s for s in matches if sum202(s)),
        joint=sorted(s for s in matches if len(s.replace(" ", "")) == 7 and sum202(s)),
    )


def analyze(cache):
    vocab = set(COMPONENTS)
    names = sorted(vocab | {" ".join(p) for p in product(vocab, repeat=2)})
    counts = {"BB": Counter(), "BH": Counter()}
    for k, n, t in read(cache):
        w = t.split()
        for i, s in enumerate(w):
            if s in vocab:
                counts[k[:2]][s] += 1
                if i and w[i - 1] in vocab:
                    counts[k[:2]][w[i - 1] + " " + s] += 1
    result = {"components": len(vocab), "unrestricted": subset(names)}
    for a, c in counts.items():
        result[a] = subset(sorted(c))
        result[a]["hit_counts"] = {s: c[s] for s in sorted(c) if screen(s) == "عدم"}
    return result


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(
        json.dumps(analyze(sys.argv[1]), indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )
