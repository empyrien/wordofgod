"""Try the published letter recipes as a fixed order of divine names.
Preserve both gaps and exact paragraph boundaries. No skipped names.
"""

import csv
import sys
from collections import Counter, defaultdict
from itertools import permutations
from names import inputs, panel, write, dump, HERE
from sources import Work
from amounts import VALUES
from directions import cue

BASE = tuple(r["name"] for r in csv.DictReader((HERE / "pen-names.csv").open()))
BOTH = "الاول+الاخر"
assert len(BASE) == 86 and BASE[15:17] == ("الاول", "الاخر")
CLAUSES = BASE[:15] + (BOTH,) + BASE[17:]
LISTS = {
    "exact": BASE,
    "clauses": CLAUSES,
    "without_haqq": tuple(t for t in BASE if t != "الحق"),
    "without_habib": tuple(t for t in BASE if t != "الحبيب"),
    "variant": tuple({"الرازق": "الرزاق", "الرؤف": "الرؤوف"}.get(t, t) for t in BASE if t != "الحبيب"),
}
LOOKUPS = {label: {t: i for i, t in enumerate(seq)} for label, seq in LISTS.items()}
DICT = {p + t: t for seq in LISTS.values() for t in seq for p in ("", "و", "ف")}
LEAD = {}
for t in BASE:
    LEAD.setdefault(t[2], t)
FULL = {n: "".join(c for c in LEAD if VALUES[c] in [n, n * 10, n * 100]) for n in range(1, 10)}
FULL = {n: "".join(sorted(s, key=VALUES.__getitem__)) for n, s in FULL.items() if len(s) == 3}
ROW = {c: n for n, s in FULL.items() for c in s}
ORDER = {
    s: "".join(str(row.index(c) + 1) for c in s)
    for row in FULL.values()
    for s in map("".join, permutations(row))
}
PAIRS = {s[:2]: s[2] for row in FULL.values() for s in (row, row[::-1])}
FIRST = ("الاحد", "البصير", "الجليل")


def variants(hits, mode, x):
    index = LOOKUPS[mode]
    last = -1
    for i, (j, t) in enumerate(hits):
        if j <= last:
            continue
        if mode == "clauses" and t == "الاول" and i + 1 < len(hits):
            k, u = hits[i + 1]
            if (
                u == "الاخر"
                and x.at[j][0] == x.at[k][0]
                and (k == j + 1 or (k == j + 2 and x.w[j + 1] == "و"))
            ):
                # a contiguous or single-wa joined compound only
                yield (j, BOTH, k, index[BOTH])
                last = k
                continue
        if t in index:
            yield (j, t, j, index[t])


def mark(x, start):
    w = []
    for k in range(max(0, start - 40), start):
        if x.at[start][0] == x.at[k][0] and (h := cue(x.w[k])):
            w.append(h)
    return "".join(sorted(set("".join(w))))


def key(x):
    return "361" if x.key.startswith("361.") else panel(x)


def run(x, hits, rows, totals):
    if not hits:
        return
    a = key(x)

    for mode, seq in LISTS.items():
        events = list(variants(hits, mode, x))
        for width in (1, 5):
            cnt = totals[mode][a][str(width)]
            cnt["terms"] += len(events)
            for i, (j, t, end, num) in enumerate(events[:-1]):
                k, v, e, m = events[i + 1]
                if k - end > width or x.at[k][0] != x.at[j][0]:
                    continue
                cnt["pairs"] += 1
                nxt = events[i + 2] if i + 2 < len(events) else None
                linked = nxt is not None and nxt[0] - e <= width and x.at[nxt[0]][0] == x.at[j][0]
                if linked:
                    cnt["triples"] += 1
                if mode == "exact" and width == 5:
                    b, c = t[2], v[2]
                    if b == c:
                        cnt["same2"] += 1
                        if linked and nxt[1][2] == b:
                            cnt["same3"] += 1
                    if linked:
                        group = b + c + nxt[1][2]
                        if (t, v, nxt[1]) == FIRST:
                            cnt["units123"] += 1
                        if group in ORDER or group in ("ابج", "جبا"):
                            cnt["group_" + ORDER.get(group, group)] += 1
                            rows["row"].append(
                                (
                                    a,
                                    x.key,
                                    x.refs([j, k, nxt[0]]),
                                    group,
                                    ORDER.get(group, "-"),
                                    " ".join([t, v, nxt[1]]),
                                    int(all(y == LEAD[y[2]] for y in (t, v, nxt[1]))),
                                    mark(x, j),
                                )
                            )
                    if b + c in PAIRS:
                        expected = PAIRS[b + c]
                        actual = nxt[1] if linked else ""
                        direction = "up" if VALUES[c] > VALUES[b] else "down"
                        hit = actual[2:3] == expected
                        exact = actual == LEAD[expected]
                        cnt["open_" + direction] += 1
                        cnt["initial_" + direction] += int(hit)
                        cnt["rep_" + direction] += int(exact)
                        rows["step"].append(
                            (
                                a,
                                x.key,
                                x.refs([j, k] + ([nxt[0]] if linked else [])),
                                ROW[b],
                                direction,
                                t,
                                v,
                                expected,
                                LEAD[expected],
                                actual,
                                int(hit),
                                int(exact),
                                mark(x, j),
                            )
                        )
                d = m - num
                if abs(d) != 1:
                    continue
                fld = "forward" if d == 1 else "reverse"
                cnt[fld + "_pairs"] += 1
                if not 0 <= m + d < len(seq):
                    cnt[fld + "_end"] += 1
                    continue
                target = seq[m + d]
                actual = nxt[1] if linked else ""
                matched = actual == target
                z = mark(x, j)
                gated = "D" in z if d == 1 else "A" in z
                for name, score in (
                    ("possible", 1),
                    ("present", linked),
                    ("ok", matched),
                    ("back", actual == t),
                    ("cue", gated),
                    ("cue_ok", gated and matched),
                ):
                    cnt[fld + "_" + name] += int(score)
                if mode == "exact" and width == 5:
                    rows["continuation"].append(
                        (
                            a,
                            x.key,
                            x.refs([j, k] + ([nxt[0]] if linked else [])),
                            fld,
                            t,
                            v,
                            target,
                            actual,
                            int(matched),
                            int(actual == t),
                            z,
                            int(gated),
                        )
                    )
                if not matched:
                    continue
                if (
                    i
                    and num - events[i - 1][3] == d
                    and j - events[i - 1][2] <= width
                    and x.at[events[i - 1][0]][0] == x.at[j][0]
                ):
                    continue
                last = i + 2
                while last + 1 < len(events):
                    it = events[last + 1]
                    if (
                        it[3] - events[last][3] != d
                        or it[0] - events[last][2] > width
                        or x.at[it[0]][0] != x.at[j][0]
                    ):
                        break
                    last += 1
                items = events[i : last + 1]
                cross = len({f[1][2] for f in items}) > 1
                for tag in ["longest", "cross"] if cross else ["longest"]:
                    cnt[tag] = max(cnt[tag], len(items))
                rows["long"].append(
                    (
                        mode,
                        width,
                        a,
                        x.key,
                        x.refs([f[0] for f in items]),
                        fld,
                        len(items),
                        int(cross),
                        " ".join(f[1] for f in items),
                        z,
                    )
                )


def table():
    tab = list(csv.DictReader((HERE.parent / "two-names" / "names.csv").open()))
    assert len(tab) == 361
    for col in list(tab[0])[4:]:
        yield Work("361." + col, ["ال" + t[col] for t in tab], [(1, i) for i in range(1, 362)])


def main(*args):
    data = defaultdict(list)
    stats = defaultdict(lambda: defaultdict(lambda: defaultdict(Counter)))
    for stream in (inputs(args), table()):
        for x in stream:
            hits = [(j, DICT[t]) for j, t in enumerate(x.w) if t in DICT]
            run(x, hits, data, stats)
    for key, name, h in [
        (
            "long",
            "pen-runs.csv.gz",
            "vocabulary width panel work positions direction terms cross forms markers",
        ),
        ("row", "pen-triples.csv", "panel work positions initials steps forms headwords markers"),
        (
            "step",
            "pen-places.csv.gz",
            "panel work positions digit direction first second expect expected_head next initial representative markers",
        ),
        (
            "continuation",
            "pen-steps.csv.gz",
            "panel work positions direction first second expect next hit back markers licensed",
        ),
    ]:
        write(name, h, data[key])
    dump("pen-transfer.json", dict(rows=FULL, heads=LEAD, results=stats))


if __name__ == "__main__":
    main(*sys.argv[1:])
