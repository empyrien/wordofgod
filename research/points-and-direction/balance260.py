"""All eligible word and disjoint two-pair coincidences. Text stays in place.
At most 20 slots on either side of the anchor, entire pairs inside the bounds.
The rotation test is directional. 40 inclusive = maximum difference 39.
"""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from math import expm1, log1p
import sys

from tears import panels
from nine import raw_weight, stem
from sources import table, save
from connector import FAMILY


@lru_cache(maxsize=300000)
def joinstem(t):
    if t.startswith(("و", "ف")) and len(t) > 3:
        v = t[1:]
        return v[2:] if v.startswith("ال") else v
    return stem(t)


def pairs(nums):
    return [u + v if u and v else 0 for u, v in zip(nums, nums[1:])]


def eligible(positions, z, n=20):
    a = bisect_left(positions, z - n)
    b = bisect_right(positions, z + n - 1)
    if b - a < 2:
        return []
    return [i for i in positions[a:b] if z not in (i, i + 1)]


def suffixes(p, q, words):
    return words[p + 1].endswith("ي") and words[q + 1].endswith("ي")


def distinct(p, q, words):
    return len({words[p], words[p + 1], words[q], words[q + 1]}) == 4


def outcomes(i, li, words):
    # Each category flagged at most once per eligible center.
    seen = set()
    for p, q in combinations(li, 2):
        if q - p < 2:
            continue
        seen.add("two")
        if not distinct(p, q, words):
            continue
        seen.add("distinct")
        a = "after" if i < p else "before" if i > q else "split"
        seen.add(a)
        if q - p == 4:
            seen.add("spacing4")
        if suffixes(p, q, words):
            seen.add("poss")
            if a == "after":
                seen.add("after_poss")
                if q - p == 4:
                    seen.add("after_poss_4")
    return seen


def joint(x, panel, mode, terms, values, idx, stats, rows):
    summary = stats[panel + "/" + mode]
    w = x.w
    for z, s in enumerate(values):
        if not s:
            continue
        summary["eligible"] += 1
        if 250 <= s <= 270:
            summary[str(s)] += 1
            if terms[z] == "مكر":
                summary["makr"] += 1
        candidates = idx.get(s)
        if not candidates or len(candidates) < 2:
            continue
        a = eligible(candidates, z)
        if len(a) < 2:
            continue
        found = outcomes(z, a, w)
        if not found:
            continue
        summary.update(found)
        if 250 <= s <= 270:
            summary.update(str(s) + "_" + key for key in found)
            if terms[z] == "مكر":
                summary.update("makr_" + key for key in found)
        if s == 260 or "after_poss" in found or (panel == "BH" and "distinct" in found):
            for p, q in combinations(a, 2):
                if q - p < 2:
                    continue
                rows["centers"].append(
                    [
                        panel,
                        x.key,
                        mode,
                        x.loc(z),
                        w[z],
                        s,
                        x.loc(p),
                        x.loc(q),
                        p - z,
                        q - z,
                        " ".join([w[p], w[p + 1], w[q], w[q + 1]]),
                        int(distinct(p, q, w)),
                        int(suffixes(p, q, w)),
                    ]
                )


def fixed(x, panel, mode, terms, idx, stats, rows):
    """Exact conditional mean under arbitrary permutations of the anchor labels within work.
    The local two-pair tracks are held fixed. The no-hit probability is hypergeometric.
    """
    pos = idx.get(260, [])
    words = x.w
    n = len(words)
    if not n:
        return
    candidates = set()
    for u, i in enumerate(pos):
        for j in pos[u + 1 : u + 41]:
            if j - i > 39:
                break
            if j - i < 2:
                continue
            candidates.update(range(max(0, j - 19), min(n, i + 21)))
    flags = defaultdict(set)
    for z in sorted(candidates):
        for key in outcomes(z, eligible(pos, z), words):
            flags[key].add(z)
    for match in ("مكر", "260"):
        hits = (
            {i for i, t in enumerate(terms) if t == match}
            if match == "مكر"
            else {i for i, t in enumerate(terms) if raw_weight(t) == 260}
        )
        if not hits:
            continue
        for label in sorted(flags):
            matched = flags[label] & hits
            h = len(flags[label])
            k = len(hits)
            key = panel + "/" + mode + "/" + match + "/" + label
            v = stats[key]
            v["eligible_works"] += 1
            v["observed"] += len(matched)
            v["works"] += int(bool(matched))
            v["possible"] += h
            v["expected"] += k * h / n
            if k > n - h:
                v["certain"] += 1
            else:
                v["log_none"] += sum(log1p(-h / (n - y)) for y in range(k))
            if panel in ("BB", "BH") and label in {"distinct", "after_poss", "after_poss_4"}:
                rows["null"].append(
                    [panel, x.key, mode, match, label, n, k, h, len(matched), x.refs(sorted(matched))]
                )


def permutation(a, b):
    if len(a) != 3 or len(b) != 3 or len(set(a)) != 3 or set(a) != set(b):
        return ""
    return "".join(str(1 + a.index(t)) for t in b)


def borders(x, panel, mode, t, values, idx, stats, rows):
    """Only the endpoints may drop articles. Both intermediate pairs are written."""
    s = stats[panel + "/" + mode]
    w = x.w
    prior = defaultdict(list)
    by_amount = defaultdict(list)
    for i, v in enumerate(values):
        if v:
            by_amount[v].append(i)
        if v and len(t[i]) == 3 and len(set(t[i])) == 3:
            p = prior["".join(sorted(t[i]))]
            for j in p[bisect_left(p, i - 39) :]:
                d = permutation(t[j], t[i])
                s[d + "_positions"] += 1
                if i - j >= 5:
                    s[d + "_possible"] += 1
                    # Only placements with four different, countable objects.
                    ok = set()
                    for r in range(j + 1, i - 1):
                        if raw_weight(w[r]) and raw_weight(w[r + 1]) and w[r] != w[r + 1]:
                            ok.add(r)
                    if any(q - p >= 2 and distinct(p, q, w) for p, q in combinations(sorted(ok), 2)):
                        s[d + "_eligible"] += 1
            p.append(i)
    for z, v in enumerate(values):
        if not v or len(t[z]) != 3 or len(set(t[z])) != 3:
            continue
        places = idx.get(v)
        if not places or len(places) < 2:
            continue
        lo = bisect_right(places, z)
        if lo + 1 >= len(places) or places[lo + 1] > z + 37:
            continue
        between = places[lo : bisect_right(places, z + 37)]
        a = by_amount[v]
        endpoints = a[bisect_left(a, z + 5) : bisect_right(a, z + 39)]
        if not endpoints:
            continue
        seen = set()
        for p, q in combinations(between, 2):
            if q - p < 2 or not distinct(p, q, w):
                continue
            for j in endpoints:
                if q + 1 >= j:
                    continue
                form = permutation(t[z], t[j]) or "other"
                tight = q + 1 - z <= 20
                akey = (j, form)
                if akey not in seen:
                    s[form + "_long"] += 1
                    seen.add(akey)
                if tight and j not in seen:
                    s[form + "_tight"] += 1
                    seen.add(j)
                rows["ends"].append(
                    [
                        panel,
                        x.key,
                        FAMILY.get(x.key, x.key),
                        mode,
                        x.loc(z),
                        x.loc(p),
                        x.loc(q),
                        x.loc(j),
                        t[z],
                        w[z],
                        " ".join([w[p], w[p + 1], w[q], w[q + 1]]),
                        w[j],
                        t[j],
                        v,
                        form,
                        p - z,
                        q - z,
                        j - z,
                        int(tight),
                        int(suffixes(p, q, w)),
                    ]
                )


def scan(x, panel, rows, stats, chance, end):
    w = x.w
    nums = [raw_weight(t) for t in w]
    idx = defaultdict(list)
    for j, k in enumerate(pairs(nums)):
        if k:
            idx[k].append(j)
    joint(x, panel, "raw", w, nums, idx, stats, rows)
    fixed(x, panel, "raw", w, idx, chance, rows)
    borders(x, panel, "raw", w, nums, idx, end, rows)
    bare = [stem(t) for t in w]
    values = [raw_weight(t) for t in bare]
    borders(x, panel, "article", bare, values, idx, end, rows)
    v = [joinstem(t) for t in w]
    borders(x, panel, "prefix", v, [raw_weight(t) for t in v], idx, end, rows)
    idx.clear()
    for j, k in enumerate(pairs(values)):
        if k:
            idx[k].append(j)
    joint(x, panel, "bare", bare, values, idx, stats, rows)
    fixed(x, panel, "bare", bare, idx, chance, rows)


def main(*argv):
    rows = defaultdict(list)
    stats = defaultdict(Counter)
    chance = defaultdict(Counter)
    end = defaultdict(Counter)
    for panel, x in panels(*argv):
        scan(x, panel, rows, stats, chance, end)
    for k, v in chance.items():
        v["at_least_one"] = 1.0 if v["certain"] else -expm1(v["log_none"])
        for key in ("expected", "log_none", "at_least_one"):
            if key in v:
                v[key] = round(v[key], 12)
    for name, fields in {
        "ends": "panel source family mode at left right to start first phrases last finish amount order a b gap tight both_y",
        "centers": "panel source rule at word amount left right a b terms distinct both_y",
        "null": "panel source rule target event length anchors positions observed locations",
    }.items():
        table("balance260-" + name + ".csv", fields, rows[name])
    save("balance260.json", dict(centers=stats, conditional=chance, ends=end))
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
