"""Commit the missing slot predictions before retrieving the surrounding passage."""

from collections import defaultdict, Counter
import sys
from stage import read
from positions import val
from circle_text import conjunctions, joined
from number_lookup import write

X = "الله او توحدون وتكبرون".split()
Y = "الله او تقدسون وتكبرون".split()


def run(cache):
    assert X[:2] == Y[:2] and X[-1] == Y[-1]
    assert val(joined(" ".join(X))) == 1231 and val(joined(" ".join(Y))) == 1377
    g = 2 * val("".join(X[:2]))
    assert g == val(Y[2]) - val(X[2]) == 146
    targets = [val(X[2]) - g, val(Y[2]) + g]
    counts = defaultdict(Counter)
    refs = defaultdict(list)
    for k, i, t in read(cache):
        if k[:2] != "BB" or k == "BB00004":
            continue
        w = conjunctions(t).split()
        for j, u in enumerate(w):
            if len(u) != 6 or not (u.startswith("ت") and u.endswith("ون")):
                continue
            c = counts[u]
            c["any"] += 1
            a = j > 0 and w[j - 1] == "او"
            b = j + 1 < len(w) and w[j + 1] == "وتكبرون"
            c["after"] += a
            c["before"] += b
            c["both"] += a and b
            if val(u) in targets and len(refs[u]) < 3:
                refs[u].append([k, i, j + 1])
    return dict(
        gap=g,
        targets=targets,
        grammar_right="الله",
        sizes={
            z: sum(c[z] > 0 for c in counts.values()) for z in ("any", "after", "before", "both")
        },
        known={s[2]: [val(s[2]), dict(counts[s[2]])] for s in [X, Y]},
        solutions={
            str(n): [[u, dict(counts[u]), refs[u]] for u in sorted(counts) if val(u) == n]
            for n in targets
        },
    )


if __name__ == "__main__":
    write(run(sys.argv[1]), sys.argv[2])
