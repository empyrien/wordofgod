"""Eligible four-title runs, action slots without repairing any verb, and exact clause frames.
Use independently enumerated orders of actions as a language baseline, including traditional order.
"""

from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
import sys
from names import write, dump
from sources import works
from colours import index
from square import windows, fragment
from gems import positions, ROLE
from acts import VERB
from corners import SIDE, side_pattern

MORE_SIDES = SIDE | {
    pre + word + end: result
    for pre in ("", "و", "ف", "ب", "من", "ال", "وال", "فال", "عن")
    for result, terms in (("L", "شمائل شمايل شمال يسار"), ("R", "يمين ايمان"))
    for word in terms.split()
    for end in ("", "كم", "ك", "هم", "ه", "نا")
}


STATIONS = index(("اول", "اخر", "ظاهر", "باطن"))
WIDE = VERB | {
    p + t: c
    for p in ("ل", "ول", "فل", "لي", "فلي", "ولي")
    for t, c in VERB.items()
    if t[:1] in ("ي", "ن", "ت")
}
ALL = "1234"
PERMS = list(map("".join, permutations(ALL)))


def sequence(w, look):
    return "".join(look[t] for t in w if t in look)


def frame(x, rows):
    w = x.w
    for i in range(len(w) - 31):
        if w[i] != w[i + 8] or w[i] != w[i + 16] or w[i] != w[i + 24]:
            continue
        if w[i + 1] != w[i + 9] or w[i + 1] != w[i + 17] or w[i + 1] != w[i + 25]:
            continue
        section = [w[j : j + 8] for j in range(i, i + 32, 8)]
        fixed = "".join("1" if len(set(slot)) == 1 else "0" for slot in zip(*section))
        phrase = " ".join(w[i : i + 32])
        exact = all(v[:2] == ["قل", "هو"] and v[4:7] == ["كل", "شيء", "افلا"] for v in section)
        rows["frame"].append(
            (
                x.key,
                x.loc(i),
                x.loc(i + 31),
                int(x.at[i][0] == x.at[i + 31][0]),
                fixed,
                int(exact),
                len(set(" ".join(v) for v in section)),
                sequence([v[2] for v in section], STATIONS),
                sequence([v[3] for v in section], WIDE),
                phrase,
            )
        )


def runs(x, rows, counts):
    w = x.w
    verbs = positions(w, WIDE)
    for _, q in windows(verbs):
        if x.at[q[0][0]][0] == x.at[q[3][0]][0]:
            counts["actions"]["".join(t for i, t in q)] += 1
    for kind, lex in [("exact", STATIONS), ("expanded", ROLE)]:
        z = positions(w, lex)
        for off, q in windows(z):
            a = q[0][0]
            b = q[3][0]
            same = x.at[a][0] == x.at[b][0]
            order = "".join(t for i, t in q)
            if kind == "exact" and same:
                counts["titles"][order] += 1
            for direction in (1, -1):
                result = ""
                details = []
                for i, t in q:
                    found = "-"
                    for j in (i + direction * d for d in range(1, 5)):
                        if not 0 <= j < len(w) or x.at[j][0] != x.at[i][0] or w[j] in lex:
                            break
                        if w[j] in WIDE:
                            found = WIDE[w[j]]
                            break
                    result += found
                    details.append(
                        fragment(x, i, i, 1 if direction == 1 else 4, 4 if direction == 1 else 1)
                    )
                matches = sum(t == u for t, u in zip(order, result))
                code = "".join(dict(zip(order, result))[t] for t in ALL)
                rows["terms"].append(
                    (
                        x.key,
                        kind,
                        x.loc(a),
                        x.loc(b),
                        int(same),
                        direction,
                        order,
                        result,
                        code,
                        4 - result.count("-"),
                        matches,
                        side_pattern(order, "point"),
                        side_pattern(order, "throne"),
                        " | ".join(details),
                    )
                )
    # Side pairs in sequences with the actual names, not just position in an enumeration.
    for family, v in [("title", STATIONS), ("action", WIDE)]:
        z = positions(w, v)
        for i, (a, t) in enumerate(z):
            if t not in "1324" or i + 1 >= len(z):
                continue
            b, u = z[i + 1]
            if a + 40 < b or x.at[a][0] != x.at[b][0] or t + u not in ("13", "31", "24", "42"):
                continue
            side = sequence(w[max(0, a - 6) : b + 7], MORE_SIDES)
            if not side:
                continue
            rows["sides"].append(
                (x.key, x.loc(a), x.loc(b), family, t + u, side, fragment(x, a, b, 6, 6))
            )


def main(folder):
    rows = defaultdict(list)
    out = {k: dict(titles=Counter(), actions=Counter()) for k in ("BB", "BH")}
    for x in works(Path(folder)):
        if x.author not in out:
            continue
        frame(x, rows)
        local = dict(titles=Counter(), actions=Counter())
        runs(x, rows, local)
        for k, v in local.items():
            out[x.author][k].update(v)
            for name, n in v.items():
                rows["perms"].append((x.key, k, name, n))
    write(
        "four-frames.csv.gz",
        "work start end same fixed exact distinct titles actions text",
        rows["frame"],
    )
    write(
        "four-actions.csv.gz",
        "work kind start end same direction order actions mapping coverage hits point throne sites",
        rows["terms"],
    )
    write("four-vertical.csv", "work start end family order sides text", rows["sides"])
    write("four-counts.csv", "work family order windows", rows["perms"])
    for p, h in out.items():
        trials = [r for r in rows["terms"] if r[0][:2] == p and r[1] == "exact" and r[5] == 1]
        h["coverage"] = Counter(r[9] for r in trials)
        h["full"] = Counter(r[8] for r in trials if r[9] == 4)
        h["after"] = Counter(r[8] for r in trials if r[4] and r[9] == 4)
        h["template"] = sum(r[0][:2] == p and r[5] for r in rows["frame"])
        h["starts"] = sum(r[0][:2] == p for r in rows["frame"])
        h["eight"] = sum(
            r[0][:2] == p and all(r[4][k] == "1" for k in (0, 1, 4, 5, 6)) for r in rows["frame"]
        )
        # Descriptive resampling of whole observed permutations, not a p-value.
        pair = h["titles"].total() * h["actions"].total()
        h["coincidences"] = {
            m: sum(h["titles"][v] * h["actions"]["".join(m[int(t) - 1] for t in v)] for v in PERMS)
            for m in PERMS
        }
        h["possible"] = pair
        assert sum(h["coincidences"].values()) == pair
        for label, skip, same_ok in [("different", "", False), ("without_book", "BB00003", False)]:
            works2 = defaultdict(lambda: dict(titles=Counter(), actions=Counter()))
            for work, kind, order, n in rows["perms"]:
                if work[:2] == p and work != skip:
                    works2[work][kind][order] += n
            pairs = matches = reverse = 0
            for src, a in works2.items():
                for target, b in works2.items():
                    if not same_ok and src == target:
                        continue
                    pairs += a["titles"].total() * b["actions"].total()
                    for z, n in a["titles"].items():
                        matches += n * b["actions"][z]
                        reverse += n * b["actions"][z[::-1]]
            h[label] = dict(pairs=pairs, matches=matches, reverse=reverse)
    r = next(t for t in rows["frame"] if t[0] == "BB00003" and t[1] == "2365.1")
    assert r[4:9] == ("11001110", 1, 4, "1234", "1234")
    write(
        "four-mask.csv",
        "passage station predicted action question",
        [
            (f"2365.{3 + 8 * i}", c[2], t, c[3], c[7])
            for i, t in enumerate(["يخلق", "يرزق", "يميت", "يحيي"])
            if (c := r[9].split()[8 * i : 8 * i + 8])
        ],
    )
    dump("four-results.json", out)


if __name__ == "__main__":
    main(sys.argv[1])
