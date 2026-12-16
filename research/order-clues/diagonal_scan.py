"""Find repetitions of the BH00181 construction and trace each unbroken diagonal.
The balanced comparison uses row wraparound, never an extension of the source.
"""

from collections import Counter, defaultdict
from itertools import groupby
import sys
from diagonal_packet import START, PIN, N, grid, diagonal, offsets
from distance_cases import digest
from distance_model import HERE
from number_lookup import write
from read_screen import load
from read_streams import family
from nine_frame import books

VARY = (2, 3, 5)
FIXED = (0, 1, 4)
WORDS = ["الا", "ان", "قد"]


def matches(w, i, j):
    return w[i] == w[j] and w[i + 1] == w[j + 1] and w[i + 4] == w[j + 4]


def runs(w):
    # Each maximal run at a phase is found once. Record every eligible starting point.
    for i in range(len(w) - 35):
        if not matches(w, i, i + 6) or (i >= 6 and matches(w, i - 6, i)):
            continue
        j = i + 12
        while j + 6 <= len(w) and matches(w, i, j):
            j += 6
        if j - i < 36:
            continue
        sizes = [len(set(w[i + c : j : 6])) for c in VARY]
        if min(sizes) < 3:
            continue
        # The earliest allowed end for this maximal start and the last allowed start
        # for this maximal end. Count all (start, end) pairs without a quadratic scan.
        tot = 0
        distinct = [Counter() for c in VARY]
        left = i
        first = None
        last = None
        for right in range(i, j, 6):
            for c, d in zip(VARY, distinct):
                d[w[right + c]] += 1
            while min(map(len, distinct)) >= 3 and right - left >= 30:
                if first is None:
                    first = (right - i) // 6 + 1
                last = left
                tot += (j - right) // 6
                for c, d in zip(VARY, distinct):
                    term = w[left + c]
                    d[term] -= 1
                    if not d[term]:
                        del d[term]
                left += 6
        assert last is not None
        actions = w[i + 5 : j : 6]
        longest = max(
            [len(list(g)) for b, g in groupby(actions, lambda t: t.startswith("است")) if b] or [0]
        )
        yield dict(
            i=i,
            stop=j,
            length=(j - i) // 6,
            fixed=[w[i + c] for c in FIXED],
            variety=sizes,
            initial=first,
            starts=(last - i) // 6 + 1,
            all_windows=tot,
            ist=sum(t.startswith("است") for t in actions),
            longest_ist=longest,
        )


def verify():
    # A separate brute-force count on a small construction with repeated variables and a tail.
    for n in range(6, 23):
        w = (
            ["q"]
            + [str(t) for x in range(n) for t in ("a", "b", x % 4, x % 5, "e", x // 3)]
            + ["z"]
        )
        count = 0
        for i in range(len(w) - 35):
            for j in range(i + 36, len(w) + 1, 6):
                if (
                    all(len(set(w[i + c : j : 6])) == 1 for c in FIXED)
                    and min(len(set(w[i + c : j : 6])) for c in VARY) >= 3
                ):
                    count += 1
        assert count == sum(t["all_windows"] for t in runs(w))
    return 17


def straight(g):
    ret = []
    for s in range(-4, 5):
        for r in range(N):
            if not (0 <= r - 2 * s < N and 0 <= r + 3 * s < N):
                continue
            idx = offsets(r, s)
            assert all(y - x == 1 + s * 6 for x, y in zip(idx, idx[1:]))
            ret.append(
                dict(
                    row=r + 1,
                    slope=s,
                    gap=1 + s * 6,
                    indices=idx,
                    sha256=digest(diagonal(g, r, s)),
                )
            )
    assert len(ret) == 107
    return ret


def selected(w, at, raw, g):
    out = []
    for r in raw:
        seq = [w[j - 1] for j in r["positions"]]
        assert digest(seq) == r["digest"]
        use = []
        for index in range(len(seq) - 5):
            j = r["positions"][index]
            if (j - START) % 6 == 0 and j >= START and j + 35 < START + N * 6:
                subject = (j - START) // 6 + 2
                assert seq[index : index + 6] == diagonal(g, subject, 1)
                use.append(
                    dict(first=index + 1, subject=subject + 1, positions=offsets(subject, 1))
                )
        assert r["kind"] == "next" or len(use) == 3
        out.append(
            dict(
                uid=r["uid"],
                kind=r["kind"],
                subject=r["case"],
                begin=at(r["positions"][0] - 1),
                end=at(r["positions"][-1] - 1),
                through=use,
            )
        )
    return out


def run(paths):
    g, p = grid(paths[0])
    template = " ".join(WORDS)
    labels = load(HERE / "distance-ratings.json")["rows"]
    raw = [
        r for r in labels if r["pin"] == PIN and r["kind"] in ("planned", "supplement", "next")
    ]
    census = []
    volume = defaultdict(Counter)
    transferred = {}
    for k, w, at in books(paths):
        label = k[:2]
        counts = volume[label]
        counts.update(works=1, words=len(w), possible_starts=max(0, len(w) - 35))
        if k == PIN:
            winner = selected(w, at, raw, g)
            assert w[START - 1 : START - 1 + 6 * N] == sum(g, [])
        for hit in runs(w):
            i = hit.pop("i")
            stop = hit.pop("stop")
            z = dict(
                pin=k,
                group=family(k),
                first=i + 1,
                last=stop,
                start=at(i),
                end=at(stop - 1),
                **hit,
            )
            counts.update(runs=1, starts=z["starts"], windows=z["all_windows"])
            census.append(z)
            if family(k) != family(PIN) and z["length"] >= 20 and z["group"] not in transferred:
                pos = [i + 1 + h * 7 for h in range(18)]
                assert pos[-1] <= stop
                # Include the matching horizontal clauses for inspection at subjects 3,10,17.
                counterparts = [[i + 1 + 6 * r + j for j in range(6)] for r in (2, 9, 16)]
                transferred[z["group"]] = dict(
                    pin=k,
                    first=i + 1,
                    positions=pos,
                    source=counterparts,
                    digest=digest(w[j - 1] for j in pos),
                )
    special = [z for z in census if " ".join(z["fixed"]) == template]
    assert any(v["pin"] == PIN and v["first"] == START and v["length"] == 23 for v in special)
    sums = {}
    for label in ("BB", "BH", "AB", "IT", "all"):
        keep = [s for s in census if label == "all" or s["pin"].startswith(label)]
        sums[label] = dict(
            works=len(set(v["pin"] for v in keep)),
            groups=len(set(v["group"] for v in keep)),
            max_length=max([z["length"] for z in keep] or [0]),
            frames=len(keep),
            tail20=sum(v["length"] >= 20 for v in keep),
            all_ist=sum(v["ist"] == v["length"] for v in keep),
            starts=sum(v["starts"] for v in keep),
            windows=sum(v["all_windows"] for v in keep),
        )
    return dict(
        note="A maximal run holds slots 1, 2 and 5 fixed. Each variable column has at least three types. Six rows minimum. Overlapping phases retained. Starts count all valid first rows. Windows count all possible start and end pairs. An overlapping window is not an independent observation. Positions from one. Digests use the normalized joined words with one space between them.",
        tests=verify(),
        volume=volume,
        summary=sums,
        matched=special,
        transferred=transferred,
        selected=winner,
        straight=straight(g),
        runs=census,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
