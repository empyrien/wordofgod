"""Do matching sentences use names from equal-profile rows, beyond the prior pairs?"""

from collections import Counter, defaultdict
from itertools import combinations, product
import json, sys
from pathlib import Path
import numpy as np
from stage import read
from twins import PRIOR, load, profile, lookup
from exchange import glyphs, two_works, shuffled, DRAWS


def signed_difference(a, b):
    x, y = Counter(glyphs(a)), Counter(glyphs(b))
    return tuple(sorted((x - y).elements())), tuple(sorted((y - x).elements()))


def row_difference(a, b):
    v = tuple(signed_difference(u, w) for u, w in zip(a, b))
    return min(v, tuple((b, a) for a, b in v))


def gather(cache, rows):
    tags = defaultdict(list)
    for j, v in rows.items():
        for q, u in enumerate(v[2:], 2):
            tags["ال" + u].append((j, q))
    grams = {r: defaultdict(lambda: defaultdict(dict)) for r in (1, 2, 4)}
    counts = [Counter(), Counter()]
    for k, i, t in read(cache):
        if not k.startswith("BH"):
            continue
        w = t.split()
        for j, u in enumerate(w):
            if u not in tags:
                continue
            counts[int(k[-1] in "89")][u] += 1
            for r in (1, 2, 4):
                if r <= j < len(w) - r:
                    key = tuple(w[j - r : j] + w[j + 1 : j + 1 + r])
                    grams[r][key][u].setdefault(k, (k, i, j + 1))
    return grams, tags, counts


def summarize(grams, tags):
    edges = {}
    for d in grams.values():
        if len(d) < 2:
            continue
        for u, v in combinations(sorted(d), 2):
            if len(u) != len(v) or glyphs(u) == glyphs(v):
                continue
            loc = two_works(d[u], d[v])
            if not loc:
                continue
            for (a, c), (b, f) in product(tags[u], tags[v]):
                if c != f or a == b:
                    continue
                if a < b:
                    key = (a, b, c)
                    example = loc
                else:
                    key = (b, a, c)
                    example = loc[::-1]
                edges.setdefault(key, example)
    return edges


def calibration(diffs, keys, n):
    hits = np.zeros(DRAWS, dtype=np.int32)
    for d in diffs:
        ok = np.ones(DRAWS, dtype=bool)
        for u, v in d:
            if not u and not v:
                continue
            z = np.zeros(DRAWS, dtype=np.int32)
            for x in u:
                z += keys[x]
            for x in v:
                z -= keys[x]
            ok &= z == 0
        hits += ok
    return dict(
        mean=float(hits.mean()),
        tail=(1 + int((hits >= n).sum())) / (1 + DRAWS),
        histogram=sorted(Counter(map(int, hits)).items()),
    )


def stats(rows, edges, four, mats):
    omitted = {row_difference(rows[a], rows[b]) for a, b in [(17, 70), (31, 34)]}
    seen = {(a, b) for a, b, c in four}
    excluded_words = {tuple(sorted((rows[a][c], rows[b][c]))) for a, b, c in four}
    active = set()
    actual = set()
    examples = []
    known = []
    opp = set()
    for (a, b, c), loc in sorted(edges.items()):
        x, y = rows[a], rows[b]
        key = row_difference(x, y)
        if not any(u or v for u, v in key):
            continue
        extra = bool(
            {a, b} & PRIOR
            or key in omitted
            or (a, b) in seen
            or tuple(sorted((x[c], y[c]))) in excluded_words
        )
        if not extra:
            active.add(key)
            opp.add((a, b))
        if profile(x) != profile(y):
            continue
        if not extra:
            actual.add(key)
        (known if extra else examples).append(
            dict(rows=[a, b], closing=c - 1, forms=["ال" + x[c], "ال" + y[c]], location=loc)
        )
    controls = {k: calibration(active, z, len(actual)) for k, z in mats.items()}
    return dict(
        total_edges=len(edges),
        eligible_row_pairs=len(opp),
        differences=len(active),
        matches=len(actual),
        examples=examples,
        prior_or_excluded=known,
        controls=controls,
        conservative=max(v["tail"] for v in controls.values()),
    )


def run(cache):
    rows = load()
    grams, tags, counts = gather(cache, rows)
    e = {r: summarize(v, tags) for r, v in grams.items()}
    m, classes = lookup(rows)
    mats = {n: shuffled(n == "decades") for n in ("all", "decades")}
    out = {str(r): stats(rows, e[r], e[4], mats) for r in [1, 2, 4]}
    out["dictionary_counts"] = {
        k: {
            w: [counter[w] for counter in counts]
            for w in sorted(set(d) | {v[0] for v in d.values()})
        }
        for k, d in m.items()
    }
    out["classes"] = [
        dict(
            values=vec,
            rows=g,
            permutations=all(
                glyphs(x) == glyphs(y)
                for a, b in combinations(g, 2)
                for x, y in zip(rows[a], rows[b])
            ),
        )
        for vec, g in classes.items()
        if len(g) > 1
    ]
    return out


if __name__ == "__main__":
    out = run(sys.argv[1])
    Path(sys.argv[2]).write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    for r in ["4", "2", "1"]:
        print(
            r,
            out[r]["eligible_row_pairs"],
            out[r]["differences"],
            out[r]["matches"],
            out[r]["conservative"],
            out[r]["examples"][:2],
        )
