"""Bounded error at all choices of four cuts within the matched titles.
Also include exact numeric alignment using loose spelling of kull shay.
"""

import sys
from collections import Counter, defaultdict
import numpy as np
from book_titles import heads, title_set
from kawthar import load
from remaining import reword
from circle_text import conjunctions
from stage import normalize
from nine_cuts import Queries, CUTS, FOCUS, parts, hexid
from number_lookup import write
from positions import val


def join(a, b, delta):
    # Matching within delta on the first entry brackets every eligible
    # candidate without choosing any in advance.
    order = np.argsort(b[:, 0], kind="stable")
    keys = b[order, 0]
    lo = np.searchsorted(keys, a[:, 0] - delta)
    hi = np.searchsorted(keys, a[:, 0] + delta, side="right")
    counts = hi - lo
    x = np.repeat(np.arange(len(a)), counts)
    if not len(x):
        return
    y = order[lo[x] + np.arange(len(x)) - (np.cumsum(counts) - counts)[x]]
    for i in range(1, 4):
        use = np.abs(a[x, i] - b[y, i]) <= delta
        x = x[use]
        y = y[use]
    for i, j in zip(x, y):
        yield int(i), int(j)


def rows(text, p, e, rule):
    for r in range(p + 1, e + 1):
        w = reword(conjunctions(normalize(text[r - 1])).split(), rule)
        for j in range(len(w) - 3):
            z = w[j : j + 4]
            if all(val(x) > 0 for x in z):
                yield r, j + 1, z


def compare(c, p, labels, q, w):
    b = np.array([[val(s) for s in word] for r, j, word in w], np.int32)
    subset = q.chapters[c]
    samples = []
    hist = defaultdict(Counter)
    for ci, cut in enumerate(CUTS):
        a = q.vectors(cut, subset)
        for i, j in join(a, b, 5):
            z = subset[i]
            raw = q.words[z]
            groups = parts(raw, cut)
            r, u, word = w[j]
            delta = tuple(map(int, b[j] - a[i]))
            assert tuple(val(x) - val(y) for x, y in zip(word, groups)) == delta
            diff = max(map(abs, delta))
            strict = not set(raw) & set(word) and all(x != y for x, y in zip(word, groups))
            flags = ["all"]
            if strict:
                flags.append("strict")
            if ci == FOCUS:
                flags += ["focus"] + (["strict_focus"] if strict else [])
            if q.edges[z]:
                flags += ["end"] + (["strict_end"] if strict else [])
            if 0 < diff and sum(bool(x) for x in delta) == 1:
                flags += ["one"] + (["strict_one"] if strict else [])
            for s in flags:
                hist[s][diff] += 1
            if diff <= 2 or strict or "focus" in flags or "end" in flags or "one" in flags:
                samples.append([q.starts[z], cut, r, u, delta, hexid(word), flags])
    return dict(
        q=c,
        heading=p,
        sets=labels,
        body=len(b),
        starts=len(subset),
        opportunities=len(b) * len(subset) * 56,
        counts={s: [h[i] for i in range(6)] for s, h in hist.items()},
        cases=samples,
    )


def run(main, uth, full, folder, qpath):
    h, text = heads(folder)
    end = {p: e for p, e, g, i, n in h}
    scheme = title_set(h, qpath)
    pairs = defaultdict(list)
    for g, rows_in in scheme.items():
        for c, p in rows_in:
            pairs[(c, p)].append(g)
    out = {
        "method": "Enumerate every matching title pair in the literal, wider, and uncertain lists. Compare target minus source at each cut. Bins are disjoint by maximum absolute error from 0 to 5. One means a single discrepant field. Strict requires no shared word or corresponding identical string. All strict, single-discrepancy, focus and chapter-final cases and those within 2 are listed. Coordinates refer to the stated spacing policy, excluding title paragraphs."
    }
    for f, p, lab in [(main, full, "simple"), (uth, uth, "uthmani")]:
        q = Queries(load(f, p, lab)[0])
        out[lab] = {}
        for rule in ("source", "space", "word"):
            cases = [
                compare(c, v, tag, q, list(rows(text, v, end[v], rule)))
                for (c, v), tag in pairs.items()
            ]
            out[lab][rule] = cases
            print(
                lab,
                rule,
                [
                    (label, sum(sum(item["counts"].get(label, [])) for item in cases))
                    for label in ("all", "strict", "strict_focus", "strict_end", "strict_one")
                ],
            )
    return out


if __name__ == "__main__":
    write(run(*sys.argv[1:6]), sys.argv[6])
