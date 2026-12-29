"""Conjunction robustness and competing possessor pairs, following exchange-connectors-plan.md.
python3 -B connectors.py RAW OLDER QURAN SIMPLE BRL OUT PRIVATE
"""

import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from exchange import CUE, LINKS, MY, THY, lcs
from invocations import tag
from sahar import KEY, books, prayer, write

ENDINGS = (MY, THY, "ه", "نا", "كم", "هم")
BARE = "∅"


def normalize(s):
    return s[:-1] + "ء" if s.endswith(("ئ", "ؤ")) else s


@lru_cache(maxsize=131072)
def parse(u):
    if len(u) < 3 or len(u) > 15:
        return ()
    for e in ENDINGS:
        if u.endswith(e):
            base = normalize(u[: -len(e)])
            return tuple(
                (s, e) for s in dict.fromkeys((base, base.removeprefix("و"))) if 2 <= len(s) <= 12
            )
    return ()


def possible(w, i):
    u = w[i]
    a = parse(u)
    options = (1, 2) if i + 2 < len(w) and w[i + 1] in LINKS else (1,)
    for step in options:
        b = parse(w[i + step])
        if not b:
            continue
        for x, e in a:
            for y, r in b:
                if x == y and e != r:
                    yield (e, r), x, i + step
                    break
            else:
                continue
            break
        if step == 2 and w[i + 1] == "عند":
            x = normalize(u.removesuffix("ة") + "ت" if u.endswith("ة") else u)
            for y, r in b:
                if r == THY and y in (x, x.removeprefix("و")):
                    yield (BARE, r), y, i + 2
                    break


def runs(hits, limit):
    groups = []
    for a in hits:
        if groups and a[0] <= groups[-1][-1][1]:
            continue
        if not groups or (
            a[0] - groups[-1][-1][0] > 8 if limit == "near" else a[0] != groups[-1][-1][1] + 1
        ):
            groups.append([])
        groups[-1].append(a)
    return groups


def analyze(p, f, w, ref, allruns, bridges, counts, private):
    ix = [i for i, t in enumerate(w) if t != "و"]
    v = [w[i] for i in ix]
    by = defaultdict(list)
    for j in range(len(ix) - 1):
        for (x, y), base, k in possible(v, j):
            r = ref(ix[j])
            if r != ref(ix[k]):
                continue
            by[r, x, y].append((j, k, base))
    okay = defaultdict(list)
    for (r, x, y), hits in sorted(by.items()):
        pr = prayer(r) if p == KEY else 0
        panel = "prayer7" if p == KEY and pr == 7 else p[:2]
        for m in ("near", "continuous"):
            cs = counts[panel, m, x, y]
            for g in runs(hits, m):
                j, k = g[0][0], g[-1][1]
                names = [a[2] for a in g]
                d = len(set(names))
                cs["longest"] = max(cs["longest"], len(g))
                cs["max_types"] = max(cs["max_types"], d)
                cs["pairs"] += len(g)
                cs["doubles"] += int(d >= 2)
                if d < 3:
                    continue
                mark = next(
                    (
                        j - b
                        for b in range(j - 1, max(-1, j - 4), -1)
                        if v[b] in CUE and ref(ix[b]) == r
                    ),
                    0,
                )
                cs["runs"] += 1
                cs["guided"] += int(mark > 0)
                seps = [v[b + 1 : c] for (_, b, _), (c, _, _) in zip(g, g[1:])]
                raw = [w[ix[b] + 1 : ix[c]] for (_, b, _), (c, _, _) in zip(g, g[1:])]
                # Keep the first unjoined word between each pair separately, as in the original search.
                mid = [t for z in seps for t in z]
                first = [z[0] for z in seps if z]
                prefix = [
                    a
                    for a, _, _ in g
                    if a >= 2
                    and v[a - 2 : a] in (["ما", "لي"], ["وما", "لي"])
                    and ref(ix[a - 2]) == r
                ]
                detached = sum(
                    ix[a] > 0 and w[ix[a] - 1] == "و" and ref(ix[a] - 1) == r for a, _, _ in g
                )
                row = [
                    p,
                    f,
                    pr,
                    r,
                    m,
                    x,
                    y,
                    ix[j] + 1,
                    ix[k] + 1,
                    len(g),
                    d,
                    mark,
                    len(prefix),
                    detached,
                    len(first),
                    len(mid),
                    len(set(mid)),
                    tag(" ".join(mid)),
                ]
                allruns.append(row)
                private.append(
                    row
                    + [
                        " ".join(w[max(0, ix[j] - 4) : ix[k] + 4]),
                        " · ".join(" ".join(z) for z in raw),
                        " ".join(first),
                        " ".join(mid),
                    ]
                )
                okay[r, m, x, y].append((j, k, names))
    for (r, m, x, y), items in sorted(okay.items()):
        for j, k, a in items:
            for q, s, b in okay.get((r, m, y, x if x != BARE else MY), []):
                if not (0 < q - k <= 250):
                    continue
                both = set(a) & set(b)
                bridge = v[k + 1 : q]
                bridges.append(
                    [
                        p,
                        r,
                        m,
                        x,
                        y,
                        ix[j] + 1,
                        ix[k] + 1,
                        ix[q] + 1,
                        ix[s] + 1,
                        len(both),
                        lcs(a, b),
                        int(any(c in CUE for c in bridge)),
                        len(bridge),
                        tag(" ".join(bridge)),
                    ]
                )


def main(raw, older, quran, simple, brl, out, priv):
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    allruns = []
    bridges = []
    private = []
    counts = defaultdict(Counter)
    for p, f, l, w, ref in books(raw, older, quran, simple, brl):
        analyze(p, f, w, ref, allruns, bridges, counts, private)
    ks = "pairs longest max_types doubles runs guided".split()
    write(
        out,
        "connector-totals",
        "panel mode initial final " + " ".join(ks),
        [[*k, *(z[h] for h in ks)] for k, z in sorted(counts.items())],
    )
    cols = "work family prayer paragraph mode initial final first last length distinct directive mali free_waw between gaps types digest"
    write(out, "connector-runs", cols, sorted(allruns))
    write(
        priv, "connector-reading", cols + " excerpt separate initial_words stream", sorted(private)
    )
    write(
        out,
        "connector-turns",
        "work paragraph mode initial final first left right last shared lcs make length digest",
        sorted(bridges),
    )
    assert any(row[0] == KEY and row[5] == BARE and row[9] == 18 for row in allruns), [
        r[:11] for r in allruns if r[0] == KEY and r[2] == 7
    ]
    assert any(row[0] == "BH03655" and row[9] >= 3 for row in allruns)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
