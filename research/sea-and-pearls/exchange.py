"""Enumerate all fixed frames and evaluate the date evidence descriptively."""

import argparse
import csv
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from itertools import chain, combinations
import json
from math import comb
from pathlib import Path
import re

from compare import HERE, SEAS, brl, paragraphs, pearl, works
from sources import inv

A, B = "BH00849", "BH08445"
DATES = re.compile(
    r"^(1[23]\d\d-(?:0[1-9]|1[0-2]))(?:-\d{1,2})? \[\d{4}-[A-Za-z]{3}(?:-\d{1,2})?\]$"
)


def month(r):
    m = DATES.fullmatch(r.get("Date", ""))
    return m[1] if m else ""


def emit(out, name, data):
    with (out / (name + ".csv")).open("w", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def scan(volumes, collection, meta):
    frames = []
    pivots = []
    ab = {}
    for x in chain(brl(volumes), works(collection)):
        k = x.key
        panel = k[:2] if k[:2] in ("BB", "BH") else "BRL"
        if k in (A, B):
            ab[k] = x
        offset = 0
        for n, w in paragraphs(x):
            if not SEAS.isdisjoint(w):
                for i, v in enumerate(w):
                    if v == "بحر" and w[i + 2 : i + 3] == ["لعل"]:
                        pivots.append(
                            dict(
                                panel=panel,
                                id=k,
                                paragraph=n,
                                start=i + 1,
                                inner=w[i + 1],
                                following=" ".join(w[i + 3 : i + 4]),
                            )
                        )
                    if i + 3 >= len(w):
                        continue
                    if v in SEAS and pearl(w[i + 2]):
                        shape = "sea_first"
                        s = i
                    elif w[i + 2] in SEAS and pearl(v):
                        shape = "pearl_first"
                        s = i + 2
                    else:
                        continue
                    prev = w[max(0, i - 3) : i]
                    cast = prev[-2:] == ["قذف", "من"] or prev == ["قذف", "لك", "من"]
                    end = offset + i + 4
                    after = x.w[end : end + 2]
                    continuation = x.w[end : end + 12]
                    # Keep coordinates through paragraph boundaries but never through a new work.
                    frames.append(
                        dict(
                            panel=panel,
                            id=k,
                            paragraph=n,
                            start=i + 1,
                            shape=shape,
                            sea=w[s],
                            noun=w[i + 2 if s == i else i],
                            x=w[i + 1],
                            y=w[i + 3],
                            before=" ".join(prev),
                            qadhafa=int(cast and shape == "sea_first"),
                            after=" ".join(after),
                            across=int(i + 6 > len(w) and len(after) == 2),
                            exact=int(after == ["ان", "اجمعها"]),
                            root=int(
                                len(after) == 2
                                and after[0] == "ان"
                                and after[1] in {"اجمعها", "اجمعوا"}
                            ),
                            in_my_name=continuation.index("باسمي") + 1
                            if "باسمي" in continuation
                            else 0,
                            month=month(meta.get(k, {})),
                        )
                    )
            offset += len(w)
        assert offset == len(x.w)
    return frames, pivots, ab


def date_data(keys, meta):
    keys = set(keys)
    c = Counter(month(meta[k]) for k in keys)
    unknown = c.pop("", 0)
    target = meta[A]["Date"]
    m = month(meta[A])
    n = sum(c.values())
    return dict(
        records=len(keys),
        month_or_day=n,
        other_dates=unknown,
        exact=sum(meta[k]["Date"] == target for k in keys),
        target_month=c[m],
        distinct_months=len(c),
        comparable_pairs=comb(n, 2),
        same_month_pairs=sum(comb(v, 2) for v in c.values()),
    )


def analyze(data):
    records = defaultdict(set)
    for r in data:
        records[r["x"], r["y"]].add(r["id"])
    same, switched = set(), set()
    swap_examples = []
    for (a, b), keys in sorted(records.items()):
        same.update(combinations(sorted(keys), 2))
        if a >= b:
            continue
        for x in sorted(keys):
            for y in sorted(records.get((b, a), ())):
                if x != y:
                    switched.add(tuple(sorted((x, y))))
                    swap_examples.append([a, b, x, y])
    return dict(
        occurrences=len(data),
        works=len({r["id"] for r in data}),
        pairs=len(records),
        same=sorted(same),
        swapped=sorted(switched),
        details=swap_examples,
    )


def coverage(allrows, panel, plain, shape):
    return [
        r
        for r in allrows
        if r["panel"] == panel
        and (not plain or r["sea"] == "بحر")
        and r["shape"] == shape
    ]


def run(volumes, collection, dest):
    meta = {k: r for k, r in inv.catalog(collection).items() if k.startswith("BH")}
    assert month(meta[A]) == month(meta[B]) == "1299-09"
    frames, pivots, ab = scan(volumes, collection, meta)
    dest.mkdir(exist_ok=True, parents=True)
    emit(dest, "frames", frames)
    emit(dest, "pivots", pivots)
    counts = {}
    for panel in ("BRL", "BB", "BH"):
        for shape in ("sea_first", "pearl_first"):
            for plain in (True, False):
                code = panel + "-" + shape + ("-plain" if plain else "-both")
                counts[code] = analyze(coverage(frames, panel, plain, shape))
    data = coverage(frames, "BH", True, "sea_first")
    keys = {r["id"] for r in data}
    dated_groups = {
        "inventory": set(meta),
        "published_text": {k for k, r, _ in inv.records(collection, "BH")},
        "period": {k for k, r in meta.items() if r["Period"] == meta[A]["Period"]},
        "period_BL": {
            k
            for k, r in meta.items()
            if r["Period"] == meta[A]["Period"] and "BLIB_" in r["Manuscripts"]
        },
        "volume": {k for k, r in meta.items() if r["Volume"] == meta[A]["Volume"]},
        "frame": keys,
        "cast": {r["id"] for r in data if r["qadhafa"]},
    }
    dates = {k: date_data(v, meta) for k, v in dated_groups.items()}
    repeated = {}
    for kind in ("same", "swapped"):
        pairs = counts["BH-sea_first-plain"][kind]
        comparable = [(x, y) for x, y in pairs if month(meta[x]) and month(meta[y])]
        repeated[kind] = dict(
            comparable=comparable,
            same_month=[
                (x, y) for x, y in comparable if month(meta[x]) == month(meta[y])
            ],
        )
    ma, mb = ab[A], ab[B]
    sm = SequenceMatcher(None, ma.w, mb.w, autojunk=False)
    size = sm.find_longest_match().size
    longest = [
        dict(a=ma.loc(i), b=mb.loc(j), length=size)
        for i in range(len(ma.w) - size + 1)
        for j in range(len(mb.w) - size + 1)
        if ma.w[i : i + size] == mb.w[j : j + size]
    ]
    fields = ["Date", "Period", "Recipient", "Volume", "Manuscripts", "Publications"]
    refs = {
        k: {x: re.sub("<[^>]+>", "", meta[k][x]).strip(" ,") for x in fields}
        for k in [A, B]
    }
    out = dict(
        targets=refs,
        dates=dates,
        comparisons=counts,
        repeat_dates=repeated,
        longest=longest,
    )
    (dest / "exchange.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    print("Frames", len(frames), "pivots", len(pivots))
    for k, v in counts.items():
        print(
            k,
            v["occurrences"],
            v["works"],
            v["pairs"],
            len(v["same"]),
            v["details"][:4],
        )
    print("Exact longest", longest[:4])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    ap = argparse.ArgumentParser()
    ap.add_argument("volumes", type=Path)
    ap.add_argument("collection", type=Path)
    ap.add_argument("--out", type=Path, default=HERE)
    o = ap.parse_args()
    run(o.volumes, o.collection, o.out)
