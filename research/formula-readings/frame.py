"""Measure order across 'it ended' and a return to a first-person voice.
python3 -B research/formula-readings/frame.py RAW OUTPUT PRIVATE
"""

import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path

from numeral_advice import alphabet, records, write

FOLD = str.maketrans("ةى", "هي")
HANDS = {"خادم", "وخادم", "بخادم"}
SPLIT = "انتهي"
KNOWN = "BH00388"
CUT = 430


def triples(x):
    return zip(x, x[1:], x[2:])


def anchors(w):
    used = set()
    for i, u in enumerate(w):
        if i < 100 or i + 101 > len(w) or not u.endswith(SPLIT):
            continue
        for name, valid in (
            ("scribe", u == SPLIT and HANDS.intersection(w[i + 1 : i + 11])),
            ("more", HANDS.intersection(w[i + 1 : i + 41] + w[-40:])),
            ("all", u == SPLIT),
        ):
            if valid and name not in used:
                used.add(name)
                yield name, i


def hits(w, a, b, i, limit, df):
    l = defaultdict(list)
    r = defaultdict(list)
    for mapping, x, y in [(l, a, b), (r, i + 1, min(len(w), i + 1 + CUT))]:
        for s, t in enumerate(triples(w[x:y]), x):
            mapping[t].append(s)
    out = []
    for t, positions in l.items():
        if len(positions) != 1 or len(r.get(t, [])) != 1 or df[t] > limit:
            continue
        m, n = positions[0], r[t][0]
        if any(abs(m - x) < 3 or abs(n - y) < 3 for x, y, _ in out):
            continue
        out.append((m, n, t))
    return out


def tail(p, n):
    return sum(comb(n, v) for v in range(p, n + 1)) / 2**n if n else 1.0


def sign(v):
    return int(v > 0) - int(v < 0)


def analyse(root, out, private):
    _, t = alphabet(root)
    v = [s.translate(FOLD) for s in t]
    chosen = defaultdict(dict)
    fams = set()
    for p, f, l, b, h in records(root, ("BH",)):
        if p == KNOWN:
            pilot = f
        if not h:
            continue
        fams.add(f)
        w = [v[i] for i in h]
        for label, k in anchors(w):
            prev = chosen[label].get(f)
            if prev is None or (-len(w), p) < (-len(prev[3]), prev[0]):
                chosen[label][f] = p, l, b, w, k
    # Count only the triples that can occur in comparisons. Each family is one vote.
    interest = set()
    for a in chosen.values():
        for _, _, _, w, k in a.values():
            interest.update(triples(w[k + 1 : k + 1 + CUT]))
    in_family = defaultdict(set)
    for p, f, l, b, h in records(root, ("BH",)):
        w = [v[i] for i in h]
        in_family[f].update(interest.intersection(triples(w)))
    df = Counter(t for bag in in_family.values() for t in bag)
    stats = []
    endings = []
    matches = []
    settings = []
    tally = []
    parts = []
    for label in ("scribe", "more", "all"):
        docs = chosen[label]
        for f, (p, l, b, w, k) in sorted(docs.items()):
            sample = "pilot" if f == pilot else "test"
            size = min(k, CUT)

            def par(j):
                return bisect_right(b, j) + 1

            settings.append(
                [
                    label,
                    sample,
                    p,
                    f,
                    l,
                    len(w),
                    k + 1,
                    par(k),
                    size,
                    min(len(w) - k - 1, CUT),
                    max(0, 2 * size - k),
                ]
            )
            parts.append([label, sample, p, par(k), " ".join(w[k - 14 : k + 16])])
            for flavor, limit in [("rare", len(fams) // 100), ("any", len(fams))]:
                for where, lo in [("opening", 0), ("end", k - size)]:
                    z = hits(w, lo, lo + size, k, limit, df)
                    right = [n for m, n, t in z]
                    fw = sum(a < b for a, b in combinations(right, 2))
                    rv = comb(len(z), 2) - fw
                    stats.append(
                        [label, sample, p, f, flavor, where, len(z), fw, rv, sign(fw - rv)]
                    )
                    for j, (a, c, t) in enumerate(z, 1):
                        loc = [
                            label,
                            sample,
                            p,
                            f,
                            flavor,
                            where,
                            j,
                            a + 1,
                            c + 1,
                            par(a),
                            par(c),
                            df[t],
                        ]
                        matches.append([*loc, sha256(" ".join(t).encode()).hexdigest()])
                        if where == "opening":
                            nxt = w[c + 3] if c + 3 < len(w) else ""
                            old = w[a + 3] if a + 3 < len(w) else ""
                            endings.append(
                                [
                                    *loc[:7],
                                    c + 4 if nxt else 0,
                                    int(bool(nxt and nxt == old)),
                                    sorted(right).index(c) + 1,
                                    sha256(nxt.encode()).hexdigest() if nxt else "",
                                ]
                            )
                        parts.append(
                            [
                                label,
                                sample,
                                p,
                                par(c),
                                " | ".join(
                                    [
                                        " ".join(w[a - 3 : a + 7] if a >= 3 else w[: a + 7]),
                                        " ".join(w[c - 3 : c + 7]),
                                    ]
                                ),
                            ]
                        )
        for flavor in ("rare", "any"):
            selected = [x for x in stats if x[0] == label and x[1] == "test" and x[4] == flavor]
            opening = [x for x in selected if x[5] == "opening"]
            final = [x for x in selected if x[5] == "end"]
            assert [x[2] for x in final] == [x[2] for x in opening]
            for s, vars in [
                ("order", [x[-1] for x in opening]),
                ("end_order", [x[-1] for x in final]),
                ("preference", [sign(x[6] - y[6]) for x, y in zip(opening, final)]),
            ]:
                yes = vars.count(1)
                no = vars.count(-1)
                p = tail(yes, yes + no)
                check = final if s == "end_order" else opening
                tally.append(
                    [
                        label,
                        flavor,
                        s,
                        len(fams),
                        len(vars),
                        sum(x[6] > 0 for x in check),
                        sum(x[6] > 1 for x in check),
                        max((x[6] for x in check), default=0),
                        yes,
                        no,
                        len(vars) - yes - no,
                        format(p, ".12g"),
                        int(yes + no >= 10 and p <= 0.01),
                    ]
                )
    print(
        "families", len(fams), "pilot", *[r for r in stats if r[1] == "pilot" and r[0] == "scribe"]
    )
    print(*[r for r in tally if r[1] == "rare"], sep="\n")
    out.mkdir(exist_ok=True, parents=True)
    private.mkdir(exist_ok=True, parents=True)
    write(
        out,
        "frame-anchors",
        "rule sample work family language words mark paragraph left right overlap",
        settings,
    )
    write(out, "frame-hits", "rule sample work family option side hits forward reverse sign", stats)
    write(
        out,
        "frame-matches",
        "rule sample work family option side index left right paragraph1 paragraph2 families sha256",
        matches,
    )
    write(
        out,
        "frame-next",
        "rule sample work family option side index follower same native_rank sha256",
        endings,
    )
    write(
        out,
        "frame-counts",
        "rule option test families records present multi max forward reverse ties upper passes",
        tally,
    )
    write(private, "frame-check", "rule sample work paragraph text", parts)


if __name__ == "__main__":
    analyse(*map(Path, sys.argv[1:]))
