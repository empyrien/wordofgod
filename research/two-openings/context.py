"""Descriptive checks on the exposed settings. Report counts, never infer authorial intent."""

import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

from across import source_map, tag, write
from copies import norm
from exchange import read


def report(raw, out):
    src = source_map(raw, {"BB00003", "BH00152", "BH02252"})
    b, w, t = src["BB00003"]
    # Search compact strings one paragraph at a time to allow for word spacing.
    blocks = ["".join(norm(s) for s in t[a:z]) for a, z in pairwise([0] + b)]
    terms = {
        "praise-short": "يسبح له من في السموات و الارض و ما بينهما",
        "praise-long": "يسبح له من في السموات و من في الارض و ما بينهما",
        "first-short": "يسجد له من في السموات و الارض و ما بينهما",
        "first-long": "يسجد له من في السموات و من في الارض و ما بينهما",
        "duration": "من اول الذي لا اول له الي اخر الذي لا اخر له",
        "duration-warning": "من اول الذي لا اول له الي اخر الذي لا اخر له فلترهبن",
        "short-join": "كل ما عملتم لله باحتجابكم",
    }
    details = []
    for k, q in terms.items():
        ids = [j for j, z in enumerate(blocks, 1) if norm(q) in z]
        details.append([k, len(ids), " ".join(map(str, ids))])
    write(out, "parallels", "pattern paragraphs numbers", details)
    firsts = (150797, 216145, 239307)
    length = next(k for k in range(240) if len({w[p + k - 1] for p in firsts}) > 1)
    write(
        out,
        "reused",
        "work paragraph begins length normalized_sha256",
        [
            [
                "BB00003",
                bisect_left(b, a) + 1,
                a,
                length,
                tag(" ".join(map(str, w[a - 1 : a - 1 + length]))),
            ]
            for a in firsts
        ],
    )
    b, w, t = src["BH00152"]
    write(
        out,
        "children",
        "work paragraph word term",
        [
            ["BH00152", bisect_left(b, i) + 1, i, x]
            for i, x in enumerate(t, 1)
            if norm(x) in ("اولاد", "اطفال")
        ],
    )
    links = read(out, "available")
    stats = []
    grouped = defaultdict(dict)
    for x in links:
        m = x["group"].split("-")[0]
        arm = x["group"].split("-")[-1]
        g = grouped[(m, arm, x["kind"])]
        g.setdefault(x["group"], []).append(x)
    src = source_map(raw, {x["work"] for x in links})
    for (m, a, k), groups in sorted(grouped.items()):
        for slot in range(len(next(iter(groups.values())))):
            rows = [q[slot] for q in groups.values()]
            pos = Counter((r["work"], r["start"]) for r in rows)
            labels = Counter(src[r["work"]][1][int(r["start"]) - 1 : int(r["end"])] for r in rows)
            stats.append(
                [
                    m,
                    a,
                    k,
                    slot + 1,
                    len(rows),
                    len(pos),
                    len(labels),
                    max(labels.values()),
                    len({int(r["entry"]) % 19 for r in rows}),
                ]
            )
    write(
        out,
        "reuse",
        "method set arm slot selections distinct_spans distinct_strings max_repeats entry_classes",
        stats,
    )
    print("Shared normalized start", length, "paragraphs", [(r[0], r[1]) for r in details])


if __name__ == "__main__":
    report(*map(Path, sys.argv[1:]))
