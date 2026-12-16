"""Locate cross-name minimal contexts in the pinned inventory, including exact duplicates."""

import json, sys
from collections import Counter, defaultdict
from pathlib import Path
from itertools import combinations
from stage import read
from positions import val
from parallel import PREFIX

KEY = PREFIX.split()
M = "محمد"
N = "نبيل"


def overlap(a, b):
    for j, (s, t) in enumerate(zip(a, b)):
        if s != t:
            return j
    return min(len(a), len(b))


def locations(first, second):
    return [first[:3], second[:3]]


def study(cache, proof=None):
    records = defaultdict(list)
    for k, i, t in read(cache):
        if "قبل" not in t or (M not in t and N not in t):
            continue
        w = t.split()
        for j in range(2, len(w)):
            if w[j] not in (M, N) or w[j - 1] != "قبل":
                continue
            if w[j - 2] not in (
                "علي",
                "عليا",
                "العلي",
                "العليا",
                "وعلي",
                "وعليا",
                "بعلي",
                "وبعلي",
            ):
                continue
            strict = w[j - len(KEY) : j] == KEY if j >= len(KEY) else False
            records[k[:2]].append((k, i, j + 1, w[j], w[:j][::-1], w[j + 1 :], strict))
    out = {}
    for a, entries in records.items():
        pairs = []
        same = []
        for x, y in combinations(entries, 2):
            if x[0] == y[0]:
                continue
            left = overlap(x[4], y[4])
            right = overlap(x[5], y[5])
            if x[3] == y[3]:
                if x[6] and y[6] and left + right >= 14:
                    same.append(locations(x, y) + [left, right, x[3]])
                continue
            if x[3] == N:
                x, y = y, x
            assert x[3] == M and y[3] == N
            pair = dict(
                m=x[:3],
                n=y[:3],
                left=left,
                right=right,
                strict=x[6] and y[6],
                value=val("".join(x[4][:left]) + x[3] + "".join(x[5][:right])),
                length=sum(map(len, x[4][:left] + x[5][:right])) + len(x[3]),
            )
            assert pair["value"] == val("".join(y[4][:left]) + y[3] + "".join(y[5][:right]))
            if left + right >= 10 and proof:
                print(
                    x[:3],
                    y[:3],
                    left,
                    right,
                    " ".join(x[4][:left][::-1]),
                    "_",
                    " ".join(x[5][:right]),
                    file=proof,
                )
            pairs.append(pair)

        def frontier(rows):
            return [
                r
                for r in rows
                if not any(
                    q["left"] >= r["left"]
                    and q["right"] >= r["right"]
                    and q["left"] + q["right"] > r["left"] + r["right"]
                    for q in rows
                )
            ]

        def summarize(rows):
            return dict(
                pairs=len(rows),
                left_right=Counter((str(r["left"]) + "," + str(r["right"])) for r in rows),
                longest=max((r["left"] + r["right"] for r in rows), default=0),
                frontier=frontier(rows),
            )

        out[a] = dict(
            tokens=Counter(r[3] for r in entries),
            all=summarize(pairs),
            strict=summarize([s for s in pairs if s["strict"]]),
            repeated_contexts=same,
        )
    return out


if __name__ == "__main__":
    proof = open(sys.argv[3], "w", encoding="utf8") if len(sys.argv) > 3 else None
    data = study(sys.argv[1], proof)
    Path(sys.argv[2]).write_text(
        json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf8"
    )
    for a, z in data.items():
        print(
            a,
            z["tokens"],
            [(l, z[l]["longest"], len(z[l]["frontier"])) for l in ["strict", "all"]],
        )
