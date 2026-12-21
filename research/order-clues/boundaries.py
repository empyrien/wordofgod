"""Measure maximal Quran matches without choosing the most suggestive cut."""

import sys, re, math
from collections import defaultdict, Counter
from pathlib import Path
from hashlib import sha256
from itertools import combinations, groupby
import numpy as np

from stage import read, normalize
from circle_text import quran, conjunctions, printlist, BASMALA, PLATES, ALT
from cells import normalized_source
from number_lookup import table, write
from lookup_score import ANIMAL


def works(cache, extra, other):
    yield from read(cache)
    yield from read(extra)
    raw = Path(other).read_bytes()
    assert sha256(raw).hexdigest() == ANIMAL
    for j, p in enumerate(re.split(r"(?m)^#", raw.decode().split("#META#Header#End#", 1)[1]), 1):
        text = normalize(p)
        if text:
            yield "JA", j, text


def without(x):
    return x[1:] if len(x) > 1 and x[0] == "و" else x


def bare(s):
    return without(s[0]), *s[1:]


def source(full):
    start = defaultdict(list)
    for key, t in full.items():
        if key.split(".")[0] != "1" and key.endswith(".1") and t[:4] == BASMALA.split():
            t = t[4:]
        w = tuple(t)
        for j in range(len(w) - 2):
            start[bare(w[j : j + 3])].append((w, j))
    return start


def opportunities(start):
    counts = defaultdict(Counter)
    fixed = set()
    for rows in start.values():
        for w, j in rows:
            n = 0
            for p in range(j, len(w)):
                n += len(w[p])
                if n > 21:
                    break
                if p - j < 2 or n < 18:
                    continue
                x = w[j : p + 1]
                if x == tuple(BASMALA.split()):
                    continue
                for y in [x, bare(x)]:
                    width = len("".join(y))
                    if 18 <= width <= 20 and y not in fixed:
                        counts[len(y)][width] += 1
                        fixed.add(y)
    return dict(sorted(counts.items()))


def find(w, start):
    # Emit maximal intervals only, track intersecting ones for diagnostics.
    ans = []
    edge = 0
    for i in range(len(w) - 2):
        cand = start.get((without(w[i]), w[i + 1], w[i + 2]))
        if not cand:
            continue
        size = 0
        attachments = set()
        for q, j in cand:
            n = 3
            while i + n < len(w) and j + n < len(q) and w[i + n] == q[j + n]:
                n += 1
            if n > size:
                size = n
                attachments.clear()
            if n == size:
                attachments.add(q[j] != without(q[j]))
        if i + size <= edge:
            continue
        crossing = i < edge
        if crossing:
            ans[-1][-1] = True
        edge = i + size
        ans.append([i, tuple(w[i:edge]), attachments == {True}, crossing])
    return ans


def locate(paths):
    cache, extra, simple, other, external = paths
    q = quran(simple, "simple")
    index = source(q)
    opp = opportunities(index)
    dec = defaultdict(list)

    def group(cat, vals):
        for i, t in vals.items():
            dec[bare(tuple(t.split()))].append(cat + str(i))

    group("pi", printlist(cache))
    group("alt", ALT)
    group("q", normalized_source(q))
    group("plate", PLATES)
    group("post", {i: conjunctions(normalize(t)) for i, n, t in table(external)})
    group("invocation", {1: BASMALA})
    # Add the common readings that were also reviewed with the 20 and the album.
    group(
        "extra",
        {
            1: "فرحين بما اتاهم من فضله",
            2: "هنالك الولاية لله الحق",
            3: "الملك يومئذ الحق للرحمن",
            4: "لله ملك السماوات والارض",
        },
    )
    labels = defaultdict(list)
    for y, cats in dec.items():
        s = "".join(y).translate(str.maketrans("ؤئة", "ويه"))
        labels[s].extend(cats)
    rows = defaultdict(list)
    known = defaultdict(list)
    for k, n, t in works(cache, extra, other):
        if k == "BB00032":
            continue
        a = k[:2]
        w = conjunctions(t).split()
        for j, x, only, cross in find(w, index):
            key = "".join(bare(x)).translate(str.maketrans("ؤئة", "ويه"))
            if key in labels:
                known[a].append((labels[key], k, n, j + 1, len("".join(x))))
            else:
                rows[a].append((k, n, j + 1, x, only, cross))
    return opp, rows, known


def fisher(a, b, c, d):
    m = a + c
    den = math.comb(a + b + c + d, m)
    return (
        sum(math.comb(a + b, i) * math.comb(c + d, m - i) for i in range(a, min(a + b, m) + 1))
        / den
    )


def poisson_tail(counts, opp, raw=False):
    total = sum(v[19] for v in counts.values())
    dist = np.array([1.0])
    exp = 0
    for w, g in sorted(counts.items()):
        opportunities = opp[w]
        p = 1 / 3 if raw else opportunities[19] / sum(opportunities.values())
        for _ in range(sum(g.values())):
            dist = np.convolve(dist, [1 - p, p])
            exp += p
    return dict(
        observed=total, expected=round(exp, 6), upper=float(format(dist[total:].sum(), ".10g"))
    )


def lengths(spans):
    return Counter(len("".join(x)) for x in spans)


def measures(rows, n, opp):
    data = [(x, only, cross) for k, p, j, x, only, cross in rows if len(x) >= n]
    uniq = set(x for x, _, _ in data)
    tally = defaultdict(Counter)
    group = defaultdict(set)
    for x, only, _ in data:
        if not only:
            continue
        base = bare(x)
        if len("".join(base)) in (18, 19):
            group[base].add(x != base)
    for x in uniq:
        length = len("".join(x))
        if 18 <= length <= 20:
            tally[len(x)][length] += 1

    def table(cases):
        return [
            sum(len("".join(x)) == k and t == v for x, t in cases)
            for k in [18, 19]
            for v in [{True}, {False}]
        ]

    abcd = table(group.items())
    reps = lengths(x for x, _, _ in data)
    return uniq, dict(
        unique=len(uniq),
        occurrences=len(data),
        intersecting=sum(cross for x, b, cross in data),
        histogram={k: v for k, v in sorted(lengths(uniq).items()) if k <= 40},
        occurrences18to20=[reps[i] for i in range(18, 21)],
        by_width={a: [tally[a][k] for k in range(18, 21)] for a in sorted(tally)},
        corrected=poisson_tail(tally, opp),
        flat=poisson_tail(tally, opp, True),
        waw=dict(
            counts=abcd,
            both=sum(len(v) > 1 for v in group.values()),
            upper=float(format(fisher(*abcd), ".10g")),
        ),
    )


def cluster(rows, proof):
    results = []
    for (k, i), g in groupby(rows, key=lambda t: t[:2]):
        chosen = []
        for _, _, j, x, y, z in g:
            if len("".join(x)) == 19 and (not chosen or j >= chosen[-1][0] + len(chosen[-1][1])):
                chosen.append([j, x, z])
        if len(chosen) >= 3:
            results.append([k, i, [j for j, x, z in chosen], len(set(x for j, x, z in chosen))])
            if proof:
                print("run", k, i, " / ".join(" ".join(x) for j, x, z in chosen), file=proof)
    return results


def analyze(paths, proof):
    opp, rows, known = locate(paths)
    out = dict(opportunity={n: [c[i] for i in range(18, 21)] for n, c in opp.items()})
    byn = {}
    common = {}
    for n in (3, 4):
        byn[n] = {}
        distinct = {}
        for k in sorted(rows):
            distinct[k], byn[n][k] = measures(rows[k], n, opp)
        common[n] = {
            a + "_" + b: [len(distinct[a] & distinct[b]), lengths(distinct[a] & distinct[b])[19]]
            for a, b in combinations(distinct, 2)
        }
    out["span_counts"] = byn
    out["common"] = common
    out["clusters"] = {k: cluster(v, proof) for k, v in sorted(rows.items())}
    out["exclusions"] = {
        k: Counter(t for row in v for t in row[0]) for k, v in sorted(known.items())
    }
    out["post_BH"] = [t for t in known["BH"] if any(z.startswith("post") for z in t[0])]
    tests = byn[3]["BH"]
    p1, p2 = tests["corrected"]["upper"], tests["waw"]["upper"]
    out["Holm_length_then_waw"] = [
        min(1, max(p1, min(p1, p2) * 2)),
        min(1, max(p2, min(p1, p2) * 2)),
    ]
    if proof:
        for k, i, j, x, o, c in rows["BH"]:
            if len("".join(x)) == 19:
                print("BH19", k, i, j, o, c, " ".join(x), file=proof)
    return out


if __name__ == "__main__":
    proof = open(sys.argv[7], "w", encoding="utf8") if len(sys.argv) > 7 else None
    write(analyze(sys.argv[1:6], proof), sys.argv[6])
    if proof:
        proof.close()
