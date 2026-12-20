"""Compare days, recipients and fines without filling missing entries by analogy."""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from names import HERE, write, dump
from sources import inv
from gates import gates
from gems import GEM

REG = HERE.parent / "day-register"
# Fixed before comparing. Third to seventh days, reader-1 and reader-2 checked below.
DAILY = "42324"
# Only the comparison already made in practice.csv. Zero denotes a metal, a question mark no explicit gemstone.
RULE = {"gold": "0", "diamond": "1", "la'l": "2", "emerald": "3", "ruby": "4"}


def fine(text):
    return next((v for k, v in RULE.items() if k in text), "?")


def all_hits(w):
    return "".join(GEM[t] for t in w if t in GEM and t != "لعل")


def readings():
    tab = []
    for d in [1, 2]:
        z = json.loads((REG / f"reader-{d}.json").read_bytes())
        for r in z:
            n = r["day"]
            col = r["column"]
            txt = inv.normalize(col.split("|")[0]).split()
            tab.append([d, n, r.get("name"), r.get("return"), all_hits(txt), r.get("first")])
    write("register-gates.csv", "reader day title return stone first", tab)
    v = {d: "".join(r[4] for r in tab if r[0] == d and 3 <= r[1] <= 7) for d in (1, 2)}
    practice = {int(r[0]): r for r in list(csv.reader((REG / "practice.csv").open()))[1:]}
    explicit = "".join(fine(practice[k][4]) for k in range(3, 8))
    return v, explicit


def recipients(data):
    tab = []
    for a in list(csv.reader((REG / "recipients.csv").open()))[1:]:
        n = int(a[0])
        s = a[2] if a[2] not in ("none", "unreadable", "none for the group") else ""
        for delta in [0, 5]:
            gate = n + delta
            if (1, gate) not in data:
                continue
            w = data[1, gate][1]
            name = inv.normalize(s)
            phrase = " " + " ".join(w) + " "
            writer = int("يكتب" in phrase and "بين يديه" in phrase)
            tab.append(
                (
                    n,
                    gate,
                    delta,
                    name,
                    int(bool(name) and " " + name + " " in phrase),
                    writer,
                    " ".join(w[:24]),
                )
            )
    write("day-recipients.csv", "day gate shift title verbatim writer first24", tab)


def main(folder):
    original, book = readings()
    raw = next(r for k, _, r in inv.records(Path(folder)) if k == "BB00035")
    data = {(u, s): (n, w) for u, s, n, _, _, _, _, w, _ in gates(raw)}
    recipients(data)
    g = {a: all_hits(w) for a, (n, w) in data.items()}
    # Secondary comparison only. Allow the two gates with explicit comparison to previous penalties.
    allow = g.copy()
    allow[1, 11] = g[1, 9]
    trials = []
    for u in range(1, 9):
        end = max(i for a, i in data if a == u)
        for mode, lookup in [("literal", g), ("refer", allow)]:
            for start in range(1, end - 3):
                block = [lookup[u, i] for i in range(start, start + 5)]
                for target, seq in [("register", DAILY), ("book", book)]:
                    for order in ("given", "reversed"):
                        ref = seq if order == "given" else seq[::-1]
                        strict = sum(r == x for x, r in zip(ref, block))
                        alt = sum(x in r for x, r in zip(ref, block))
                        trials.append(
                            (
                                u,
                                mode,
                                start,
                                start - 3,
                                target,
                                order,
                                ref,
                                " ".join(s or "-" for s in block),
                                strict,
                                alt,
                            )
                        )
    write("day-shifts.csv", "unit mode start delta target order expected signs single allowed", trials)
    detail = [(u, s, n, g[u, s], " ".join(w[:20])) for (u, s), (n, w) in data.items()]
    write("day-at-gate.csv", "unit slot paragraph signs before", detail)
    after = [allow[1, k] for k in (8, 9, 10, 11, 13)]
    collect = defaultdict(list)
    for u, mode, start, d, target, order, ref, single, exact, alt in trials:
        if mode == "literal":
            collect[target + "_" + order].append([exact, alt, u, start])
    dump(
        "day-align.json",
        dict(
            readers=original,
            practice=book,
            centers={
                t: dict(
                    best_unambiguous=max(q[0] for q in z),
                    best_allowed=max(q[1] for q in z),
                    n=len(z),
                    at=[q[2:] for q in z if q[1] == max(k[1] for k in z)],
                )
                for t, z in collect.items()
            },
            posthoc=after,
            gap_allowed=sum(x in r for x, r in zip(DAILY, after)),
        ),
    )


if __name__ == "__main__":
    main(sys.argv[1])
