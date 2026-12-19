"""Four different names that recur in a second order and two-sided clauses."""

from collections import Counter, defaultdict
from itertools import permutations
import sys
from voice import all_works
from crossed import LABELS
from sources import table, save
from forecast import brl

# 1..4 label the families in the order of the two source passages.
PAIRS = ["قرب قريب", "بعد بعيد", "اول", "اخر", "ظاهر", "باطن", "علو عالي", "دنو دان"]
EXPAND = [
    "مقرب نزديك نزديكي",
    "دور دوري",
    "نخست نخستين",
    "پايان آخرين",
    "اشكار",
    "پنهان",
    "علي اعلي عال ارتفاع بلند رفعت",
    "دني ادني سافل اسفل سفول پست",
]
FAMILIES = "NFOH"  # near, first, outer, high
STRICT = {}
BROAD = {}
for idx, (s, extra) in enumerate(zip(PAIRS, EXPAND)):
    for word in (s + " " + extra).split():
        for join in ("", "و", "ف"):
            for ending in (
                "",
                "ه",
                "ها",
                "هم",
                "ا",
                "كم",
                "ك",
                "نا",
                "تان",
                "ش",
                "شان",
                "م",
                "ي",
                "هما",
                "ين",
                "ون",
                "ة",
            ):
                role = FAMILIES[idx // 2] + str(idx % 2 + 1)
                if word in s.split() and ending in (
                    "",
                    "ه",
                    "ها",
                    "هم",
                    "ك",
                    "كم",
                    "نا",
                    "هما",
                    "ش",
                    "شان",
                    "ي",
                ):
                    STRICT[join + word + ending] = role
                for pre in ("", "ال", "ب", "بال", "ل", "لل", "ك", "كال"):
                    BROAD[join + pre + word + ending] = role
ACTUAL = "1221"
ORDERS = ["".join(z) for z in permutations("1234")]


def changes(x):
    words = x.w
    for mode in ("article", "expanded"):
        tags = [
            (i, LABELS[t][0])
            for i, t in enumerate(words)
            if t in LABELS and LABELS[t][0] in "1234" and (mode == "expanded" or LABELS[t][1] == "ال")
        ]
        sets = []
        for j in range(len(tags) - 3):
            pos, seq = zip(*tags[j : j + 4])
            if (
                len(set(seq)) != 4
                or pos[-1] - pos[0] >= 80
                or max(b - a for a, b in zip(pos, pos[1:])) > 13
            ):
                continue
            sets.append((pos, "".join(seq)))
        for j, (first, a) in enumerate(sets):
            for last, b in sets[j + 1 :]:
                if last[0] - first[-1] > 101:
                    break
                if last[0] <= first[-1]:
                    continue
                diff = "".join(str(a.index(z) + 1) for z in b)
                yield [
                    x.key,
                    mode,
                    a,
                    b,
                    diff,
                    x.refs(first),
                    x.refs(last),
                    " ".join(words[i] for i in first + last),
                ]


def close(pos, limit):
    return pos[-1] - pos[0] < limit and all(q - p <= 13 for p, q in zip(pos, pos[1:]))


def sequences(x, events, counts, rows, mode):
    """Adjacent windows in a family. For the longer test, also count
    the absence of intrusions by any of the other three families."""
    slots = defaultdict(list)
    for n, (i, f, r) in enumerate(events):
        slots[f].append((n, i, r))
    hits = []
    for f, ls in slots.items():
        ref = counts[x.author + "/" + mode + "/single/" + f]
        for j in range(len(ls) - 3):
            ns, pos, seq = zip(*ls[j : j + 4])
            if not close(pos, 40):
                continue
            pattern = "".join(seq)
            ref[pattern] += 1
            if pattern in ("1221", "2112"):
                hits.append((pos[0], pos[-1], f, pattern, pos, ns[0], ns[-1]))
                if x.author in ("BB", "BH"):
                    rows["single"].append(
                        [x.key, mode, f, pattern, x.refs(pos), " ".join(x.w[i] for i in pos)]
                    )
    hits.sort()
    for start in range(len(hits)):
        first = hits[start]
        run = [first]
        # Require the first subsequent nonoverlapping exchange.
        for candidate in hits[start + 1 :]:
            if candidate[0] <= run[-1][1]:
                continue
            if candidate[0] - run[-1][1] > 21 or candidate[1] - first[0] >= 160:
                break
            if candidate[2] in [p[2] for p in run]:
                break
            run.append(candidate)
            span = [p for r in run for p in r[4]]
            order = "".join(r[2] for r in run)
            pattern = " ".join(r[3] for r in run)
            full = int(candidate[-1] - first[-2] + 1 == 4 * len(run))
            counts[x.author + "/" + mode + "/series/" + str(len(run))][order] += 1
            rows["series"].append(
                [x.key, mode, order, pattern, full, x.refs(span), " ".join(x.w[j] for j in span)]
            )
            if len(run) == 4:
                break
    # One mention of each pair (any orientation, no interlopers).
    for j in range(len(events) - 7):
        span = events[j : j + 8]
        if len({f for _, f, _ in span}) != 4:
            continue
        if any(a != b or c == d for (_, a, c), (_, b, d) in zip(span[::2], span[1::2])):
            continue
        ps = tuple(z[0] for z in span)
        if not close(ps, 160):
            continue
        rows["eight"].append(
            [
                x.key,
                mode,
                "".join(s[1] for s in span[::2]),
                "".join(s[2] for s in span),
                x.refs(ps),
                " ".join(x.w[q] for q in ps),
            ]
        )


def main(path, extra, simple, early, volumes):
    rows = defaultdict(list)
    counts = defaultdict(Counter)
    diff = defaultdict(Counter)
    for x in all_works(path, extra, simple, early):
        for r in changes(x):
            diff[x.author + "/" + r[1]][r[4]] += 1
            rows["blocks"].append(r)
        for name, forms in (("lexical", STRICT), ("expanded", BROAD)):
            markers = [(i, *forms[t]) for i, t in enumerate(x.w) if t in forms]
            if len(markers) >= 4:
                sequences(x, markers, counts, rows, name)
    for x in brl(volumes):
        rows["control"].extend(changes(x))
    for k in ("blocks", "control"):
        table(k + ".csv", "id forms start end rule first second terms", rows[k])
    table("doublets.csv", "id forms family order positions words", rows["single"])
    table("opposed-series.csv", "id forms families patterns clean positions words", rows["series"])
    table("once.csv", "id forms families order positions words", rows["eight"])
    save(
        "blocks.json",
        dict(
            blocks={k: {o: v[o] for o in ORDERS} for k, v in diff.items()},
            orders={k: v for k, v in counts.items() if v},
        ),
    )
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
