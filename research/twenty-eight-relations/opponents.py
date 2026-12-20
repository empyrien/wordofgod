"""Three negative coordinations, a form noticed AFTER the ending screen."""

from collections import Counter, defaultdict
from itertools import combinations
import sys

from names import dump, inputs, panel, write
from lines import DEF
from shared_lines import order

FOCUS = dict(zip("الغافلين المشركين الظالمين".split(), "HIO"))
PRONOUN = "الذين"


def negative(w, i, j):
    return any(
        t == "ولا" or (t == "و" and k + 1 < j and w[k + 1] == "لا")
        for k, t in enumerate(w[i + 1 : j], i + 1)
    )


def collect(x, counts, corpus, hits):
    p = panel(x)
    words = x.w
    stats = counts[p]
    stats["works"] += 1
    row = [
        (i, "ال" + m[1]) for i, t in enumerate(words) if t.endswith("ين") and (m := DEF.fullmatch(t))
    ]
    focal = [(i, z) for i, z in enumerate(row) if z[1] in FOCUS]
    stats.update(FOCUS[z] for _, (_, z) in focal)
    for h, (ix, (i, s)) in enumerate(focal):
        for m, (jx, (j, t)) in enumerate(focal[h + 1 :], h + 1):
            if j - i >= 40 or x.at[j][0] != x.at[i][0]:
                break
            if s == t:
                continue
            for kx, (k, u) in focal[m + 1 :]:
                if k - i > 40 or x.at[k][0] != x.at[i][0]:
                    break
                if u in (s, t):
                    continue
                code = FOCUS[s] + FOCUS[t] + FOCUS[u]
                neg = int(negative(words, i, j)) + int(negative(words, j, k))
                positions = (i, j, k)
                before = [words[z - 1] if x.at[z][1] > 1 else "" for z in positions]
                stats[code] += 1
                stats["neg" + str(neg)] += 1
                near = [
                    q
                    for q in range(max(0, i - 40), min(k + 41, len(words)))
                    if x.at[q][0] == x.at[i][0] and words[q].endswith("الذين")
                ]
                hits.append(
                    (
                        p,
                        x.key,
                        x.refs(positions),
                        code,
                        k - i,
                        j - i - 1,
                        k - j - 1,
                        neg,
                        int(kx - ix == 2),
                        x.refs(near),
                        " ".join(before),
                    )
                )
    for (i, s), (j, t), (k, u) in zip(row, row[1:], row[2:]):
        if max(j - i, k - j) > 6 or x.at[i][0] != x.at[k][0]:
            continue
        group = (s, t, u)
        if len(set(group)) < 3 or PRONOUN in group:
            continue
        neg = int(negative(words, i, j)) + int(negative(words, j, k))
        loc = x.refs([i, j, k])
        corpus[p, neg, tuple(sorted(group))].append((x.key, loc, group, j - i - 1, k - j - 1))


def compute(it):
    counts = defaultdict(Counter)
    corpus = defaultdict(list)
    hits, examples, matches, criteria = [], [], [], defaultdict(Counter)
    for x in it:
        collect(x, counts, corpus, hits)
    for (p, n, group), lst in corpus.items():
        d = criteria[p, n]
        d["types"] += 1
        d["occurrences"] += len(lst)
        authors = {q[0] for q in lst}
        if n == 2:
            for k, loc, cols, g1, g2 in lst:
                examples.append((p, k, loc, " ".join(cols), g1, g2, len(authors)))
        if len(authors) < 2:
            continue
        d["reused"] += 1
        seen = set()
        for (a, m, v, _, _), (b, t, w, _, _) in combinations(lst, 2):
            if a == b:
                continue
            kind = order(v, w)
            d[kind] += 1
            seen.add(kind)
            if n == 2:
                matches.append(
                    (
                        p,
                        " ".join(group),
                        a,
                        m,
                        " ".join(v),
                        b,
                        t,
                        " ".join(w),
                        kind,
                        int(set(group) == set(FOCUS)),
                    )
                )
        d.update(["types_" + key for key in seen])
    write(
        "opponent-terms.csv",
        "panel id at order span gap1 gap2 negative_links consecutive pronoun modifiers",
        hits,
    )
    write("negative-triples.csv", "panel id at terms gap1 gap2 records", examples)
    write("negative-returns.csv", "panel terms id1 at1 words1 id2 at2 words2 order focal", matches)
    fields = "types occurrences reused same reverse other types_same types_reverse types_other"
    write(
        "negative-summary.csv",
        "panel negatives " + fields,
        [(*k, *(v[col] for col in fields.split())) for k, v in criteria.items()],
    )
    dump("opponents.json", counts)


if __name__ == "__main__":
    compute(inputs(sys.argv[1:]))
