"""Independent scoring unit, earlier scan readings, and return to the fifth figure."""

import json
from pathlib import Path
from collections import Counter
import sys
from stock_links import change, equations, fit, expand
from between import sources, lookup, keys_at, FIG
from stock_read import dump, STEPS
from scope import HERE
from switches import read


def unique_fit(pairs):
    models = fit(pairs)
    groups = Counter()
    for i, pair in enumerate(pairs):
        groups[pair[0]] |= 1 << i

    def score(h):
        return sum(h & bits == bits for bits in groups.values())

    best = max((score(h), -size) for size, h in models)
    wins = [
        (h, parts) for (size, h), parts in models.items() if (score(h), -size) == best
    ]
    return dict(total=len(groups), score=best[0], models=[t for h, t in expand(wins)])


def manuscript():
    rows = (HERE.parent / "letter-points/witnesses.md").read_text().splitlines()
    cells = {}
    for row in rows:
        v = [s.strip() for s in row.strip("|").split("|")]
        if len(v) == 7 and v[0].isnumeric():
            cells[int(v[0]), 7] = v[2]
            cells[int(v[0]), 5] = v[5]
    assert len(cells) == 38
    r = json.loads((HERE / "stock-princeton.json").read_text())
    blind = {
        (j, c): s
        for j, a in enumerate(r["rows_9_to_19"], 9)
        for c, s in zip(r["lines"], a)
    }
    return cells, blind


def recheck(w, n, m, prior):
    pairs = equations(w, m)
    unweighted = unique_fit(pairs)
    excluding = unique_fit([e for e in pairs if e[0] != "ترف"])
    recorded = lookup(n, keys_at(n))
    runs = []
    for t in prior["solutions"]:
        predicted = {p: v + change(t, p) for p, v in m.items()}
        hits = lookup(predicted, keys_at(predicted))
        sizes = {r: len(lookup(predicted, keys_at(predicted, r))) for r in FIG}
        runs.append(
            dict(
                model=t,
                shares=tuple(predicted[5, c] for c in range(11, 4, -1)) == STEPS,
                count=len(hits),
                lost=sorted(set(recorded) - set(hits)),
                added=sorted(set(hits) - set(recorded)),
                by_figure=sizes,
            )
        )
    check = [
        (s, p, q, n[tuple(p)], n[tuple(q)])
        for s, p, q, _, before, after, _ in prior["links"]
        if not before and after
    ]
    return dict(per_word=unweighted, without_triple=excluding, links=check, models=runs)


def closing(cache):
    words = [
        "هياكلكم",
        "بالعدد الهاء",
        "بعدد الهاء",
        "بالعدد الها",
        "في هياكلكم تنظرون",
    ]
    result = {w: [] for w in words}
    for k, p, t in read(cache):
        if k != "BB00020":
            continue
        for w in words:
            pos = [
                i + 1
                for i in range(len(t.split()))
                if t.split()[i : i + len(w.split())] == w.split()
            ]
            if pos:
                result[w].append([p, pos])
    return result


def readers():
    marks = json.loads((HERE / "stock-marks.json").read_text())
    key = json.loads((HERE / "stock-key.json").read_text())
    keys = {r: {t: i for i, t in a.items()} for r, a in key.items()}
    out = {}
    for part in keys["east"]:
        a, b = [keys[r][part] for r in ("east", "west")]
        s, e = marks["east"][a][:2]
        u, v = marks["west"][b][:2]
        out[part] = [a, b, bool(s and u and min(e, v) - max(s, u) >= 5)]
    return out


def main(html, cache, out):
    _, w, n, _, m, p, q = sources(html)
    prior = json.loads((HERE / "stock-links.json").read_text())
    checks = {
        k: recheck(words, nums, m, prior[k])
        for k, words, nums in [("ocean", w, n), ("pi", p, q)]
    }
    old, blind = manuscript()
    cells = [
        [pos, s, base, x, number, letters, old[tuple(pos)], blind[tuple(pos)]]
        for pos, s, base, x, number, letters in prior["ocean"]["singletons"]
    ]
    for k, d in checks.items():
        for name in ["per_word", "without_triple"]:
            z = d[name]
            print(
                k,
                name,
                z["score"],
                z["total"],
                len(z["models"]),
                sorted({e for t in z["models"] for e in t})[:20],
            )
        print("grids")
        for t in d["models"]:
            print(
                t["model"][0][1],
                t["shares"],
                t["count"],
                t["lost"],
                t["added"],
                [j for j, i in t["by_figure"].items() if i == 19],
            )
    print(
        "clear",
        [sum(str(c[3]) == c[i] for c in cells) for i in (6, 7)],
        "baseline",
        sum(c[2] == c[4] for c in cells),
    )
    print("closure", closing(cache))
    print("accepted", [i for i, r in readers().items() if r[2]])
    dump(
        out / "stock-recheck.json",
        dict(grids=checks, princeton=cells, closure=closing(cache), readings=readers()),
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))
