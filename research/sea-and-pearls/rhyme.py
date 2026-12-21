"""Conditional association of the nearest same-rhyme words. See rhyme-plan.md."""

from collections import Counter, defaultdict
import argparse
import csv
from fractions import Fraction
from math import comb
import json
from pathlib import Path

from echoes import MARKERS
from sun import A, T, SUN, records, paragraphs, HERE, emit

FAMILIES = ({A, A[2:]}, {T, T[2:]})


def scan(vols, pi):
    with (HERE / "references.csv").open(encoding="utf8") as f:
        old = {
            r["id"]
            for r in csv.DictReader(f)
            if r["kind"] == "sun_inside" and r["panel"] == "BH"
        }
    anchors = set(MARKERS)
    cases = []
    first = set()
    for book in records(vols, pi):
        k = book.key
        p = k[:2] if k[0].isupper() else "BRL"
        for n, w in paragraphs(book):
            if anchors.isdisjoint(w):
                continue
            ran = [j for j, x in enumerate(w) if len(x) >= 4 and x.endswith("ان")]
            for a, b in zip(ran, ran[1:]):
                if b - a > 10:
                    continue
                for j in range(a + 1, b):
                    m = w[j]
                    if m not in anchors:
                        continue
                    cases.append(
                        dict(
                            panel=p,
                            id=k,
                            paragraph=n,
                            position=j + 1,
                            marker=m,
                            left=w[a],
                            right=w[b],
                            before=j - a,
                            after=b - j,
                            art_left=int(w[a].startswith("ال")),
                            art_right=int(w[b].startswith("ال")),
                            join=int(w[b - 1] == "و"),
                            first=int((k, m) not in first),
                            old=int(k in old),
                        )
                    )
                    first.add((k, m))
    return cases


def exact(rows, reverse=False, strata=True):
    x, y = FAMILIES[::-1] if reverse else FAMILIES
    partitions = defaultdict(list)
    hits = 0
    given = Counter()
    margin = Counter()
    for r in rows:
        if strata:
            cell = tuple(
                r[k] for k in ("before", "after", "art_left", "art_right", "join")
            )
        else:
            cell = ()
        lhs, rhs = r["left"] in x, r["right"] in y
        partitions[cell].append((lhs, rhs))
        if lhs:
            given[r["right"]] += 1
        margin[r["right"]] += 1
        hits += lhs and rhs
    dist = Counter({0: Fraction(1)})
    expectation = Fraction(0)
    movable = 0
    for items in partitions.values():
        total = len(items)
        count = sum(lhs for lhs, _ in items)
        avail = sum(b for _, b in items)
        expectation += Fraction(count * avail, total)
        movable += 0 < count < total and 0 < avail < total
        if not count or not avail:
            continue
        den = comb(total, count)
        nxt = Counter()
        for j in range(max(0, count + avail - total), min(count, avail) + 1):
            chance = Fraction(comb(avail, j) * comb(total - avail, count - j), den)
            for z, v in dist.items():
                nxt[z + j] += v * chance
        dist = nxt
    assert sum(dist.values()) == 1 and hits in dist
    assert sum(k * v for k, v in dist.items()) == expectation
    tail = sum(v for k, v in dist.items() if k >= hits)

    def top(c):
        return sorted(c.items(), key=lambda v: (-v[1], v[0]))[:5]

    return dict(
        n=len(rows),
        starts=sum(given.values()),
        ends=sum(margin[v] for v in y),
        joint=hits,
        mismatched_articles=sum(
            r["left"] in x and r["right"] in y and r["art_left"] != r["art_right"]
            for r in rows
        ),
        moving_strata=movable,
        expected=float(expectation),
        tail=float(tail),
        exact_tail=str(tail),
        top_after=top(given),
        top_overall=top(margin),
    )


def run(vols, pi, dest):
    cases = scan(vols, pi)
    dest.mkdir(exist_ok=True, parents=True)
    emit(dest, "rhyme-sites", cases)
    results = {}
    for p in ("BH", "BB", "AB", "BRL", "BH-remaining"):
        data = [
            r
            for r in cases
            if r["panel"] == p.split("-")[0] and (p != "BH-remaining" or not r["old"])
        ]
        for m in MARKERS:
            sites = [r for r in data if r["marker"] == m]
            for rev in (False, True):
                selected = [r for r in sites if r["first"]]
                result = dict(
                    first=exact(selected, rev),
                    all_sites=exact(sites, rev),
                    coarse=exact(selected, rev, False),
                )
                if m == SUN and p == "BH":
                    print(
                        "reverse" if rev else "forward",
                        result["first"],
                        result["coarse"]["tail"],
                    )
                results[p + "_" + m + ("_drop" if rev else "_add")] = result
    (dest / "rhyme.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser()
    parser.add_argument("volumes", type=Path)
    parser.add_argument("collection", type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    run(args.volumes, args.collection, args.out)
