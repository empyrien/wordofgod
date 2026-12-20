"""Control comparisons for the two forms of sacrifice with a full BH work withheld."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from math import comb
from fractions import Fraction
from sunset import save, saved_zip, FOLDER, mode
from mirror import SHORT, LONG
from gate_score import tail


def contrast(rr, field):
    right = won = lost = 0
    for r in rr:
        good = r["actual"] == r["guess"]
        alt = r["actual"] == r[field]
        if alt:
            right += 1
        if good and not alt:
            won += 1
        if not good and alt:
            lost += 1
    return dict(right=right, won=won, lost=lost, p=tail(won, lost))


def match(rr):
    # Condition on number of calls for each form and permute that allocation
    # among fixed short, long and other answers. No independent claim if
    # records repeat. The binary allocation is not a null for Arabic grammar.
    ask = sum(r["guess"] == LONG for r in rr)
    assert all(r["guess"] in (LONG, SHORT) for r in rr)
    exact = sum(r["guess"] == r["actual"] for r in rr)
    short = sum(r["actual"] == SHORT for r in rr)
    long = sum(r["actual"] == LONG for r in rr)
    other = len(rr) - short - long
    mass = Counter()
    for n in range(min(ask, long) + 1):
        for j in range(max(0, ask - n - other), min(ask - n, short) + 1):
            k = ask - n - j
            mass[n + short - j] += comb(long, n) * comb(short, j) * comb(other, k)
    assert sum(mass.values()) == comb(len(rr), ask)
    prob = Fraction(sum(v for k, v in mass.items() if k >= exact), sum(mass.values()))
    return dict(
        n=len(rr),
        works=len({r["id"] for r in rr}),
        exact=exact,
        ask_long=ask,
        asked_short=len(rr) - ask,
        truth_long=long,
        truth_short=short,
        other=other,
        conditional_p=str(prob),
        p=float(prob),
        comparisons={
            q: contrast(rr, q) for q in ("short", "long", "ordinary", "learned")
        },
    )


def first(rr, key):
    seen = set()
    for r in rr:
        if r[key] not in seen:
            yield r
            seen.add(r[key])


def main(out):
    data = [
        r | a
        for r, a in zip(
            saved_zip(out / "mirror-guesses.csv.gz"),
            saved_zip(out / "mirror-answers.csv.gz"),
            strict=True,
        )
        if r["panel"] == "BH"
        and not r["known"]
        and r["test"] in {"cue", "narrow", "possessive", "self", "path"}
        and not r["kind"]
    ]
    table = defaultdict(Counter)
    own = defaultdict(Counter)
    for r in data:
        table[r["test"], r["cue"]][r["actual"]] += 1
        own[r["id"], r["test"], r["cue"]][r["actual"]] += 1
    groups = defaultdict(list)
    for r in data:
        test = r["test"]
        i = int(r["at"].split(".")[-1])
        j = int(r["start"].split(".")[-1])
        r.update(
            short=SHORT,
            long=LONG,
            learned=mode(table[test, r["cue"]] - own[r["id"], test, r["cue"]]),
        )
        scopes = [test]
        if test == "cue":
            scopes.append("self_cue" if r["cue"] in {"نفسي", "نفسه"} else "other_cue")
            if r["cue"] in {"نفسي", "نفسه"} and j == i + 1:
                scopes.append("self_next")
        for name in scopes:
            groups[name].append(r)
            if not r["earlier"]:
                groups[name + "_unmarked"].append(r)
            if r["strict"] == "1":
                groups[name + "_strict"].append(r)
    result = {
        name: {
            k: match(sub)
            for k, sub in [
                ("all", v),
                ("first", list(first(v, "id"))),
                ("unique", list(first(v, "mask"))),
            ]
        }
        for name, v in groups.items()
    }
    save(out / "controls.json", result)
    for key in ["narrow", "cue", "self_cue", "self_next", "other_cue"]:
        print(key, result[key]["first"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=FOLDER)
    main(ap.parse_args().out)
