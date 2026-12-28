"""Replay score totals from frozen reader decisions and check the blind comparisons.

python3 -B audit.py DATA
All model judgments are data. These checks do not invoke a language model.
"""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

from actions import limit
from persian import join, segments
from strips import places, strength, write


def read(out, name):
    with (out / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def test():
    assert places(0, 0)[:6] == [0, 1, 2, 3, 4, 19]
    assert places(0, 14)[-1] == 151
    assert places(152, 0)[20] == 228
    q = tuple(range(1, 21))
    assert strength(q, {(5, 6), (10, 11)}, {(4, 5, 6), (5, 6, 7), (9, 10, 11)}) == (3, 2, 0)
    assert strength(q, {(2, 3), (6, 7)}, set()) == (0, 0, 0)
    assert limit([[(1, 2), (2, 1)], [(2, 3)], [(3, 1)]]) == 3
    assert limit([[(1, 2), (2, 1)]]) == 1
    # Toy Persian test with two objects and predicates. Coordinates start at zero in Python.
    words = dict(enumerate("كتاب را باز كن و در ببند تو دفتر گل خانه".split()))
    par = (words, {3, 6}, {7}, 1, 4, -1)
    w = (0, 1, 2, 3, 4, 5, 1, 6)
    x = list(segments(w, [8], par))
    assert len(x) == 2 and join(x, "forward") == (0, 1, 7)
    assert join(x, "reverse") == (5, 6, 2, 3)
    assert list(segments((7, 1, 3), [3], par)) == []
    assert list(segments((0, 1, 3), [2, 3], par)) == []
    assert not list(segments((0, 8, 9, 10, 8, 1, 3), [7], par))
    assert not list(segments((0, 1, 2, 2, 2, 2, 2, 3), [8], par))


def identify(rows):
    result = {r["id"]: r for r in rows}
    assert len(result) == len(rows)
    return result


def packet(data, stage):
    keys = identify(read(data, stage + "-key"))
    groups = defaultdict(dict)
    for item, r in keys.items():
        g = r["group"]
        kind = r["kind"]
        seq = [int(x) for x in r["positions"].split()]
        assert len(set(seq)) == len(seq)
        assert kind not in groups[g]
        groups[g][kind] = (seq, item)
        if kind not in ("pieces", "words", "reverse", "matched"):
            assert seq == sorted(seq)
    for g, items in groups.items():
        assert len({keys[i]["packet"] for _, i in items.values()}) == len(items)
        for k in ("pieces", "words"):
            if k in items and stage not in ("spacing", "extended"):
                source = {
                    "open": "first",
                    "persian": "forward",
                    "actions": "linked",
                    "after": "linked",
                    "bridge": "19",
                }[stage]
                assert sorted(items[k][0]) == items[source][0]
        if "prose" in items:
            seq = items["prose"][0]
            assert seq == list(range(seq[0], seq[0] + len(seq)))
        if stage in ("open", "next"):
            for k, shift in (("first", 1), ("rival", 8)):
                seq = items[k][0]
                a = seq[0] - shift
                assert a % 152 == 0 and seq == [
                    a + shift + 19 * i + j for i in range(len(seq) // 5) for j in range(5)
                ]
        if stage in ("bridge", "full"):
            for d in ("18", "19", "20"):
                if d not in items:
                    continue
                seq = items[d][0]
                assert [y - x for x, y in zip(seq, seq[1:]) if y != x + 1] == [int(d) + 1] * (
                    3 if stage == "bridge" else 4
                )
        if stage in ("persian", "extra"):
            assert set(items["forward"][0]).isdisjoint(items["reverse"][0])
            assert set(items["original"][0]) <= (
                set(items["forward"][0]) | set(items["reverse"][0])
            )
    return keys, groups


def summarize(data):
    result = []
    paired = []
    comparison = []
    for first, last in [
        ("open", "next"),
        ("persian", "extra"),
        ("actions", "after"),
        ("bridge", "full"),
        ("spacing", "extended"),
        ("continuity", None),
    ]:
        stages = {}
        for stage in (first, last):
            if not stage or not (data / (stage + "-key.csv")).is_file():
                continue
            keys, groups = packet(data, stage)
            grades = read(data, stage + "-grades")
            scores = {}
            for g in grades:
                k = (g["id"], int(g["panel"]))
                assert k[0] in keys and k not in scores and k[1] in (1, 2)
                scores[k] = int(g["grade"])
                assert 0 <= scores[k] <= 3
            assert len(scores) == len(keys) * 2
            pooled = defaultdict(list)
            for item, k in keys.items():
                x, y = scores[item, 1], scores[item, 2]
                pooled[k["kind"]].append((x, y))
            for kind, values in sorted(pooled.items()):
                result.append(
                    [
                        stage,
                        kind,
                        len(values),
                        sum(a == 3 for a, b in values),
                        sum(b == 3 for a, b in values),
                        sum(min(v) == 3 for v in values),
                        sum(min(v) >= 2 for v in values),
                        sum(a == b for a, b in values),
                    ]
                )
            stages[stage] = groups, scores
        if first == "continuity":
            original = packet(data, "extra")[1]
            count = Counter()
            for work, items in groups.items():
                seq, fwd = items["forward"]
                original_seq, _ = original[work]["forward"]
                prose, intact = items["prose"]
                assert seq == original_seq and len(prose) == len(seq) and prose[0] == seq[0]
                d = min(scores[fwd, j] for j in (1, 2)) - min(scores[intact, j] for j in (1, 2))
                count[(d > 0) - (d < 0)] += 1
            comparison.append([first, "forward", "prose", count[1], count[0], count[-1]])
            continue
        if len(stages) != 2:
            continue
        earlier, u = stages[first]
        late, v = stages[last]
        for g, items in sorted(late.items()):
            for kind, (idx, item) in sorted(items.items()):
                if kind == "words":
                    continue
                ix, prev = earlier[g][kind]
                assert idx[: len(ix)] == ix
                marks = (u[prev, 1], u[prev, 2], v[item, 1], v[item, 2])
                paired.append([g, kind, prev, item, *marks, int(min(marks) == 3)])
        if first == "spacing":
            continue
        for stage, (groups, scores) in stages.items():
            primary = {"open": "first", "persian": "forward", "actions": "linked", "bridge": "19"}[
                first
            ]
            for variant in sorted(set.union(*(set(t) for t in groups.values())) - {primary}):
                count = Counter()
                for g, items in groups.items():
                    if variant not in items:
                        continue

                    def value(t):
                        return min(scores[items[t][1], i] for i in (1, 2))

                    d = value(primary) - value(variant)
                    count[(d > 0) - (d < 0)] += 1
                comparison.append([stage, primary, variant, count[1], count[0], count[-1]])
    write(
        data,
        "grade-totals",
        "stage kind cases reader1_clear reader2_clear both_clear both_at_least_partial equal",
        result,
    )
    write(
        data,
        "continued",
        "group kind opening longer first1 first2 longer1 longer2 all_clear",
        paired,
    )
    write(data, "compared", "stage primary alternative higher same lower", comparison)


def checklist(data):
    for k in (
        "open",
        "next",
        "persian",
        "extra",
        "bridge",
        "full",
        "spacing",
        "extended",
        "continuity",
    ):
        packet(data, k)
    simple = read(data, "phases")
    sums = []
    for lang in ("ar", "fa", "-", "all"):
        for phase in range(15):
            rows = [
                r for r in simple if int(r["offset"]) == phase and lang in (r["language"], "all")
            ]
            totals = [sum(int(r[k]) for r in rows) for k in list(rows[0])[3:]]
            assert totals[-4] == sum(totals[-3:])
            sums.append([lang, phase, *totals])
    write(data, "phases-totals", "language offset " + " ".join(list(simple[0])[3:]), sums)


if __name__ == "__main__":
    test()
    data = Path(sys.argv[1])
    checklist(data)
    if len(sys.argv) == 2:
        summarize(data)
