"""How many real chances to see the three named ranks? Include spacing sensitivity."""

from collections import Counter, defaultdict
from itertools import chain, groupby, permutations
import sys
from forecast import brl
from ladder import LOOK, STATES, motion, FA, UNIT
from nine import author
from school import samples
from sources import save, table
from voice import all_works

ALIASES = {t: code for t, code in LOOK.items() if code in "BQM"}
BARE = {p + STATES[c]: c for p in ("", "و", "ف") for c in "BQM"}
DEFINITE = {p + "ال" + STATES[c]: c for p in ("", "و", "ف") for c in "BQM"}
PREFIX = {t[:k] for t in ALIASES for k in range(1, len(t))}
PATTERNS = {"".join(z) for z in permutations("BQM")}
FIVES = {t + t[1::-1] for t in PATTERNS}


def joined(w):
    # Keep maximal token ending when multiple coexisting alternatives end
    # at a boundary. Shorter forms are logged by the unjoined analyses.
    out = []
    for i, t in enumerate(w):
        if t not in ALIASES and t not in PREFIX:
            continue
        j = i
        best = None
        while True:
            if t in ALIASES:
                best = (i, j, ALIASES[t])
            if t not in PREFIX or j + 1 >= len(w):
                break
            j += 1
            t += w[j]
        if best:
            out.append(best)
    # A joined definite form and the same bare word at its end have the
    # same state. Prefer the outer boundary in overlapping analyses.
    unique = []
    for a in out:
        if not unique or a[0] > unique[-1][1]:
            unique.append(a)
    return unique


def count(x, ev, mode, rows, stats):
    s = stats[author(x) + "/" + mode]
    w = x.w
    s["records"] += 1
    present = set()
    for i, j, label in ev:
        s[label] += 1
        present.add(label)
        if i != j:
            rows["spacing"].append([x.key, x.loc(i), x.loc(j), label, " ".join(w[i : j + 1])])
    for k in present:
        s["works_" + k] += 1
    s["complete"] += int(len(present) == 3)
    if len(present) < 2:
        return
    seq = [(code, list(tokens)) for code, tokens in groupby(ev, key=lambda e: e[2])]
    for z in range(len(seq) - 1):
        for steps in (2, 3, 5):
            groups = seq[z : z + steps]
            if len(groups) != steps:
                continue
            code = "".join(g[0] for g in groups)
            if steps == 5 and code not in FIVES:
                continue
            if steps == 3 and code not in PATTERNS:
                continue
            if mode == "literal" and x.key in ("BH01042", "BH00005") and code == "QB":
                begin = groups[0][1][-1][0]
                end = groups[-1][1][0][1] + 1
                if end - begin == 23:
                    rows["parallel"].append([x.key, x.loc(begin), x.loc(end - 1), w[begin:end]])
            a, b = groups[0][1][-1][0], groups[-1][1][0][1]
            size = b + 1 - a
            s["seq_" + code] += 1
            if size <= 250:
                s["short_" + code] += 1
            if size <= 1000:
                s["medium_" + code] += 1
            if steps == 2 and size > 250:
                continue
            ps = [groups[0][1][-1]] + [e for g in groups[1:-1] for e in g[1]] + [groups[-1][1][0]]
            flags = [i for i in range(a, b + 1) if motion(w[i])]
            add = [i for i in range(a, b + 1) if FA.fullmatch(w[i]) or UNIT.get(w[i]) == 80]
            rows["sequences"].append(
                [
                    x.key,
                    mode,
                    code,
                    size,
                    len(ps),
                    x.refs([t[0] for t in ps]),
                    " ".join(motion(w[i]) for i in flags),
                    x.refs(add),
                ]
            )


def main(path, extra, simple, early, schoolpath, volumes):
    stats = defaultdict(Counter)
    rows = defaultdict(list)
    for x in chain(all_works(path, extra, simple, early), samples(schoolpath), brl(volumes)):
        events = [(i, i, ALIASES[t]) for i, t in enumerate(x.w) if t in ALIASES]
        count(x, events, "literal", rows, stats)
        for mode, names in (("bare", BARE), ("definite", DEFINITE)):
            count(x, [e for e in events if x.w[e[0]] in names], mode, rows, stats)
        count(x, joined(x.w), "joined", rows, stats)
    p, q = sorted(rows["parallel"])
    assert len(p[-1]) == len(q[-1]) == 23
    diffs = [[i, t, v] for i, (t, v) in enumerate(zip(p[-1], q[-1]), 1) if t != v]
    table(
        "tens-sequences.csv",
        "source mode code width encounters at directions eighty",
        rows["sequences"],
    )
    table("tens-spacing.csv", "source first last label spelling", rows["spacing"])
    save("tens.json", dict(counts=stats, parallel=[p[:3], q[:3]], differences=diffs))
    print(len(rows["spacing"]), len(rows["sequences"]), diffs)


if __name__ == "__main__":
    main(*sys.argv[1:])
