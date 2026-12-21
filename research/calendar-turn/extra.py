"""Additional checks specified after the primary manuscript result."""

import sys
from collections import defaultdict, Counter
from itertools import groupby
from pathlib import Path
import screen
from forecast import (
    load,
    HERE,
    DATA,
    earlier,
    lines,
    KEY,
    BY_WORD,
    TURN,
    prefixes,
    trial,
    evaluate,
    store,
)
from slots import FILE as SLOTS
from formulas import FILE as FORMULAS
from inventory import catalog, normalize

OUT = HERE / "extra.json.gz"


def units():
    result = defaultdict(Counter)
    for k, records in load(SLOTS)["works"].items():
        for a, b in zip(records, records[1:]):
            x, y = a[2], b[2]
            u = (x - 1) // 19 + 1
            d = result[k[:2] + "-" + ("end" if u in TURN else "ordinary")]
            d["total"] += 1
            if x + 19 in BY_WORD.values():
                d["eligible"] += 1
                if x + 19 == y:
                    d["correct"] += 1
    return result


def leads():
    data = load(DATA)
    q = {}
    for label, items in data["old"]["cases"].items():
        typ = label.split("-")[1]
        cond = ["الاجل"] if typ == "title" else ["جلال"]
        for key, test in [
            ("near", lambda t: cond[0] in t),
            ("immediate", lambda t: t[-1:] == cond),
            ("three", lambda t: t == ["بهاء", "جلال"]),
        ]:
            rows = [r for k, n, i, r in items if test(r["prior"])]
            q[label + "-" + key] = dict(n=len(rows), result=evaluate(rows, typ))
    return q


def openings(old, collection):
    rows = catalog(Path(collection))
    q = {}
    for k in ["BH11692", "BH00446", "BH01935", "BH11685"]:
        s = (
            normalize(rows[k]["First line (original)"])
            .translate(screen.FOLD)
            .replace(" ", "")
        )
        q[k] = [len(s), [s[j : j + 16] for j in range(0, len(s) - 15, 8)], []]
    terms = set(a for size, b, h in q.values() for a in b)
    found = set()
    for k, blocks in groupby(earlier(old), lambda r: r[0]):
        text = "".join("".join(w) for _, _, w in blocks)
        for a in terms:
            if a in text:
                found.add(a)
    return {
        k: [size, len(b), [t for t in b if t in found]] for k, (size, b, h) in q.items()
    }


def supplement(folder, old):
    original = screen.MAIN
    try:
        screen.MAIN = {"الاعلي": "title"}
        mask = screen.run(folder, old)
    finally:
        screen.MAIN = original
    blocked = defaultdict(list)
    pos = {}
    saw = []
    excluded = {
        (k, n)
        for locs in load(FORMULAS)["volumes"]["matches"].values()
        for k, n in locs
    }
    for k, rows in groupby(lines(folder), lambda x: x[0]):
        start = 0
        for _, n, w in rows:
            tokens = prefixes(w)
            if any(
                len(list(g)) >= 4
                for flag, g in groupby(tokens, lambda r: r[1] in BY_WORD)
                if flag
            ):
                excluded.add((k, n))
            for j, (i, t) in enumerate(tokens):
                if t == "وجمال":
                    saw.append((k, n, i, trial(tokens, j, "noun")))
                    excluded.add((k, n))
                if t in original or t == "وجمال":
                    blocked[k].append(start + i)
                if t == KEY[19]:
                    r = trial(tokens, j, "title")
                    if r["wide"]:
                        pos[k, n, i] = r["wide"][0]
            start += len(w)
    q = []
    for e in screen.selected(mask["rows"], "strict", "title"):
        k, n, i, p = e["place"][:4]
        if (k, n) in excluded or any(abs(p - h) <= 40 for h in blocked[k]):
            continue
        if (k, n, i) in pos:
            q.append([k, n, i, p, e["key"], *pos[k, n, i]])
    return dict(rows=q, all=mask["tally"], bare=saw)


if __name__ == "__main__":
    folder, old, collection = sys.argv[1:4]
    d = dict(
        units=units(),
        leads=leads(),
        incipits=openings(old, collection),
        more=supplement(folder, old),
    )
    store(OUT, d, "--save" in sys.argv)
    print(d["units"], d["incipits"])
    print("New candidates", len(d["more"]["rows"]), d["more"]["rows"][:2])
