"""Enumerate all group-preserving gap orders in the sole readable Persian extension."""

from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
import sys

from blind import pack, nums, string
from edits import pairs, expand, key
from patterns import words
from sample_texts import table, source_map, write, records, paras, firsts

VEC = (7, 2, 4, 1, 4, 6, 4, 7)
ITEM = "T23-1"
SOURCE = "BB00011"
BOOK = "BH00199"


def variations():
    a = sorted(set(permutations(VEC[2:5])))
    b = sorted(set(permutations(VEC[5:])))
    return a, [x + y for x, y in product(a, b)]


def catalogue(raw, out, measure):
    scope = firsts(raw, "BB")
    totals = defaultdict(Counter)
    cases = []
    for pin, _, _, end, seq in records(raw, ("BB",)):
        if pin not in scope:
            continue
        for j, off, part in paras(end, seq):
            group = SOURCE if pin == SOURCE else "elsewhere"
            acc = totals[group]
            acc["windows"] += max(0, len(part) - 7)
            tail = 0
            for i, w in enumerate(part):
                g, n = measure[w]
                if n == 7:
                    tail += 1
                    if tail == 8:
                        acc["runs"] += 1
                    if tail >= 8:
                        x = tuple(measure[t][0] for t in part[i - 7 : i + 1])
                        match = x == VEC
                        acc["windows7"] += 1
                        acc["measured"] += int(min(x) > 0)
                        acc["exact"] += int(match)
                        cases.append([pin, j, i - 6, off + i - 6, tail, string(x), int(match)])
                else:
                    tail = 0
    write(out, "seven-runs", "pin paragraph in_paragraph first run_so_far gaps exact", cases)
    fields = "windows runs windows7 measured exact"
    write(
        out,
        "seven-counts",
        "pool " + fields,
        [[k, *[v[t] for t in fields.split()]] for k, v in sorted(totals.items())],
    )


def route(when, spans, offset, length):
    if len(spans) != when:
        return "source exhausted", ()
    if min(min(z) for z in spans) < 1:
        return "unknown", ()
    selection = expand(spans)
    if selection[-1] > length:
        return "target exhausted", ()
    return "available", tuple(offset + x for x in selection)


def run(raw, out, private):
    sites = table(out, "address-scan")
    assert len(sites) == 230
    chosen = {(s["item"], s["bb"], s["first"]) for s in table(out, "starts")}
    meta = {r["id"]: r for r in table(out, "targets")}
    t = meta["T23"]
    assert t["pin"] == BOOK
    src = source_map(raw, {s["bb"] for s in sites} | {BOOK})
    measure = words(raw)
    catalogue(raw, out, measure)
    final = []
    extras = []
    routes = {}
    for r in sites:
        p = r["bb"]
        start = int(r["first"]) - 1
        ends, w, _ = src[p]
        seq = tuple(measure[i] for i in w[start : min(start + 9, ends[int(r["paragraph"]) - 1])])
        assert seq[:3] == pairs(r["pattern"])
        dst = meta[r["target"]]
        status, _ = route(9, seq, int(dst["offset"]), int(dst["words"]))
        selected = (r["item"], p, r["first"]) in chosen
        steps = seq[3:]
        equal = int(len(steps) == 6 and len(set(n for g, n in steps)) == 1)
        final.append(
            [
                r["item"],
                p,
                r["first"],
                int(selected),
                key(steps),
                status,
                equal,
                int(equal and steps[0][1] == 7),
            ]
        )
        if r["item"] == ITEM:
            assert p not in routes
            routes[p] = seq
            assert selected == (p == SOURCE)
    write(out, "seven-sites", "item bb first selected extra status equal seven", final)
    base = routes[SOURCE]
    assert tuple(g for g, n in base[1:]) == VEC and all(n == 7 for g, n in base[1:])
    assert len(routes) == 3
    location = int(t["offset"])
    short, long = variations()
    for study, ref, length, orders in [
        ("sevenopen", "furthershort", 3, short),
        ("sevenfull", "furtherlong", 6, long),
    ]:
        prior = {
            r["arm"]: nums(r["positions"]) for r in table(out, ref + "-key") if r["item"] == ITEM
        }
        cols = {}
        for perm in orders:
            steps = base[:3] + tuple((g, 7) for g in perm)
            name = "main" if steps == base[: 3 + length] else "g" + "".join(map(str, perm))
            pos = tuple(location + v for v in expand(steps))
            assert pos[-1] == prior["main"][-1] and len(pos) == len(prior["main"])
            cols[name] = pos
            extras.append(
                [
                    study,
                    name,
                    SOURCE,
                    key(steps),
                    "available",
                    len(pos),
                    int(prior["reordered"] == pos),
                ]
            )
        assert cols["main"] == prior["main"] and prior["reordered"] in cols.values()
        for p, seq in sorted(routes.items()):
            if p == SOURCE:
                continue
            fits = seq[: 3 + length]
            status, pos = route(3 + length, fits, location, int(t["words"]))
            extras.append([study, p, p, key(fits), status, len(pos), 0])
            if pos:
                cols[p] = pos
        for arm in ("append", "scrambled", "prose"):
            cols[arm] = prior[arm]
        pack(
            raw,
            out,
            private,
            study,
            [(BOOK, ITEM, arm, BOOK, pos) for arm, pos in cols.items()],
            1,
            src,
        )
    write(out, "seven-options", "study arm bb instructions status words repeated_control", extras)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
