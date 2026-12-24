"""How many undated tablets have firmly dated neighbours in a manuscript that runs in order of date?

python3 -B neighbours.py COLLECTION

An unplanned count, made after the study. It dates nothing. For each manuscript volume with 20 or more plainly dated
tablets, take up to two dated tablets of another month before and after each tablet, no more than 15 places away.
A volume is called orderly if their median misses its own dated tablets by one year or less (median).
"""
from collections import defaultdict
from pathlib import Path
from statistics import median
import re, sys

sys.dont_write_bytecode = True
import common as C  # noqa: E402

rows = C.tablets(sys.argv[1])
published = {line.split(",")[0] for line in open(Path(__file__).with_name("predictions.csv"), encoding="utf-8")}
plain = lambda p: rows[p]["kind"] == "plain"
order = defaultdict(list)
for p, r in rows.items():
    for mark in C.sigla(r["row"]["Manuscripts"]):
        v = C.volumes(mark)
        if v:
            order[v.pop()].append(([x.zfill(8) for x in re.split(r"(\d+)", mark)], p))
orderly, near = set(), defaultdict(list)
for v, places in order.items():
    places.sort(); miss = []
    for i, (_, p) in enumerate(places):
        month = (rows[p]["y"], rows[p]["m"]) if plain(p) else None; got = []
        for step in (-1, 1):
            j, n = i + step, 0
            while 0 <= j < len(places) and n < 2 and abs(j - i) <= 15:
                o = places[j][1]
                if o != p and plain(o) and (rows[o]["y"], rows[o]["m"]) != month:
                    got.append(rows[o]["t"]); n += 1
                j += step
        if got and plain(p):
            miss.append(abs(median(got) - rows[p]["t"]))
        elif got and rows[p]["kind"] == "none":
            near[p].append((v, len(got), max(got) - min(got)))
    if sum(plain(p) for _, p in places) >= 20 and miss and median(miss) <= 1:
        orderly.add(v)
reach = {p for p, l in near.items() if any(v in orderly and n >= 3 and spread <= 3 for v, n, spread in l)}
print(len(orderly), "orderly volumes")
print(len(reach), "undated tablets there have at least three such neighbours within three years of each other")
print(len(reach & published), "of these already have an interval from wording")
