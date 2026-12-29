"""Test Claude's Persian idea and compare paired substitutions of all gaps."""

import sys
from itertools import product
from pathlib import Path

from blind import pack, results, shuffled, string
from sample_texts import exclusions, firsts, lang, paras, records, table, tag, vocab, write


def route(lengths, borrow=None):
    jumps = []
    at = 0
    places = []
    for j in range(7):
        if at + 2 > len(lengths):
            break
        places.extend((at + 1, at + 2))
        if j < 6:
            if borrow is not None and j >= len(borrow):
                break
            gap = sum(lengths[at : at + 2]) if borrow is None else borrow[j]
            jumps.append(gap)
            at += 2 + gap
    return tuple(places), tuple(jumps)


def run(raw, out, private):
    seen = {r["family"] for r in table(out, "targets")}
    forms, _ = vocab(raw)
    pins = firsts(raw, "BH") - exclusions()
    eligible = []
    for p, f, _, ends, w in records(raw, ("BH",)):
        if p not in pins or f in seen:
            continue
        for j, start, seq in paras(ends, w):
            if j < 3 or len(seq) < 145:
                continue
            norm = [forms[i] for i in seq]
            if lang(norm[:38]) == lang(norm) == "fa":
                eligible.append((tag(f"selfpair/{p}/{j}"), p, f, j, start, tuple(map(len, norm))))
    pool = []
    for rank, p, f, j, start, lens in sorted(eligible):
        if f in seen:
            continue
        seen.add(f)
        own, gaps = route(lens)
        pool.append((p, f, j, start, lens, own, gaps, rank))
        if len(pool) == 20:
            break
    assert len(pool) == 20
    rows = []
    tests = {"pairshort": [], "pairlong": []}
    for k, (p, f, j, start, lens, own, gaps, rank) in enumerate(pool):
        item = f"F{k + 1:02}"
        partner = pool[k ^ 1]
        other, _ = route(lens, partner[6])
        rows.append(
            (
                item,
                k // 2 + 1,
                p,
                f,
                j,
                start,
                len(lens),
                string(gaps),
                string(own),
                partner[0],
                string(other),
                rank,
            )
        )
        random = shuffled(own[:8], item + "/early") + shuffled(own[8:], item + "/late")
        for arm, seq in (
            ("main", own),
            ("swap", other),
            ("random", random),
            ("prose", tuple(range(1, 15))),
        ):
            for name, size in (("pairshort", 8), ("pairlong", 14)):
                if len(seq) >= size:
                    tests[name].append((item, item, arm, p, tuple(start + i for i in seq[:size])))
    write(
        out,
        "pair-sites",
        "item pair pin family para offset n gaps own partner other priority",
        rows,
    )
    for name, trials in tests.items():
        pack(raw, out, private, name, trials)


def report(out):
    a, b = (results(out, x) for x in ("pairshort", "pairlong"))
    rows = []
    delta = []
    for q in table(out, "pair-sites"):
        item = q["item"]
        for arm in ("main", "swap", "prose", "random"):
            key = item, arm
            flags = [deck.get(key, {}).get("pass", 0) for deck in (a, b)]
            scores = [deck.get(key, {}).get("low", 0) for deck in (a, b)]
            rows.append([item, arm, *scores, *flags, int(all(flags))])
        s, t = rows[-4:-2]
        delta.append([s[-1] - t[-1], sum(s[2:4]) - sum(t[2:4])])
    stats = []
    for name, values in zip(("unbroken", "points"), zip(*delta)):
        pairs = [x + y for x, y in zip(values[::2], values[1::2])]
        above = equal = 0
        for signs in product((-1, 1), repeat=len(pairs)):
            val = sum(v * s for v, s in zip(pairs, signs))
            above += val > sum(pairs)
            equal += val == sum(pairs)
        stats.append((name, string(pairs), sum(values), above, equal, 2 ** len(pairs)))
    write(out, "pair-outcomes", "item arm short_low long_low short_pass long_pass both", rows)
    write(out, "pair-check", "stat pair_differences observed above equal total", stats)


if __name__ == "__main__":
    if sys.argv[1] == "report":
        report(Path(sys.argv[2]))
    else:
        run(*map(Path, sys.argv[1:4]))
