"""Written after the test was scored. How consistent is each author, and how firm is the miss?

python3 after.py
"""
import collections
import csv
import json
import random
from math import comb

from score import HERE, norm, reading, units

P = {r["id"]: r for r in csv.DictReader(open(HERE / "passages.csv", encoding="utf-8"))}
both = set(reading("reading-1.tsv", P)[0]) & set(reading("reading-2.tsv", P)[0])
bb = sorted(units(both, P, "BB"))
tested = list(csv.DictReader(open(HERE / "tested.csv", encoding="utf-8")))
QUOTED = {(a, norm(h)) for a, h in (("ع", "علم"), ("ب", "بون"), ("ب", "نبو"), ("د", "دنو"))}  # the saying on ‘abd


def repeated(rows):
    where = collections.defaultdict(set)
    for t, l, h in rows:
        where[l, h].add(t)
    return sum(len(where[l, h]) > 1 for _, l, h in rows)


def shuffled(rows, rounds=9999):
    """Deal the heads again inside each text, keeping apart heads that begin with their letter."""
    rng, real, got = random.Random(1), repeated(rows), []
    groups = collections.defaultdict(list)
    for i, (t, l, h) in enumerate(rows):
        groups[t].append(i)
    for _ in range(rounds):
        new = list(rows)
        for idx in groups.values():
            heads = [rows[i][2] for i in idx]
            rng.shuffle(heads)
            for i, h in zip(idx, heads):
                new[i] = rows[i][0], rows[i][1], h
        got.append(repeated(new))
    return {"units": len(rows), "repeated": real, "mean_when_dealt_again": round(sum(got) / rounds, 1),
            "p": (1 + sum(g >= real for g in got)) / (rounds + 1)}


def upper(k, n):
    lo, hi = k / n, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if sum(comb(n, i) * mid ** i * (1 - mid) ** (n - i) for i in range(k + 1)) > .05:
            lo = mid
        else:
            hi = mid
    return hi


def power(n, need, rate):
    return sum(comb(n, i) * rate ** i * (1 - rate) ** (n - i) for i in range(need, n + 1))


free = [u for u in bb if (u[1], u[2]) not in QUOTED]
plainer = [u for u in free if u[2][0] != u[1]]
n, k = len(tested), sum(int(r["in_bab_key"]) for r in tested)
kinds = collections.defaultdict(set)
for _, l, h in bb:
    kinds[l].add(h)
out = {
    "bab_all": shuffled(bb),
    "bab_without_the_saying_on_abd": shuffled(free),
    "bab_heads_with_another_initial": shuffled(plainer),
    "bab_different_heads_per_letter": {l: len(v) for l, v in sorted(kinds.items(), key=lambda x: -len(x[1]))},
    "bab_units_beginning_with_their_letter": sum(h[0] == l for _, l, h in bb),
    "upper_95_for_bahaullah": round(upper(k, n), 3),
    "power_if_the_key_were_right": {str(r): round(power(n, 9, r), 2) for r in (.3, .4, .5, .6)},
    "without_the_saying_of_shaykh_ahmad": {"units": sum(r["head"] != "تمام" for r in tested), "texts": len({r["text"] for r in tested if r["head"] != "تمام"}),
                                          "hits": sum(int(r["in_bab_key"]) for r in tested if r["head"] != "تمام")},
    "bahaullah_repeated_in_another_text": repeated([(r["text"], r["letter"], r["head"]) for r in tested]),
}
(HERE / "after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(out, ensure_ascii=False))
