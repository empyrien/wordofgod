"""Disjoint book panels and name similarities. See volumes-plan.md."""

from materials import catalog, documents, family, LEX, load, save, val, stable, HELD
from mirrors import editions, SKIP
from segmentation import official
from read_streams import lang
from refrain_exact import vector
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import re
import sys
import numpy as np

W = sorted(LEX)
BAGS = np.array([vector(t) for t in W])
V = np.array([val(t) for t in W])
TO = {w: i for i, w in enumerate(W)}


def mark(t):
    if t in LEX:
        return t
    if t.startswith("و") and t[1:] in LEX:
        return t[1:]
    return None


def profile(d):
    positions = [
        (p, i, t[0]) for p, row in d.paragraphs.items() for i, t in enumerate(row)
    ]
    words = [t for p, i, t in positions]
    hits = [(p, i, s) for p, i, t in positions if (s := mark(t))]
    if not hits:
        return None
    return dict(
        pin=d.k,
        code=lang(words),
        n=d.letters,
        titles=sorted({s for p, i, s in hits}),
        first=hits[0][:2],
        quote="انتهي" in words,
    )


def aqa(c):
    g = {f"AQA{i}": defaultdict(list) for i in range(1, 8)}
    for k, r in c.items():
        if not k.startswith("BH"):
            continue
        for t in re.sub("<[^>]+>", "", r["Publications"]).split(","):
            m = re.fullmatch(r"(AQA[1-7])#(\d+)(x?)(?: p\.\d+[ab]?(x?))?", t.strip())
            if m:
                book, num, a, b = m.groups()
                g[book][int(num)].append((k, bool(a or b)))
    return {
        b: {
            str(i): rows.get(i, [])
            for i in range(21 if b == "AQA1" else 1, max(rows) + 1)
        }
        for b, rows in g.items()
    }


def build(D, folder, xhtml):
    c = catalog(Path(folder))
    raw = {"aqa": aqa(c), "prayers": editions(folder)}
    excluded = (
        set(HELD)
        | SKIP
        | set(
            map(
                family,
                load("ratios.json")["reserve/main"]["hybrid"]["cases"][0]["works"],
            )
        )
    )
    used = set(excluded)
    contents = set()
    reasons = defaultdict(Counter)
    out = {}

    def take(k, d, cl, fs):
        if fs & used:
            reasons[cl]["family"] += 1
            return None
        sig = stable(" ".join(x[0] for row in d.paragraphs.values() for x in row))
        if sig in contents:
            reasons[cl]["duplicate"] += 1
            return None
        used.update(fs)
        contents.add(sig)
        v = profile(d)
        reasons[cl]["used" if v else "no_title"] += 1
        return v

    for label, panel in raw.items():
        result = {}
        for book, rows in panel.items():
            trace = []
            for pos, items in rows.items():
                v = None
                if len(items) != 1:
                    reasons[book]["hole"] += 1
                else:
                    k, x = items[0]
                    if x or k not in D or D[k].marked:
                        reasons[book]["partial_or_missing"] += 1
                    else:
                        v = take(k, D[k], book, {family(k)})
                trace.append((pos, v))
            result[book] = trace
        out[label] = result
    addresses = defaultdict(set)
    for k, r in c.items():
        if k.startswith("BH"):
            for z in re.findall(r"bahai[.]org/r/(\d+)[^>]*>BRL_DA#", r["Publications"]):
                addresses[z].add(family(k))
    # The pinned edition parser keeps all document addresses. The earlier
    # official() helper collapses duplicates and is insufficient to preserve holes.
    from official_openings import parse

    published = official(xhtml)
    trace = []
    for ids, paragraphs in parse(xhtml):
        pin = "DA-" + ids[0]
        fs = set().union(*(addresses[z] for z in ids))
        if pin not in published:
            reasons["DA"]["duplicate"] += 1
            v = None
        else:
            D[pin] = published[pin]
            v = take(pin, D[pin], "DA", fs)
            if v:
                v["families"] = sorted(fs)
        trace.append((ids[0], v))
    out["official"] = {"DA": trace}
    assert len(trace) == 876
    return out, reasons


def incidence(rows):
    present = np.zeros((len(rows), len(W)), dtype=np.int32)
    for i, d in enumerate(rows):
        present[i, [TO[t] for t in d["titles"]]] = 1
    return present


def dice(present, labels):
    count = present.sum(axis=1)
    den = count[:, None] + count
    if labels is None:
        matches = present @ present.T
    else:
        matches = np.zeros_like(den)
        for bag in collision_groups(labels, singleton=True):
            y = present[:, bag].sum(axis=1)
            matches += np.minimum(y[:, None], y)
    return matches, den


def collision_groups(labels, singleton=False):
    g = defaultdict(list)
    for i, n in enumerate(labels):
        g[n].append(i)
    return [tuple(xs) for xs in g.values() if len(xs) > 1 or singleton]


def walk(terms, scores):
    nearest = {}
    paths = []
    for i, r in enumerate(terms):
        options = [j for j in range(len(terms)) if j != i and scores[i, j] > 0]
        if not options:
            continue
        m = max(scores[i, j] for j in options)
        winners = [j for j in options if scores[i, j] == m]
        if len(winners) == 1:
            nearest[i] = winners[0]
    for i in range(len(terms)):
        trail = []
        while i not in trail:
            trail.append(i)
            if i not in nearest:
                break
            i = nearest[i]
        paths.append(trail)
    return nearest, paths


def check_neighbors(panel):
    total = {}
    long = []
    changes = []
    lists = {}
    for book, trace in panel.items():
        pos, rows = zip(*[(i, r) for i, (k, r) in enumerate(trace) if r])
        a = incidence(rows)
        old, den = dice(a, None)
        new, _ = dice(a, V)
        assert np.all(new >= old)
        points = {}
        for tag, m in [("literal", old), ("number", new)]:
            score = 2 * m / den
            near, paths = walk(rows, score)
            counts = Counter()
            counts["works"] = len(rows)
            counts["has_next"] = sum(i + 1 in pos for i in pos)
            counts["unique"] = len(near)
            counts["ambiguous"] = sum(
                int((score[i] > 0).sum() > 1) for i in range(len(rows))
            ) - len(near)
            counts["longest"] = max(map(len, paths))
            for i, j in near.items():
                counts["next"] += int(pos[j] == pos[i] + 1)
                counts["either"] += int(abs(pos[i] - pos[j]) == 1)
                assert Fraction(int(m[i, j]), int(den[i, j])) > max(
                    [Fraction(0)]
                    + [
                        Fraction(int(m[i, q]), int(den[i, q]))
                        for q in range(len(rows))
                        if q not in (i, j)
                    ]
                )
            total.setdefault(book, {})[tag] = counts
            points[tag] = near
            lists.setdefault(book, {})[tag] = [
                [rows[i]["pin"], rows[j]["pin"], int(m[i, j]), int(den[i, j])]
                for i, j in near.items()
            ]
            if tag == "number":
                long.extend([[rows[i]["pin"] for i in z] for z in paths if len(z) >= 6])
        for i, j in points["number"].items():
            if abs(pos[i] - pos[j]) != 1 or points["literal"].get(i) == j:
                continue
            x, y = rows[i], rows[j]
            matches = [
                (u, v, val(u), sorted(u) == sorted(v))
                for u in x["titles"]
                for v in y["titles"]
                if val(u) == val(v) and u != v
            ]
            changes.append(
                [
                    book,
                    x["pin"],
                    y["pin"],
                    pos[j] - pos[i],
                    int(old[i, j]),
                    int(new[i, j]),
                    matches,
                ]
            )
    long.sort(key=lambda a: (-len(a), stable("/".join(a))))
    return dict(counts=total, extra=changes, walks=long), lists


def main(src, folder, xhtml):
    D = documents(src, folder)
    panels, reasons = build(D, folder, xhtml)
    save("volumes-records.json.gz", panels)
    out = {"inventory": reasons}
    all_edges = {}
    for name, p in panels.items():
        res, edges = check_neighbors(p)
        out[name] = res
        all_edges[name] = edges
        print(
            name,
            len(res["extra"]),
            len(res["walks"]),
            [
                (b, v["number"]["works"], v["number"]["longest"])
                for b, v in res["counts"].items()
            ],
        )
    save("volume-neighbors.json", out)
    save("volume-links.json.gz", all_edges)


if __name__ == "__main__":
    main(*sys.argv[1:])
