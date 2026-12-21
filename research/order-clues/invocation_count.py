"""Variable-length chains beginning with the first word of a chapter. Only
the first source group can receive an extra charge. Preserve the published
inventory and separately score the altered line read in INBA 6007C."""

from collections import defaultdict, Counter
import sys
from chapter_ends import Chapter, index
from end361 import hexid, qrows, collected
from positions import val
from circle_text import BASMALA
from remaining import blocks, READINGS
from kawthar import load
from number_lookup import write

CHARGE = len(BASMALA.replace(" ", ""))
LITERAL = sum(val(s) for s in BASMALA.split())
assert (CHARGE, LITERAL) == (19, 786)
NOTE = ("BB00083", 21)


def totals(q):
    out = []
    for c, z in q.items():
        n = len(z.w)
        m = sum(map(len, z.w))
        a = c not in (1, 9)
        out.append([c, n, m, z.x[-1], n + 4 * a, m + CHARGE * a, z.x[-1] + LITERAL * a])
    return out


def empty():
    return dict(
        unrestricted=Counter(),
        strict=Counter(),
        chapters=Counter(),
        checked=0,
        sites=[],
        distinct=defaultdict(set),
    )


def score(d, k, r, w, lookup):
    u = list(map(val, w))
    n = len(u)
    for b in range(4, n + 1):
        if min(u[b - 4 : b]) <= 0:
            continue
        d["checked"] += 1
        for c, i, j, e in lookup.get((u[b - 1], u[b - 2]), ()):
            start = c.at.get(c.x[i] - u[b - 3])
            if not start:
                continue
            # Last three regular groups matched. The first group starts at 0.
            edges = [e, j, i, start]
            for h in range(b - 4, -1, -1):
                if u[h] <= 0:
                    break
                diff = u[h] - c.x[start]
                if diff == 0 or c.c not in (1, 9) and (abs(diff) <= 38 or diff == LITERAL):
                    reversed_cuts = edges[::-1]
                    src = c.w[:e]
                    tgt = w[h:b]
                    blocks0 = [
                        "".join(src[x:y]) for x, y in zip([0] + reversed_cuts, reversed_cuts)
                    ]
                    assert [val(x) + (diff if l == 0 else 0) for l, x in enumerate(blocks0)] == u[
                        h:b
                    ]
                    if diff == LITERAL:
                        blocks0[0] = BASMALA.replace(" ", "") + blocks0[0]
                        src = BASMALA.split() + src
                    d["unrestricted"][diff] += 1
                    if not set(src) & set(tgt) and all(x != y for x, y in zip(blocks0, tgt)):
                        d["strict"][diff] += 1
                        d["distinct"][diff].add(hexid(tgt))
                        if e == c.n:
                            d["chapters"][diff] += 1
                        d["sites"].append(
                            [
                                c.c,
                                c.pos(e - 1)[0],
                                e,
                                reversed_cuts[:-1],
                                diff,
                                k,
                                r,
                                h + 1,
                                b - h,
                                hexid(tgt),
                                e == c.n,
                            ]
                        )
                start = c.at.get(c.x[start] - u[h])
                if not start:
                    break
                edges.append(start)


def amend(w):
    items = [j for j, a in enumerate(w) if a == "باقيا" and w[j - 1] == "انت"]
    assert len(items) == 1
    i = items[0]
    return w[:i] + ["كنت"] + w[i:]


def pack(z):
    z["distinct"] = {i: len(h) for i, h in z["distinct"].items()}
    return z


def render(q, paths):
    out = {"chapter_counts": totals(q)}
    for rule in READINGS:
        counts = defaultdict(empty)
        extra = empty()
        vocabulary = {val(x) for k, i, w in blocks(paths, rule) for x in w}
        vocabulary.discard(-1)
        vocabulary.add(val("كنت"))
        tab = index(q, vocabulary)
        for k, r, w in blocks(paths, rule):
            if (k, r) == NOTE:
                score(extra, k, r, amend(w), tab)
            score(counts[k[:2]], k, r, w, tab)
        out[rule] = {g: pack(z) for g, z in counts.items()}
        out[rule]["variant_line_only"] = pack(extra)
        print(
            rule, [(k, len(d["sites"]), d["chapters"]) for k, d in counts.items()], extra["sites"]
        )
        del tab
    return out


def run(main, uth, full, *paths):
    d = {
        "detail": "Sura, words, letters, sum in the base text and with the invocation where applicable. For each comparison the charge is target minus regular source at the first block, other blocks fixed, always starting at chapter word one. 786 treats a literal invocation as part of block one. Source and target use ordinary written counts. Unrestricted counts shared text too. Strict excludes any word overlap and corresponding equal strings. Cases list chapter, last verse number, total source words before charge, interior cut points, charge, record, paragraph, first target word, target length, SHA-256 prefix, completeness. Variant line is a sensitivity calculation only on one paragraph inserting كنت where seen in INBA6007C. This is not a new transcript of the entire paragraph."
    }
    for f, p, lab in [(main, full, "simple"), (uth, uth, "uthmani")]:
        q = load(f, p, lab)[0]
        chapters = {c: Chapter(c, w, ends) for c, w, ends, _ in collected(qrows(q))}
        d[lab] = render(chapters, paths)
    return d


if __name__ == "__main__":
    write(run(*sys.argv[1:7]), sys.argv[7])
