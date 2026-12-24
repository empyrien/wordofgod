"""Describe the hits and make the blind reading kit.

python3 -B kit.py WORKDIR

Writes candidates.csv (with where every unit stands), blind-kit.csv and blind-kit-key.json. The kit shows only
the 28 letters, so that its four kinds of item look alike. The written forms are in candidates.csv.
"""

import csv
import json
from pathlib import Path
import random
import sys

from analyse import GROUPS, HELD_OUT, HERE, overlapping, rows
from texts import ABJAD, Texts

WORDS = ("W", "Pw", "Kw", "Gw")
SEED = 20261221


def main():
    work = Path(sys.argv[1])
    rng, texts = random.Random(SEED), Texts(work)
    found = json.loads((HERE / "hits.json").read_text())
    limits = json.loads((HERE / "thresholds.json").read_text())
    candidates = [dict(r, kind="hit") for r in found["hits"]]
    if len(candidates) < 12:
        candidates += [dict(r, kind="below the threshold") for r in found["three_highest_below_threshold"]]
    items = []
    with open(HERE / "candidates.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("kind group rule direction text fold score threshold units share_in_running_text as_written letters places".split())
        for r in candidates:
            written, letters = texts.read(r["group"], r["places"])
            where = " ".join(":".join(str(x) for x in texts.where(r["group"], p)[1:] if x is not None) for p in r["places"])
            share = round(texts.quoted(r["group"], r["places"]), 2)
            w.writerow([r["kind"], r["group"], r["rule"], r["direction"], r["text"], texts.fold[r["text_index"]], r["score"],
                        limits[r["group"]]["threshold"], r["units"], share, written, letters, where])
            items.append(dict(kind=r["kind"], group=r["group"], rule=f"{r['rule']} {r['direction']}", text=r["text"],
                              score=r["score"], share_in_running_text=share, string=letters))
    lengths = {g: [r["units"] for r in candidates if r["group"] == g] for g in GROUPS}

    # null stretches of like length, from the held-out copies
    pool = {g: [] for g in GROUPS}
    for i in HELD_OUT:
        for r in rows(work / f"null_{i}.tsv"):
            if r["cls"] == "open":
                pool[r["group"]].append(dict(r, copy=i))
    for g in GROUPS:
        best = overlapping(pool[g])[:40]
        for n in lengths[g]:
            if best:
                r = min(best, key=lambda x: abs(x["n"] - n))
                best.remove(r)
                items.append(dict(kind="null copy", group=g, rule=f"{r['rule']} {r['direction']}", text=texts.ids[r["text"]],
                                  copy=r["copy"], score=r["score"], string=texts.read(g, r["places"])[1]))

    # planted passages as the program recovered them, and genuine prose
    planted = {g: [] for g in GROUPS}
    for i in range(31, 36):
        for line in open(work / f"plants_{i}.tsv"):
            g, rule, way, _, _, _, n, cond, score, _, _, src, _, units = line.rstrip("\n").split("\t")
            if cond == "0" and float(score) >= limits[g]["threshold"]:
                planted[g].append((rule, way, float(score), int(src), units.split(",")))
    for g in GROUPS:
        goal = sorted(lengths[g]) or [20]
        for n in (goal[0], goal[-1]):
            close = sorted(planted[g], key=lambda x: abs(len(x[4]) - n))[:200]
            rule, way, score, src, units = rng.choice(close)
            string = (" ".join(texts.spelling[int(u)] for u in units) if g in WORDS else "".join(ABJAD[int(u)] for u in units))
            items.append(dict(kind="planted", group=g, rule=f"{rule} {way}", text=texts.ids[texts_of(texts, src)], score=score, string=string))
        n = goal[len(goal) // 2]
        while True:
            t = rng.randrange(len(texts.ids))
            a, b = texts.text_start[t], texts.text_start[t + 1]
            if b - a > n + 5:
                break
        if g in WORDS:
            p = rng.randrange(a, b - n)
            string = texts.read(g, range(p, p + n))[1]
        else:
            la, lb = texts.letter_start[a], texts.letter_start[b]
            p = rng.randrange(la, lb - n)
            string = texts.read(g, range(p, p + n))[1]
        items.append(dict(kind="genuine prose", group=g, text=texts.ids[t], string=string))

    rng.shuffle(items)
    with open(HERE / "blind-kit.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["item", "units", "string"])
        for i, x in enumerate(items, 1):
            x["item"] = i
            w.writerow([i, "words" if x["group"] in WORDS else "letters", x["string"]])
    (HERE / "blind-kit-key.json").write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(len(items), "items", {k: sum(x["kind"] == k for x in items) for k in dict.fromkeys(x["kind"] for x in items)})


def texts_of(texts, word):
    from bisect import bisect_right
    return bisect_right(texts.text_start, word) - 1


if __name__ == "__main__":
    main()
