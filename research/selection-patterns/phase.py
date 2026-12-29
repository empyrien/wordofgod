"""All possible word starts and equal-opportunity diagnostics for the birds case."""

import sys
from collections import Counter, defaultdict
from itertools import accumulate
from math import gcd
from pathlib import Path
from random import Random
from blind import nums
from birdsong import represent
from nineteen import AUTHORS, REPS, twelves
from residue import cuts
from sample_texts import firsts, lang, paras, records, source_map, table, tag, vocab, write


def unique(prefix, start):
    # Equal prefix residues uniquely determine a divisible internal interval.
    group = prefix[start + 5 : start + 15]
    return len(set(group)) == 9


def stats(a, b, c, d):
    unit = gcd(a, b)
    closed = a + b + c == 19 * unit and d % unit == 0 and unit > 19
    exact = (a, b, c, d) == (7 * unit, 4 * unit, 8 * unit, 9 * unit)
    return [
        unit,
        int(gcd(a, b, c, d) % 209 == 0),
        int(closed),
        int(exact),
        int(exact and unit == 209),
    ]


def all_starts(raw, out):
    forms, v = vocab(raw)
    e, seq, _ = source_map(raw, {"BH00084"})["BH00084"]
    original = twelves(seq[e[21] : e[22]])
    scope = Counter()
    matches = []
    for source in AUTHORS:
        available = firsts(raw, source)
        for p, f, _, ends, words in records(raw, (source,)):
            if len(words) < 76 or p not in available:
                continue
            vals = [v[t] for t in words]
            missing = list(accumulate((n <= 0 for n in vals), initial=0))
            prefix = [k % 19 for k in accumulate(vals, initial=0)]
            own = source if f != "BH00084" else "case"
            isone = [unique(prefix, j) for j in range(len(words) - 18)]
            for j, start, part in paras(ends, words):
                code = lang([forms[t] for t in part])
                if code not in ("ar", "fa"):
                    continue
                for k in range(start, min(start + len(part), len(words) - 75)):
                    if missing[k] != missing[k + 76]:
                        continue
                    same = int(k + 76 <= start + len(part))
                    level = (own, code, same)
                    scope[level, 0] += 1
                    if not isone[k] or not isone[k + 19] or not isone[k + 38] or not isone[k + 57]:
                        continue
                    scope[level, 1] += 1
                    choices = [cuts(vals[i : i + 19]) for i in range(k, k + 76, 19)]
                    assert all(len(b) == 1 for b in choices)
                    blocks = [b[0] for b in choices]
                    unit, *flags = stats(*(x[2] for x in blocks))
                    for h, flag in enumerate(flags, 2):
                        scope[level, h] += flag
                    if not any(flags):
                        continue
                    duplicate = int(bool(twelves(words[k : k + 76]) & original))
                    matches.append(
                        [
                            *level,
                            p,
                            f,
                            j,
                            k - start + 1,
                            k + 1,
                            unit,
                            represent(blocks),
                            *flags,
                            duplicate,
                            tag(f"phase/{p}/{k + 1}"),
                        ]
                    )
        print("Finished", source, flush=True)
    levels = sorted({k for k, _ in scope})
    summary = [[*k, *[scope[k, n] for n in range(6)]] for k in levels]

    def summarize(name):
        return [sum(row[i] for row in summary if row[0] == name) for i in range(3, 9)]

    labels = "panel lang same_paragraph"
    measures = "unit209 closure ratio exact"
    header = labels + " pin family paragraph at first unit cuts " + measures + " repeat priority"
    write(out, "phase-groups", labels + " starts strict " + measures, summary)
    write(out, "phase-sites", header, sorted(matches))
    chosen = []
    for author in AUTHORS:
        hits = [q for q in matches if q[0] == author and q[11] and not q[14]]
        used = set()
        for r in sorted(hits, key=lambda q: (-q[12], q[-1])):
            if r[4] in used:
                continue
            used.add(r[4])
            chosen.append([f"P{author}{len(used)}", *r])
            if len(used) == 2:
                break
        print(author, summarize(author), "new selections", len(used))
    write(out, "phase-chosen", "item " + header, chosen)
    assert any(r[3] == "BH00084" and r[7] == 1691 and r[13] for r in matches)


def measures(data):
    high = largest = count = 0
    for h, (a, b, c, d) in enumerate(data):
        high = max(high, gcd(a, b, c, d))
        divisor = gcd(a, b)
        if divisor > 19 and a + b + c == 19 * divisor and d % divisor == 0:
            count += 1
            largest = max(largest, divisor)
    return high, largest, count


def control(out):
    keys = {(r["pin"], r["first"]): r["lang"] for r in table(out, "residue-groups")}
    grouped = defaultdict(list)
    for q in table(out, "fourth-sites"):
        if q["scope"] != "record" or q["unique"] != "1":
            continue
        sample = keys[q["pin"], q["first"]]
        grouped[sample].append((*[int(q[k]) for k in "abc"], nums(q["fourth"])[2]))
    assert sum(map(len, grouped.values())) == 117
    observed = measures([x for v in grouped.values() for x in v])
    frequent = []
    rows = []
    for mode in ("three", "fourth"):
        rng = Random("whole/" + mode)
        draws = Counter()
        columns = [tuple(zip(*v)) for k, v in sorted(grouped.items())]
        for _ in range(REPS):
            sample = []
            for original in columns:
                drawn = list(original)
                for j in [1, 2, 3] if mode == "three" else [3]:
                    drawn[j] = rng.sample(original[j], len(original[j]))
                sample.extend(zip(*drawn))
            draws[measures(sample)] += 1
        frequent.extend([[mode, *k, v] for k, v in sorted(draws.items())])
        for j, label in enumerate(("gcd", "closed_unit", "closures")):
            above = sum(n for row, n in draws.items() if row[j] > observed[j])
            eq = sum(n for row, n in draws.items() if row[j] == observed[j])
            rows.append([mode, label, observed[j], above, eq, REPS, (1 + above + eq) / (REPS + 1)])
    write(out, "phase-draws", "shuffle gcd closed_unit closures times", frequent)
    write(out, "phase-control", "shuffle feature observed above ties reps plus_one", rows)
    print(rows)


if __name__ == "__main__":
    raw, out = map(Path, sys.argv[1:3])
    all_starts(raw, out)
    control(out)
