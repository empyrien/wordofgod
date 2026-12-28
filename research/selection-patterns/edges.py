"""Exactly match saved editorial gaps to initial and final abjad values in either order."""

import sys
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
from random import Random

from blind import pack, nums, shuffled, string
from sample_texts import firsts, paras, records, source_map, table, tag, vocab, write

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-names"))
from predict_pairs import ab

ALPHABET = {**ab, "\u0674": 1}
ORDERS = ("initial", "final")


def letters(word):
    return ALPHABET.get(word[0], 0), ALPHABET.get(word[-1], 0)


def old(raw):
    older = HERE.parent / "number-readings"
    families = {p: f for p, f, *_ in records(raw, ("BH",))}
    data = []
    for cohort in ("first", "opus"):
        d = older / (cohort + "-sample")
        starts = {r["code"]: (r["target"], int(r["para"])) for r in table(d, "targets")}
        for entry in table(d, "frozen"):
            p, j = starts[entry["code"]]
            item = cohort + entry["id"]
            for arm, other, digest in (
                ("actual", "steps", "original"),
                ("other", "reordered", "comparison"),
            ):
                steps = nums(entry[other])
                assert len(steps) == int(entry["n"])
                assert tuple(accumulate(steps)) == nums(entry[arm])
                assert sorted(steps) == sorted(nums(entry["steps"]))
                data.append((p, j, families[p], item, arm, steps, entry[digest]))
    src = source_map(raw, {r[0] for r in data})
    bystep = defaultdict(list)
    for p, j, f, item, arm, steps, hashval in data:
        stops, _, text = src[p]
        start = 0 if j == 1 else stops[j - 2]
        assert start + sum(steps) <= stops[j - 1]
        words = " ".join(text[start + i - 1] for i in accumulate(steps))
        assert tag(words) == hashval, (p, j, item, arm)
        bystep[steps].append((item, arm, p, j, f, start, len(text)))
    assert len(data) == 192
    return bystep, src


def reads(vals, space):
    selected = []
    for dx in vals:
        if dx <= 0 or dx > space:
            break
        space -= dx
        selected.append(dx)
        if len(selected) >= 12:
            break
    return tuple(selected)


def rearrange(group, rule):
    rng = Random(int(tag(rule), 16))
    z = list(group)
    if len(set(z)) > 1:
        while tuple(z) == group:
            rng.shuffle(z)
    return tuple(z)


def run(raw, out, private):
    bystep, src = old(raw)
    forms, _ = vocab(raw)
    alphabet = {i: letters(t) for i, t in forms.items()}
    first = firsts(raw, "BB")
    total = Counter()
    possible = Counter()
    observed = defaultdict(list)
    allhits = []
    winners = defaultdict(list)
    lengths = sorted({len(x) for x in bystep})
    starts = {q[:2] for q in bystep}
    for bb, fam, _, ends, seq in records(raw, ("BB",)):
        if bb not in first:
            continue
        for para, start, par in paras(ends, seq):
            pairs = [alphabet[i] for i in par]
            for mode in ORDERS:
                vals = tuple(x for a, b in pairs for x in ((a, b) if mode == "initial" else (b, a)))
                for n in lengths:
                    total[mode, n] += max(0, len(par) - (n + 1) // 2 + 1)
                for i in range(0, len(vals) - 3, 2):
                    if vals[i : i + 2] not in starts:
                        continue
                    for n in lengths:
                        if i + n > len(vals):
                            break
                        opening = vals[i : i + n]
                        if opening not in bystep:
                            continue
                        for item, arm, p, j, f, offset, size in bystep[opening]:
                            if fam == f:
                                continue
                            available = size - offset - sum(opening)
                            nextsteps = reads(vals[i + n : i + n + 12], available)
                            k = start + i // 2 + 1
                            rank = tag(f"{p}/{mode}/{item}/{bb}/{k}")
                            allhits.append(
                                [item, arm, mode, bb, para, i // 2 + 1, k, string(nextsteps)]
                            )
                            observed[item, arm, mode].append(nextsteps)
                            if arm == "actual" and len(nextsteps) == 12:
                                winners[mode, p].append(
                                    (-n, rank, item, bb, k, opening, nextsteps, offset)
                                )
    rows = []
    for steps, targets in bystep.items():
        for item, arm, p, j, f, offset, size in targets:
            for mode in ORDERS:
                ways = observed[item, arm, mode]
                rows.append(
                    [
                        item,
                        arm,
                        p,
                        j,
                        mode,
                        string(steps),
                        total[mode, len(steps)],
                        len(ways),
                        *[sum(len(x) >= k for x in ways) for k in (6, 12)],
                        *[len({x[:k] for x in ways if len(x) >= k}) for k in (6, 12)],
                    ]
                )
                possible[arm, mode] += bool(ways)
    write(out, "edge-sites", "item arm mode bb paragraph word first more", sorted(allhits))
    write(
        out,
        "edge-counts",
        "item arm pin paragraph mode steps opportunities hits plus6 plus12 unique6 unique12",
        sorted(rows),
    )
    selected = []
    trials = defaultdict(list)
    for (mode, p), pool in sorted(winners.items()):
        n, rank, item, bb, k, initial, extra, offset = min(pool)
        chosen = mode + "-" + item
        opening_positions = tuple(accumulate(initial))
        early, late = extra[:6], extra[6:]
        moved = rearrange(early, chosen + "a") + rearrange(late, chosen + "b")
        main = tuple(accumulate(initial + extra))
        mixed = (
            opening_positions
            + shuffled(main[-12:-6], chosen + "c")
            + shuffled(main[-6:], chosen + "d")
        )
        selections = {
            "main": main,
            "shift": tuple(accumulate(initial + moved)),
            "scramble": mixed,
            "prose": tuple(range(main[0], main[0] + len(main))),
        }
        selected.append(
            [chosen, p, bb, k, -n, len(pool), string(initial), string(extra), string(moved), rank]
        )
        for label, positions in selections.items():
            for study, cap in (("edgeshort", -n + 6), ("edgelong", -n + 12)):
                trials[study].append(
                    (p, chosen, label, p, tuple(offset + t for t in positions[:cap]))
                )
    write(
        out,
        "edge-chosen",
        "item pin bb start opening alternatives steps extra moved rank",
        selected,
    )
    print(len(allhits), possible, len(selected))
    for study, rows in sorted(trials.items()):
        pack(raw, out, private, study, rows, 10, src)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
