"""Freeze independent readings and compare overlap before discussing an interpretation."""

from materials import load, save
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
import sys


def pages(work, labels, out="page"):
    for k in (1, 2):
        rows = sum(
            [(work / f"{lab}-{k}.tsv").read_text().splitlines() for lab in labels], []
        )
        assert len(set(x.split("\t")[0] for x in rows)) == len(rows)
        Random(21100 + k).shuffle(rows)
        (work / f"{out}{k}.tsv").write_text("\n".join(rows) + "\n")


def ratings(work, files, store):
    items = {}
    for group in files:
        for code, row in load(work / (group + "-key.json"))["items"].items():
            assert code not in items
            items[code] = dict(batch=group, **row, judgments=[])
    for stem in store:
        lines = (work / stem).read_text().splitlines()
        codes = set()
        for line in lines:
            q, g, a, b, note = line.split("\t", 4)
            g, a, b = int(g), int(a), int(b)
            assert q not in codes and note and 0 <= g <= 3
            assert (g <= 1 and a == b == 0) or (
                g >= 2 and 1 <= a <= b <= len(items[q]["loci"])
            ), (q, g, a, b)
            codes.add(q)
            items[q]["judgments"].append([g, a, b, note])
        assert codes == set(items)
    return items


def evaluate(items):
    counts = defaultdict(Counter)
    for label, row in items.items():
        u, v = row["judgments"]
        c = counts[row["role"]]
        n = len(row["loci"])
        c["total"] += 1
        for i, r in enumerate((u, v)):
            c[f"full{i + 1}"] += int(r[1:3] == [1, n])
        lo, hi = max(u[1], v[1]), min(u[2], v[2])
        if lo > hi:
            lo = hi = 0
        both = hi - lo + 1 if lo else 0
        row["overlap"] = [lo, hi]
        c["full_both"] += int(both == n)
        c["one_short_both"] += int(both == n - 1)
        c["minimum_2_each_side"] += int(
            lo >= 1 and lo <= n // 2 - 1 and hi >= n // 2 + 2
        )
    return counts


def write_result(work, files, store, out):
    items = ratings(work, files, store)
    summary = evaluate(items)
    save(out, dict(results=summary, items=items))
    print(summary)


def validate(path):
    a = load(path)
    expected = {k: v.pop("overlap") for k, v in a["items"].items()}
    assert evaluate(a["items"]) == a["results"]
    assert expected == {k: v["overlap"] for k, v in a["items"].items()}


if __name__ == "__main__":
    work = Path(sys.argv[1])
    labels = ["explore", "reserve"]
    pages(work, labels)
    write_result(work, labels, ["assess1.tsv", "assess2.tsv"], "names-readings.json")
    validate("names-readings.json")
