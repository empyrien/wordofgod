"""Recheck the Báb's nearest full event sequence to the Temple pattern.
Internal offsets zero-based, right end excluded. Saved spans inclusive, 1-based.
"""

from bisect import bisect_right
from collections import Counter
from itertools import groupby
import sys
from temple import all_six, ORDER, SOURCES
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET
from official_openings import joined
from number_lookup import write
from temple_controls import read_record
from intact_spans import library

TAG = ("يا", "الهي", "في", "كل")


def one_edit(a, b):
    if len(a) == len(b):
        return sum(u != v for u, v in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    if len(b) != len(a) + 1:
        return False
    k = 0
    while k < len(a) and a[k] == b[k]:
        k += 1
    return a[k:] == b[k + 1 :]


def analyze(w, starts, ids):
    def at(i):
        p = bisect_right(starts, i) - 1
        return [ids[p], i - starts[p] + 1]

    def loc(a, b):
        u, v = at(a), at(b - 1)
        return dict(span=[a + 1, b], start=u, end=v, cross=u[0] != v[0])

    def fmt(rows):
        s = "".join("A" if t == 0 else "B" for i, j, t in sorted(rows))
        return dict(n=len(s), order=s, palindrome=s == s[::-1], target=s == ORDER)

    # Hold A fixed and vary B. Keep all choices and separately nearest valid ends.
    def hits(flat):
        ends = [i for i in range(len(w) - 1) if w[i : i + 2] == TAG[2:]]
        ans = []
        for i in range(len(w) - 3):
            if w[i : i + 2] != TAG[:2]:
                continue
            for j in ends[bisect_right(ends, i + 1) :]:
                if not flat and at(i)[0] != at(j + 1)[0]:
                    break
                if j - i <= 21 or not ans or ans[-1][0] != i:
                    ans.append((i, j + 2, j - i - 2))
                if j - i > 21:
                    break
        return ans

    within = hits(False)
    full = hits(True)
    main = [r for r in within if r[2] <= 6]
    ins = [" ".join(w[i + 2 : j - 2]) for i, j, t in main if t]
    obs = read_record("BB00011", w, starts, ids)
    known = next(r for r in obs if r["anchors"] == TAG)
    assert known["streams"]["packed"]["order"] == fmt(main)["order"] == "AABBBABBBAA"
    assert [r["span"] for r in known["retained"]] == [[i + 1, j] for i, j, t in main if t]
    assert len(ins) == 6
    lo, hi = main[4][1], main[6][0]
    assert at(lo - 1) == [170, 134] and at(hi) == [245, 33]

    def details(row):
        a, b, t = row
        return dict(
            **loc(a, b), gap=t, middle=w[a + 2 : b - 2] if t <= 6 else None, after=w[b : b + 1]
        )

    def positions(items):
        near = [next(g) for _, g in groupby(items, lambda t: t[0])]
        return dict(
            all_through_19=[details(r) for r in items if r[2] <= 19],
            nearest=[details(r) for r in near],
            by_gap={
                str(threshold): {
                    k: fmt([r for r in source if r[2] <= threshold])
                    for k, source in [("all", items), ("first", near)]
                }
                for threshold in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 19)
            },
            unlimited_nearest=fmt(near),
        )

    def intersect(i, j, a, b):
        return i < b and a < j

    def expand(i, j, changes):
        # Every noncontiguous B is kept. Remove only those events the variant displaces.
        overlap = [h + 1 for h, (a, b, t) in enumerate(main) if intersect(i, j, a, b)]
        rep = [r for h, r in enumerate(main) if h + 1 not in overlap] + [(i, j, 0)]
        return dict(
            **loc(i, j),
            tests=changes,
            words=w[i:j],
            overlaps=overlap,
            overlaps_plain=[h for h in overlap if main[h - 1][2] == 0],
            channel="before"
            if j <= lo
            else "middle"
            if i >= lo and j <= hi
            else "after"
            if i >= hi
            else "straddle",
            order_if_substituted=fmt(rep)["order"],
        )

    merged = {TAG[:r] + (TAG[r] + TAG[r + 1],) + TAG[r + 2 :] for r in range(3)}
    near = []
    for i in range(len(w)):
        for z in (3, 4, 5):
            j = i + z
            if j > len(w):
                continue
            s = w[i:j]
            if s == TAG:
                continue
            tests = []
            if s in merged:
                tests.append("join")
            if s[0] in ("ويا", "فيا") and s[1:] == TAG[1:]:
                tests.append("conjunction")
            if one_edit(s, TAG):
                tests.append("word")
            if one_edit(" ".join(s), " ".join(TAG)):
                tests.append("letter_with_spaces")
            if one_edit("".join(s), "".join(TAG)):
                tests.append("letter_no_spaces")
            if tests:
                near.append(expand(i, j, tests))

    # Independent positions require no overlap with an event. Report *every*
    # replacement window above, and deterministic earliest-end packing here.
    def add(key):
        variants = [r for r in near if not r["overlaps"] and (key == "any" or key in r["tests"])]
        picked = []
        for r in sorted(variants, key=lambda r: r["span"][::-1]):
            i, j = r["span"]
            if not picked or i > picked[-1][1]:
                picked.append((i - 1, j, 0))
        return dict(
            independent_candidates=len(variants),
            packed_spans=[[i + 1, j] for i, j, t in picked],
            all_packed=fmt(main + picked),
            middle_packed=fmt(main + [r for r in picked if r[0] >= lo and r[1] <= hi]),
        )

    count = Counter()
    for r in near:
        if not r["overlaps"]:
            count[r["channel"]] += 1
    m = hi - lo
    # Every complete sliding window of the actual interval length. Endpoints
    # cannot be counted twice inside one window. Overlaps among trials persist.
    peers = Counter()
    for p in range(len(w) - m + 1):
        peers[
            sum(p < r["span"][0] and r["span"][1] <= p + m for r in near if not r["overlaps"])
        ] += 1
    near_three = [
        dict(**loc(i, i + 4), four=w[i : i + 4])
        for i in range(len(w) - 3)
        if w[i] in ("يا", "ويا", "فيا") and w[i + 1 : i + 3] == TAG[1:3]
    ]
    return dict(
        words=len(w),
        hits=[details(r) for r in main],
        inventory=fmt(main),
        through_329=fmt([r for r in main if at(r[0])[0] <= 329]),
        central=dict(
            **loc(lo, hi),
            words=m,
            plain=[details(r) for r in main if lo <= r[0] < hi and not r[2]],
            exact_new=sum(lo <= r[0] < hi and not r[2] for r in main) - 1,
        ),
        within=positions(within),
        joined_all=positions(full),
        variants=near,
        nonoverlap_by_area=dict(count),
        window_counts=dict(sorted(peers.items())),
        joint={
            k: add(k)
            for k in [
                "join",
                "conjunction",
                "word",
                "letter_with_spaces",
                "letter_no_spaces",
                "any",
            ]
        },
        ya_ilahi_fi=near_three,
        six_orders=all_six(ins),
    )


def supplement(w, ps, ids, path):
    data = Path(path).read_bytes()
    assert sha256(data).hexdigest() == SOURCES[-1]["sha256"]
    official = [
        (e.get("id"), joined("".join(p.itertext())))
        for p in ET.fromstring(data).iter()
        if p.tag.endswith("}p")
        for e in p.iter()
        if e.get("class") == "sf"
    ]
    numbers = [k for k, x in official]
    i = numbers.index("307348187")
    assert numbers[i + 1] == "264433291"
    parts = []
    for t, n in enumerate((331, 332)):
        j = ids.index(n)
        observed = tuple(w[ps[j] : ps[j + 1]])
        f = official[i + t][1]
        assert observed == f
        parts.append(dict(p=n, brl=numbers[i + t], words=len(f), all_equal=f == observed))
    return dict(parts=parts, prev=numbers[i - 1], next=numbers[i + 2])


if __name__ == "__main__":
    assert one_edit("abc", "axbc") and not one_edit("abc", "abc") and one_edit("abcd", "abc")
    for k, w, ps, ids in library(sys.argv[1:4]):
        if k == "BB00011":
            data = analyze(tuple(w), ps, ids)
            data["excerpt"] = supplement(w, ps, ids, sys.argv[4])
            write(data, sys.argv[5])
            break
    else:
        raise ValueError("BB00011 absent")
