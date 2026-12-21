"""Condition on the actual 9/90/90/9 frames and separately rerun the original search."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import chain
from math import comb
import re
import sys

from ladder import ABC, HIGH, LOW, weight
from forecast import brl
from school import samples
from sources import save, table
from voice import all_works

P, R, V, T = "البهاء الملك للمتوسمين للمتفرسين".split()
SLOTS = (P, R, T, R, P)
RANK = re.compile(r"هندس|عدد|نقط|مراتب|مرتب[هة]|رتب[هة]|حساب|ابجد|صعود|نزول|ترقي|تصاعد|عروج")
PARTS = {
    c + a + b + end: g
    for c in ("", "و", "ف")
    for a in ("", "ال", "بال", "فال", "لل", "ل", "كال", "ب", "ک")
    for b, g in (("متوسم", "v"), ("متفرس", "t"))
    for end in ("", "ين", "ون", "ا", "ي", "ان", "ات", "ه", "ة")
}
SENSE = re.compile(r"تفرس|متفرس|فراس[هة]")
DRAWS = 10_000
SEED = 20261220


def stem(t):
    return t[3:] if t.startswith(("وال", "فال")) else t[2:] if t.startswith("ال") else t


@lru_cache(maxsize=300_000)
def raw_weight(t):
    if len(t) < 3:
        return 0
    try:
        return sum(ABC[a] for a in t)
    except KeyError:
        return 0


def author(x):
    return x.author if x.key[0].isupper() else "BRL"


def compare(x, groups, words, k, setting, stats, rows):
    """One first match per starting position. A second test allows every intermediate."""
    w = x.w
    s = stats[author(x) + "/" + setting + "/" + str(k)]
    for n, start in groups.items():
        if k * n not in groups or k * k * n not in groups:
            continue
        sec, third = groups[k * n], groups[k * k * n]
        s["start_positions"] += len(start)
        for i in start:
            z = bisect_right(sec, i)
            if z == len(sec) or sec[z] - i >= 250:
                continue
            s["two"] += 1
            j = sec[z]
            a = bisect_right(third, j)
            if a == len(third) or third[a] - i >= 250:
                continue
            s["three"] += 1
            h = third[a]
            middle = words[w[j]]
            b = bisect_right(middle, h)
            if b == len(middle) or middle[b] - i >= 250:
                continue
            s["four"] += 1
            end = words[w[i]]
            c = bisect_right(end, middle[b])
            if c == len(end) or end[c] - i >= 250:
                continue
            s["five"] += 1
            order = [i, j, h, middle[b], end[c]]
            up = [t for t in w[max(0, i - 20) : h] if HIGH.search(t)]
            down = [t for t in w[h + 1 : end[c] + 1] if LOW.search(t)]
            s["both"] += int(bool(up and down))
            narrow = any(HIGH.search(t) for t in w[i + 1 : h]) and any(
                LOW.search(t) for t in w[h + 1 : end[c]]
            )
            other = any(LOW.search(t) for t in w[i + 1 : h]) and any(
                HIGH.search(t) for t in w[h + 1 : end[c]]
            )
            s["internal"] += int(narrow)
            s["counter"] += int(other)
            rows["comparisons"].append(
                [
                    x.key,
                    setting,
                    k,
                    n,
                    end[c] + 1 - i,
                    x.refs(order),
                    " ".join(w[r] for r in order),
                    " ".join(up),
                    " ".join(down),
                    int(narrow),
                    int(other),
                ]
            )


def all_tens(x, groups, words, setting, stats, rows, factor=10):
    """Count every legal combination per starting point. No discretionary alteration."""
    s = stats[author(x) + "/" + setting + "/all" + str(factor)]
    w = x.w
    for n, start in groups.items():
        if factor == 2 and n != 111:
            continue
        if factor * n not in groups or factor**2 * n not in groups:
            continue
        sec, third = groups[n * factor], groups[n * factor**2]
        for i in start:
            outer = words[w[i]]
            bound = bisect_left(outer, i + 250)
            if outer[bound - 1] <= i + 3:
                continue
            found = 0
            shortest = 251
            updown = 0
            sample = []
            for j in sec[bisect_right(sec, i) : bisect_left(sec, outer[bound - 1] - 2)]:
                inner = words[w[j]]
                lim = bisect_left(inner, outer[bound - 1])
                if inner[lim - 1] <= j + 1:
                    continue
                for h in third[bisect_right(third, j) : bisect_left(third, inner[lim - 1])]:
                    for v in inner[bisect_right(inner, h) : lim]:
                        c = bisect_right(outer, v)
                        found += bound - c
                        if outer[c] + 1 - i < shortest:
                            sample = [i, j, h, v, outer[c]]
                            shortest = outer[c] + 1 - i
                        if not any(HIGH.search(t) for t in w[max(0, i - 20) : h]):
                            continue
                        updown += sum(
                            any(LOW.search(t) for t in w[h + 1 : r + 1]) for r in outer[c:bound]
                        )
            if found:
                s["starts"] += 1
                s["five"] += found
                s["both"] += updown
                rows["all-tens" if factor == 10 else "all-111"].append(
                    [
                        x.key,
                        setting,
                        n,
                        found,
                        updown,
                        shortest,
                        x.refs(sample),
                        " ".join(w[r] for r in sample),
                    ]
                )


def frames(x, groups, words, stats, rows, centers):
    """Count actual marker windows and test their union within each work."""
    w = x.w
    if 9 not in groups or 90 not in groups:
        return
    interior, markers = set(), set()
    c = stats[author(x) + "/frames"]
    for mode in ("actual", "different"):
        any_short = any_long = False
        for word in sorted({w[i] for i in groups[9]}):
            starts = words[word]
            if len(starts) < 2:
                continue
            for other in sorted({w[i] for i in groups[90]}):
                if (mode == "actual") != (word == P and other == R):
                    continue
                inner = words[other]
                a = bisect_right(inner, starts[0])
                b = bisect_left(inner, starts[-1])
                if b - a < 2 or inner[b - 1] - inner[a] < 2:
                    continue
                any_long = True
                if mode == "actual":
                    rows["unbounded"].append(
                        [
                            x.key,
                            x.refs((starts[0], inner[a], inner[b - 1], starts[-1])),
                            starts[-1] + 1 - starts[0],
                            int(any(z in {T} for z in w[inner[a] + 1 : inner[b - 1]])),
                        ]
                    )
                for i in starts[:-1]:
                    bound = bisect_left(starts, i + 250)
                    last = starts[bound - 1]
                    if last - i < 4:
                        continue
                    lim = bisect_left(inner, last)
                    for j in inner[bisect_right(inner, i) : lim - 1 if lim >= 1 else 0]:
                        for v in inner[bisect_right(inner, j + 1) : lim]:
                            end = bisect_right(starts, v)
                            assert starts[end] > v
                            any_short = True
                            middle = range(j + 1, v)
                            interior.update(middle)
                            markers.update([i, j, v])
                            markers.update(starts[end:bound])
                            hits = [h for h in middle if weight(w[h]) == 900]
                            c[mode + "_windows"] += bound - end
                            c[mode + "_hit_windows"] += (bound - end) * bool(hits)
                            rows["bounded"].append(
                                [
                                    x.key,
                                    mode,
                                    word,
                                    other,
                                    x.refs((i, j, v)),
                                    x.refs(starts[end:bound]),
                                    bound - end,
                                    v - j - 1,
                                    len(hits),
                                    x.refs(hits),
                                    " ".join(w[t] for t in hits),
                                ]
                            )
        c[mode + "_long_records"] += int(any_long)
        c[mode + "_short_records"] += int(any_short)
    if not interior:
        return
    free = interior - markers
    c["union_records"] += 1
    c["union_positions"] += len(interior)
    c["other_marker_positions"] += len(interior & markers)
    c["union_free"] += len(free)
    c["union_eligible"] += sum(weight(w[q]) > 0 for q in free)
    c["union_hits"] += sum(weight(w[q]) == 900 for q in free)
    if x.author != "BH":
        return
    centers.update(w[i] for i in free if weight(w[i]))
    for h in sorted(free):
        if weight(w[h]) != 900:
            continue
        rows["turn"].append(
            [
                x.key,
                x.loc(h),
                w[h],
                len(w),
                len(markers),
                len(interior),
                len(free),
                sum(t == w[h] for t in w),
            ]
        )
    for mode, fn in {
        "all": lambda t: 1,
        "length": len,
        "in": lambda t: t.endswith("ين"),
        "matched": lambda t: (len(t), t[-2:], t.startswith("لل")),
    }.items():
        data = defaultdict(Counter)
        for i, t in enumerate(w):
            if i in markers:
                continue
            u = data[fn(t)]
            u["span"] += int(i in free)
            u["total"] += 1
            u["hit"] += int(weight(t) == 900)
            u["got"] += int(weight(t) == 900 and i in free)
        prob = Fraction(1)
        inevitable = possible = 0
        for u in data.values():
            n, s, h = (u[e] for e in ("total", "span", "hit"))
            if not h or not s:
                continue
            prob *= Fraction(comb(n - h, s), comb(n, s))
            possible += min(h, s)
            inevitable += max(0, s - (n - h))
        rows["within"].append(
            [
                x.key,
                mode,
                len(w) - len(markers),
                len(free),
                sum(u["hit"] for u in data.values()),
                sum(u["got"] for u in data.values()),
                len(data),
                possible,
                inevitable,
                float(1 - prob),
                str(1 - prob),
            ]
        )


def reshuffle(centers):
    import numpy as np

    alphabet = list(ABC)
    original = np.asarray(list(ABC.values()), dtype=np.int32)
    types = sorted(centers)
    coeffs = np.asarray([[stem(t).count(c) for c in alphabet] for t in types], dtype=np.int32)
    counts = np.array([centers[t] for t in types], dtype=np.int32)
    assert list(coeffs @ original) == [weight(t) for t in types]
    locked = set("بهاءملك")
    free = [i for i, c in enumerate(alphabet) if c not in locked]
    bands = [[i for i in free if len(str(original[i])) == n] for n in range(1, 5)]
    configs = {"bands": bands, "free": [free]}
    out = dict(
        positions=sum(centers.values()),
        types=len(types),
        draws=DRAWS,
        seed=SEED,
        locked=sorted(locked),
        actual=int((coeffs @ original == 900) @ counts),
    )
    for mode, groups in configs.items():
        rng = np.random.default_rng(SEED)
        hist = Counter()
        total_specific = 0
        for _ in range(DRAWS // 100):
            trials = np.tile(original, (100, 1))
            for g in groups:
                trials[:, g] = rng.permuted(trials[:, g], axis=1)
            totals = trials @ coeffs.T
            found = totals == 900
            hist.update(map(int, found @ counts))
            total_specific += int(found[:, types.index(T)].sum())
        out[mode] = dict(
            histogram=hist,
            at_least_observed=sum(v for n, v in hist.items() if n >= out["actual"]),
            specific=total_specific,
        )
    return out


def contexts(x, events, stats, rows):
    w = x.w
    s = stats[author(x) + "/terms"]
    act = [i for i, g in events if g == "v"]
    for h, g in events:
        tok = w[h]
        s[g] += 1
        if tok in (V, T):
            s[tok] += 1
            ms = [q for q in range(max(0, h - 250), h) if RANK.search(w[q])]
            tags = [
                i
                for i in range(max(0, h - 249), min(len(w), h + 250))
                if stem(w[i]) in ("بهاء", "ملك")
            ]
            ways = []
            for typ, first, last in (("here", h - 249, h + 249), ("book", 0, len(w) - 1)):
                for marker in (P, R):
                    if marker in w[max(0, first) : h] and marker in w[h + 1 : last + 1]:
                        s[typ + "_between_" + marker + "_" + tok] += 1
                        ways.append(typ + "-" + marker)
            rows["discern"].append(
                [
                    x.key,
                    x.loc(h),
                    tok,
                    " ".join(ways),
                    x.refs(ms),
                    " ".join(w[i] for i in ms),
                    x.refs(tags),
                    " ".join(w[i] for i in tags),
                ]
            )
        if g == "v":
            for i in range(max(0, h - 40), min(len(w), h + 41)):
                if not SENSE.search(w[i]) or PARTS.get(w[i]) == "t":
                    continue
                rows["gloss"].append([x.key, x.loc(h), tok, x.loc(i), w[i], i - h])
        else:
            for j in act[bisect_left(act, h - 40) : bisect_right(act, h + 40)]:
                pair = w[j] == V and w[h] == T
                s["pairs"] += 1
                s["both_exact"] += int(pair)
                s["both_order"] += int(pair and j < h)
                tags = [
                    i
                    for i in range(max(0, min(h, j) - 249), min(len(w), max(j, h) + 250))
                    if stem(w[i]) in ("بهاء", "ملك")
                ]
                rows["paired"].append(
                    [
                        x.key,
                        x.loc(j),
                        w[j],
                        x.loc(h),
                        w[h],
                        h - j,
                        int(pair),
                        x.refs(tags),
                        " ".join(w[i] for i in tags),
                    ]
                )


def exact_111(x, words, stats, rows):
    """Every exact named frame with at least one free slot, including long ones."""
    w = x.w

    def choices(t):
        return [t, "و" + t, "ف" + t]

    first = "الاعلي"
    second = "ربك"
    center = "حيوتك"
    if not any(t in words for t in choices(first)) or not any(t in words for t in choices(second)):
        return
    for mode in ("literal", "prefix"):

        def occurrences(t):
            return sorted(
                i for z in (choices(t) if mode == "prefix" else [t]) for i in words.get(z, ())
            )

        aa, bb, cc = map(occurrences, [first, second, center])
        if len(aa) < 2 or len(bb) < 2:
            continue
        a = bisect_right(bb, aa[0])
        b = bisect_left(bb, aa[-1])
        if b - a < 2 or bb[b - 1] - bb[a] < 2:
            continue
        n = len(cc[bisect_right(cc, bb[a]) : bisect_left(cc, bb[b - 1])])
        c = stats[author(x) + "/111/" + mode]
        c["outer"] += 1
        c["inner"] += int(n > 0)
        windows = 0
        sample = []
        slots = set()
        hits = set()
        narrow = reverse = False
        shortest = 251
        for i in aa[:-1]:
            bound = bisect_left(aa, i + 250)
            last = aa[bound - 1]
            if last - i < 4:
                continue
            inner = bb[bisect_right(bb, i) : bisect_left(bb, last)]
            for index, j in enumerate(inner):
                for h in inner[index + 1 :]:
                    if h - j < 2:
                        continue
                    end = bisect_right(aa, h)
                    windows += bound - end
                    if aa[end] + 1 - i < shortest:
                        shortest = aa[end] + 1 - i
                        sample = [i, j, h, aa[end]]
                    slots.update(range(j + 1, h))
                    for p in cc[bisect_right(cc, j) : bisect_left(cc, h)]:
                        hits.add(p)
                        narrow |= any(HIGH.search(t) for t in w[i + 1 : p]) and any(
                            LOW.search(t) for t in w[p + 1 : last]
                        )
                        reverse |= any(LOW.search(t) for t in w[i + 1 : p]) and any(
                            HIGH.search(t) for t in w[p + 1 : last]
                        )
        c["bounded"] += int(bool(windows))
        c["bounded_with_center"] += int(bool(hits))
        c["bounded_positions"] += len(slots)
        c["bounded_centers"] += len(hits)
        rows["named-111"].append(
            [
                x.key,
                mode,
                len(aa),
                len(bb),
                len(cc),
                x.refs([aa[0], bb[a], bb[b - 1], aa[-1]]),
                shortest if sample else "",
                windows,
                len(slots),
                n,
                len(hits),
                int(narrow),
                int(reverse),
                x.refs(sorted(hits)),
            ]
        )


def main(path, extra, simple, early, schoolpath, volumes):
    rows = defaultdict(list)
    stats = defaultdict(Counter)
    centers = Counter()
    for x in chain(all_works(path, extra, simple, early), samples(schoolpath), brl(volumes)):
        w = x.w
        ev = []
        groups = defaultdict(list)
        words = defaultdict(list)
        allk = x.author == "BH"
        s = stats[author(x) + "/size"]
        s["works"] += 1
        s["positions"] += len(w)
        for i, t in enumerate(w):
            if t in PARTS:
                ev.append((i, PARTS[t]))
            n = weight(t)
            if n:
                groups[n].append(i)
                words[t].append(i)
        if ev:
            contexts(x, ev, stats, rows)
        if P in words or R in words or T in words or V in words:
            for t in (P, R, V, T):
                s[t] += len(words.get(t, []))
        if not groups:
            continue
        frames(x, groups, words, stats, rows, centers)
        for k in range(2, 20):
            compare(x, groups, words, k, "stem", stats, rows)
        all_tens(x, groups, words, "stem", stats, rows, factor=2)
        exact_111(x, words, stats, rows)
        if allk:
            all_tens(x, groups, words, "stem", stats, rows)
            g = defaultdict(list)
            ws = defaultdict(list)
            for i, t in enumerate(w):
                n = raw_weight(t)
                if n and (n <= 100 or n % 10 == 0):
                    g[n].append(i)
                    ws[t].append(i)
            compare(x, g, ws, 10, "full", stats, rows)
            all_tens(x, g, ws, "full", stats, rows)
        if x.key == "BH04088":
            pos = [x.at.index(p) for p in ((2, 5), (3, 16), (3, 31), (5, 29), (5, 35))]
            assert tuple(w[r] for r in pos) == SLOTS
            s["offsets_one_based"] = [r + 1 for r in pos]
            s["gaps"] = [v - u - 1 for u, v in zip(pos, pos[1:])]
    summary = reshuffle(centers)
    for t in sorted(centers):
        rows["interior"].append([t, weight(t), centers[t]])
    for key, fields in {
        "comparisons": "source rule factor base span positions words up down internal counter",
        "all-111": "source rule base windows both shortest positions words",
        "named-111": "source mode first second ends at shortest frames slots hits short_hits internal counter positions",
        "all-tens": "source rule base windows both shortest positions words",
        "unbounded": "source positions span target",
        "bounded": "source mode first second positions ends windows free hits positions900 words900",
        "turn": "source at word length markers union free repeats",
        "within": "source stratum available interior possible observed strata maximum minimum probability exact",
        "discern": "source at word between prior candidates local neighbors",
        "gloss": "source at word near form offset",
        "paired": "source first v second t offset exact near markers",
        "interior": "word value frequency",
    }.items():
        table("nine-" + key + ".csv", fields, rows[key])
    vals = {}
    for label, fun in {
        "mechanical": weight,
        "literal": raw_weight,
        "initial_article": lambda t: raw_weight(t.removeprefix("ال")),
        "contracted_article": lambda t: weight(t) - 30 * t.startswith("لل"),
        "no_prefix": lambda t: weight(t) - 60 * t.startswith("لل"),
        "no_hamza": lambda t: weight(t) - t.count("ء"),
        "shadda": lambda t: weight(t) + 200 * (t == T),
    }.items():
        vals[label] = [fun(t) for t in SLOTS]
    save("nine.json", dict(counts=stats, shuffle=summary, examples=vals))
    print(summary)


if __name__ == "__main__":
    main(*sys.argv[1:])
