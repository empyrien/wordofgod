"""Compare recitation patterns after fixing the first title and related heading cues."""

from volumes import load, save, mark, official, documents
from recite import location, summarize
from collections import defaultdict
import numpy as np
import sys


def ordered_titles(d):
    return [t for w in d.paragraphs.values() for a, _, _ in w if (t := mark(a))]


def matched(D, rows, paths, rng, mode):
    index = {r["pin"]: r for _, r in rows if r}
    groups = defaultdict(list)
    w = {}
    for k, r in index.items():
        place = location(D, r, -1)
        if not place:
            continue
        w[k] = place[-1]
        h = ordered_titles(D[k])
        f = r["first"][0] == 1
        g = (h[0], f)
        if mode == "second":
            g += ((h[1] if len(h) > 1 else None),)
        elif mode == "language":
            g += (r["code"],)
        groups[g].append(k)
    slots = [p for g in groups.values() for p in g]
    vocabulary = {a: i for i, a in enumerate(sorted(set(w.values())))}
    n = 10000
    words = np.array([vocabulary[w[k]] for k in slots])
    draws = np.tile(words.astype(np.int16), (n, 1))
    size = {}
    variant = {}
    for ids in groups.values():
        at = [slots.index(k) for k in ids]
        for k in ids:
            size[k] = len(ids)
            variant[k] = len({w[q] for q in ids})
        if len(ids) > 1:
            draws[1:, at] = rng.permuted(draws[1:, at], axis=1)
    out = []
    vals = np.zeros((n, 7), np.int32)
    target = "انت الله الله ربنا ربنا الله هو ربك".split()
    for path in paths:
        if not all(k in w for k in path[:6]):
            continue
        route = (
            path[:8] if len(path) >= 8 and all(k in w for k in path[:8]) else path[:6]
        )
        ids = [slots.index(k) for k in route]
        a, b, c, d, e, f = draws[:, ids[:6]].T
        weak = (b == c) & (d == e)
        exact = weak & (b == f) & (a != b) & (a != d) & (b != d)
        eq = draws[:, ids] == np.array(
            [vocabulary.get(t, -1) for t in target[: len(route)]]
        )
        vals[:, :3] += np.column_stack([exact, weak, np.all(eq[:, :6], axis=1)])
        if len(route) == 8:
            vals[:, 3:] += np.column_stack(
                [exact, weak, np.all(eq[:, :6], axis=1), np.all(eq, axis=1)]
            )
        out.append(
            dict(
                start=path[0],
                positions=len(route),
                options=[size[k] for k in route],
                variant=[variant[k] for k in route],
            )
        )
    return vals, out


def main(src, folder, xhtml):
    D = documents(src, folder)
    D.update(official(xhtml))
    books = load("volumes-records.json.gz")
    study = load("volume-neighbors.json")
    trials = {}
    res = {}
    for mode in ["first", "second", "language"]:
        rng = np.random.default_rng(551094)
        total = np.zeros((10000, 7), np.int32)
        entries = []
        for g, panel in books.items():
            for b, rows in panel.items():
                v, observations = matched(D, rows, study[g]["walks"], rng, mode)
                total += v
                entries.extend(observations)
        res[mode] = dict(routes=entries, results=summarize(total))
        trials[mode] = total.tolist()
        print(
            mode,
            [(v["observed"], v["p"]) for v in res[mode]["results"]],
            next(q for q in entries if q["start"] == "DA-925141755"),
        )
    save("conditional.json", res)
    save("conditional-trials.json.gz", trials)


if __name__ == "__main__":
    main(*sys.argv[1:])
