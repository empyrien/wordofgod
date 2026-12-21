"""Find repeated catalogued sequences without skipping a hole in either copy."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import re
import sys
from materials import catalog, documents, save, family


def refs(folder):
    groups = defaultdict(lambda: defaultdict(list))
    unclear = Counter()
    for k, r in catalog(Path(folder)).items():
        for u in re.sub("<[^>]+>", "", r["Manuscripts"]).split(","):
            s = u.strip()
            if not s.startswith("INBA"):
                continue
            m = re.fullmatch(
                r"INBA(\d+)[:.](\d+)([a-w]?)(?:\.(\d+))?(?:-\d+)?([?x]*)", s
            )
            if not m:
                unclear[k[:2]] += 1
                continue
            v, p, s, t, part = m.groups()
            groups[int(v)][int(p), s, int(t or 0)].append((k, bool(part)))
    return groups, unclear


def traces(raw, D):
    book = {}
    for v, rows in sorted(raw.items()):
        hits = Counter(family(k) for units in rows.values() for k, _ in units)
        pages = []
        for (p, s, t), units in sorted(rows.items()):
            token = None
            status = "ambiguous"
            if len(units) == 1:
                k, part = units[0]
                if k not in D or part or D[k].marked:
                    status = "partial/unavailable"
                elif hits[family(k)] != 1:
                    status = "repeated"
                else:
                    token = k
                    status = "eligible"
            pages.append([p, s, t, token, status])
        book[v] = pages
    return book


def document_set(rows, mode):
    return {
        (k if mode == "pin" else family(k)): i
        for i, (_, _, _, k, status) in enumerate(rows)
        if k
    }


def runs(first, second, mode, limit):
    a = document_set(first, mode)
    b = document_set(second, mode)
    common = set(a) & set(b)
    result = []
    trail = []
    prev = None
    for k in sorted(common, key=a.get):
        x, y = a[k], b[k]
        linked = prev and (a[prev] + 1, b[prev] + 1) == (x, y)
        if linked and limit:
            linked = (
                first[x][0] - first[x - 1][0] <= limit
                and second[y][0] - second[y - 1][0] <= limit
            )
        if not linked:
            if trail:
                result.append(trail)
            trail = []
        trail.append([k, first[x][:4], second[y][:4]])
        prev = k
    if trail:
        result.append(trail)
    return sorted(result, key=lambda x: -len(x))


def describe(data):
    return dict(
        shared=sum(map(len, data)),
        consecutive=sum(len(r) - 1 for r in data),
        chains=sum(len(r) >= 2 for r in data),
        longest=max(map(len, data), default=0),
    )


def main(src, folder):
    D = documents(src, folder)
    raw, unclear = refs(folder)
    book = traces(raw, D)
    stats = {int(v): Counter(r[-1] for r in items) for v, items in book.items()}
    pool = {k: v for k, v in book.items() if stats[k]["eligible"]}
    print(len(book), len(pool), unclear, flush=True)
    counts = {}
    other = {}
    for (a, x), (b, y) in combinations(pool.items(), 2):
        data = runs(x, y, "family", 0)
        if not data:
            continue
        name = f"{a}-{b}"
        counts[name] = {
            m + str(lim): describe(runs(x, y, m, lim))
            for m in ["pin", "family"]
            for lim in [0, 4]
        }
        if (a, b) not in [(19, 32), (36, 71)] and counts[name]["pin0"]["longest"] >= 4:
            other[name] = [r for r in runs(x, y, "pin", 0) if len(r) >= 4]
            print("also", name, counts[name], flush=True)
    used = set()
    anchors = {}
    summary = {}
    for a, b, x1, x2, y1, y2 in [
        (19, 32, 0, 399, 0, 10000),
        (36, 71, 1, 160, 155, 334),
    ]:
        tag = f"{a}-{b}"

        def limit(v, start, end):
            return [
                [p, s, t, k if k and family(k) not in used else None, q]
                for p, s, t, k, q in book[v]
                if start <= p <= end
            ]

        x, y = limit(a, x1, x2), limit(b, y1, y2)
        chart = {
            m + str(lim): runs(x, y, m, lim)
            for m in ["pin", "family"]
            for lim in [0, 4]
        }
        anchors[tag] = chart
        summary[tag] = {item: describe(series) for item, series in chart.items()}
        print(tag, summary[tag], flush=True)
        for r in chart["family0"]:
            used.update(t[0] for t in r)
    out = dict(
        citations=stats,
        missing=unclear,
        books=len(book),
        eligible=len(pool),
        pairs=counts,
        benchmarks=summary,
        additional={tag: [len(q) for q in pieces] for tag, pieces in other.items()},
    )
    save("witnesses.json", out)
    save(
        "witnesses-traces.json.gz",
        dict(volumes=book, benchmarks=anchors, additional=other),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
