"""Retain marker gaps, boundaries, competing orientations and all complete readings."""

from materials import documents, load, save
from volumes import mark
from language import nearby, packet
from interior import scramble
from itertools import chain, product
import sys


def evidence(d, targets):
    coords = {
        (p, j + 1): i
        for i, (p, j) in enumerate(
            (p, j) for p, row in d.paragraphs.items() for j in range(len(row))
        )
    }
    seq = [coords[p, j] for p, j in targets]
    gaps = [b - a - 1 for a, b in zip(seq, seq[1:])]
    first, last = targets[0][0], targets[-1][0]
    oneword = []
    runs = []
    last_key = None
    for p, j in targets:
        oneword.append([d.word(p, j), d.word(p, j + 1)])
        i = j
        row = d.paragraphs[p]
        while i < len(row) and mark(row[i][0]):
            i += 1
        if last_key != (p, i):
            runs.append([d.word(p, i), d.word(p, i + 1)])
            last_key = (p, i)
    segment = [
        d.word(p, j)
        for p, row in d.paragraphs.items()
        if first <= p <= last
        for j in range(len(row))
        if seq[0] < coords[p, j + 1] < seq[-1]
    ]
    signs = []
    for u in range(len(segment)):
        word = segment[u][-1]
        if (
            word.removeprefix("و") in {"هذا", "ذا"}
            and u + 2 < len(segment)
            and [s[-1] for s in segment[u + 1 : u + 3]] == ["ما", "نزل"]
        ):
            signs.append(segment[u][:3])
        if word in {"بسمي", "باسمي", "بسم", "بسمه", "بنام"} and segment[u][2] == 1:
            signs.append(segment[u][:3])
    return dict(
        pin=d.k,
        points=targets,
        gaps=gaps,
        max_gap=max(gaps),
        one_paragraph=first == last,
        possible_breaks=signs,
        individual=oneword,
        runs=runs,
    )


def audit(d1, d2):
    def ngrams(d):
        w = [v[0] for r in d.paragraphs.values() for v in r]
        return set(zip(*(w[j:] for j in range(5))))

    return len(ngrams(d1) & ngrams(d2))


def main(src, folder, work):
    docs = documents(src, folder)
    led = load("aligned-records.json.gz")
    cases = []
    for name, n in [("pronoun/bounded", "5"), ("all/bounded", "4")]:
        for c in led[name][n]:
            for (k, a), (v, b) in product(c["first"], c["second"]):
                if k == v:
                    continue
                d, e = evidence(docs[k], a), evidence(docs[v], b)
                cases.append(
                    dict(
                        key=k + "/" + v,
                        values=c["values"],
                        first=d,
                        second=e,
                        span_19=max(d["max_gap"], e["max_gap"]) <= 19,
                        same_paragraph=d["one_paragraph"] and e["one_paragraph"],
                        clean=not (d["possible_breaks"] or e["possible_breaks"]),
                        shared_fives=audit(docs[k], docs[v]),
                    )
                )
    seen = set()
    items = []
    results = {}
    for entry in cases:
        x, y = entry["first"], entry["second"]
        print(entry["key"], x["gaps"], y["gaps"], entry["clean"], entry["shared_fives"])
        for kind in ["individual", "runs"]:
            a, b = x[kind], y[kind]
            if len(a) != len(b):
                results[entry["key"] + "/" + kind] = "different number of columns"
                continue
            for c, d, role in [(a, b, "ab"), (b, a, "ba")]:
                key = entry["key"] + "/" + kind + "/" + role
                points = list(chain.from_iterable(zip(c, d)))
                z = [value for value, _ in points]
                side = [value for _, value in points]
                if not all(z):
                    results[key] = "missing word"
                    continue
                if not 6 <= len(z) <= 10:
                    results[key] = "short"
                    continue
                w = tuple(t[-1] for t in z)
                if w in seen:
                    results[key] = "duplicate"
                    continue
                seen.add(w)
                results[key] = "read"
                for lab, t in [
                    ("ordered", z),
                    ("shuffled", scramble(z)),
                    (
                        "neighbor" if all(side) else "reversed",
                        side if all(side) else z[::-1],
                    ),
                    ("prose", nearby(docs, z, len(z))),
                ]:
                    items.append((key, lab, t))
    print("reads", len(items))
    save(
        "align-read.json",
        dict(pairs=cases, coverage=results, blind=packet(work, "align", items, 176581)),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
