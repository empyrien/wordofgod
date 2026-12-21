"""Near 190 and 361, lengths 8 and 19. Respect paragraph boundaries for addresses,
allow them within a work for the two-length search as in the original test."""

from collections import Counter, defaultdict
from itertools import combinations, accumulate
from random import Random
import sys
from end361 import collected, panels, hexid
from positions import val
from number_lookup import write
from official_openings import parse


def h(w):
    return sum(map(val, w))


def hearing(w):
    return any(a in ("سمع", "اسمع") and b == "النداء" for a, b in zip(w, w[1:]))


def candidates(w):
    lens = [0] + list(accumulate(map(len, w)))
    pos = {l: i for i, l in enumerate(lens)}
    for i, s in enumerate(lens):
        j = pos.get(s + 8)
        z = pos.get(s + 27)
        if j and z and all(val(x) > 0 for x in w[i:z]):
            yield i, j, z


def anchors(w):
    return any(a == "اسمع" and b == "النداء" for a, b in zip(w, w[1:]))


def pairs(t, relaxed):
    return {
        (a[1:] if relaxed and a.startswith("ا") and len(a) > 1 else a, b)
        for a, b in zip(t, t[1:])
    }


def tally(windows, relaxed, identity):
    context = [(a, b, w) for a, b, w in windows if max(abs(a - 190), abs(b - 361)) <= 5]
    out = []
    for d in range(6):
        s = [w for a, b, w in context if max(abs(a - 190), abs(b - 361)) <= d]
        diversity = sorted(set(s))
        groups = diversity if identity else s
        items = [pairs(w, relaxed) for w in groups]
        same = sum(1 for x, y in combinations(items, 2) if x & y)
        out.append(
            [
                len(s),
                len(diversity),
                sum(hearing(w) for w in groups),
                same,
                len(groups) * (len(groups) - 1) // 2,
            ]
        )
    return out


def control(windows):
    # A descriptive check on any shared two-word expression. Match numerical
    # proximity for all alternative centers simultaneously at tolerance 2.
    raw = [(a, b, w, pairs(w, True)) for a, b, w in windows]
    result = {}
    for name, f in [("all", lambda a, b: True), ("low", lambda a, b: a <= 380 and b <= 722)]:
        group = [x for x in raw if f(*x[:2])]
        out = Counter()
        if len(group) < 2:
            continue
        rng = Random(110712)
        for _ in range(100000):
            i = rng.randrange(len(group))
            j = rng.randrange(len(group) - 1)
            if i == j:
                j = len(group) - 1
            a, b = group[i], group[j]
            out["all"] += 1
            out["same_wording"] += int(a[2] == b[2])
            out["any_shared_pair"] += int(bool(a[3] & b[3]))
        result[name] = [len(group), out]
    # Two windows can share centres in more than one way. To avoid choosing
    # those with appealing words, score every pair once when a centre exists.
    locations = defaultdict(list)
    counts = defaultdict(Counter)
    for a, b, w, s in raw:
        tag = "low" if a <= 380 and b <= 722 else "rest"
        for k in range(a - 4, a + 5):
            for m in range(b - 4, b + 5):
                for word, qp in locations.get((k, m), ()):
                    for label in (
                        ["all", "low"] if tag == "low" and k <= 380 and m <= 722 else ["all"]
                    ):
                        c = counts[label]
                        c["all"] += 1
                        c["same_wording"] += int(w == word)
                        c["any_shared_pair"] += int(bool(s & qp))
                        c["any_shared_distinct"] += int(w != word and bool(s & qp))
                        c["call"] += int(("سمع", "النداء") in s and ("سمع", "النداء") in qp)
        locations[a, b].append((w, s))
    result["coincident_centres"] = counts
    return result


def unit_counts(windows):
    values = Counter()
    texts = set()
    for a, b, w in windows:
        tag = hearing(w)
        if tag:
            texts.add(w)
        values["all"] += 1
        values["hearing"] += int(tag)
        values["imperative_form"] += int(anchors(w))
        if tag:
            values["sum1"] += int(a == 190)
            values["sum2"] += int(b == 361)
    return dict(
        totals=values,
        distinct=len(texts),
        exact_pairs=tally(windows, False, False),
        relaxed_pairs=tally(windows, True, False),
        relaxed_types=tally(windows, True, True),
    )


def inspect(data, auth):
    windows = []
    calls = Counter()
    evidence = []
    named = defaultdict(list)
    for k, w, ends, at in collected(data):
        for i, j, b in candidates(w):
            left, right = h(w[i:j]), h(w[j:b])
            terms = tuple(w[i:b])
            windows.append((left, right, terms))
            if abs(left - 190) <= 5 and abs(right - 361) <= 5:
                evidence.append(
                    [
                        k,
                        at(i),
                        at(b - 1),
                        j - i,
                        b - j,
                        left - 190,
                        right - 361,
                        hearing(terms),
                        hexid(terms),
                    ]
                )
        start = 0
        for end in ends:
            for j in range(start, end - 1):
                if w[j] in {"سمع", "اسمع"} and w[j + 1] == "النداء":
                    calls[w[j]] += 1
                if w[j] != "يا" or end <= j + 2:
                    continue
                a, b = w[j + 1 : j + 3]
                if val(a) <= 0 or val(b) <= 0:
                    continue
                part = (k, at(j), a, b)
                if b == "اسمع":
                    named["literal"].append(part)
                if a in ("ابن", "ايها", "ايتها"):
                    continue
                if all(
                    3 <= len(y) <= 8 and not y.startswith(("ال", "و")) for y in (a, b)
                ) and b.startswith("ا"):
                    named["address"].append(part)
                    if b == "اسمع":
                        named["hear"].append(part)
                    else:
                        named["other"].append(part)
            start = end
    out = dict(
        windows=unit_counts(windows),
        cases=evidence,
        two_words=calls,
        addresses={k: comparison(v) for k, v in named.items()},
    )
    if auth == "BH":
        out["explanatory"] = control(windows)
        out["joint_hear_words"] = Counter(a for _, _, a, b in named["hear"] if val(a) % 19 == 0)
        out["without_abd"] = comparison([r for r in named["address"] if r[2] != "عبد"])
    print(auth, len(windows), calls, out["windows"]["relaxed_types"][2])
    return out


def hyper(n, a, b, c):
    from math import comb

    # Exact random pairing of the observed margins. Descriptive due to repeats.
    if c == 0 or b == n or a == n:
        return 1.0
    num = sum(comb(a, i) * comb(n - a, b - i) for i in range(c, min(a, b) + 1))
    return float(format(num / comb(n, b), ".9g"))


def test(rows):
    z = list(rows)
    m = [(val(a), val(b)) for k, pos, a, b in z]
    out = {}
    for label, checka, checkb in [
        ("joint", lambda x: x % 19 == 0, lambda y: y % 19 == 0),
        ("specific", lambda x: x == 19, lambda y: y == 171),
    ]:
        n = len(z)
        a = sum(checka(x) for x, _ in m)
        b = sum(checkb(y) for _, y in m)
        c = sum(checka(x) and checkb(y) for x, y in m)
        out[label] = [n, a, b, c, round(a * b / n, 5) if n else None, hyper(n, a, b, c)]
        if label == "specific":
            out["examples"] = [
                [k, pos, hexid([x, y])] for k, pos, x, y in z if checka(val(x)) and checkb(val(y))
            ][:60]
    return out


def comparison(data):
    per_work = {}
    types = {}
    for row in sorted(data):
        per_work.setdefault(row[0], row)
        types.setdefault(row[2:], row)
    return dict(
        positions=test(data), types=test(types.values()), first_per_work=test(per_work.values())
    )


def run(cache, more, it, brl):
    d = {
        "notes": "Unit counts use 8|19 letter spans. Bins 0 through 5 are cumulative maximum errors. A row gives locations, distinct texts, calls, pairs sharing some adjacent words and total pairs. In the relaxed test the first of two has one initial alif removed if present. By type, each full window is counted once. Locations span units in a work, two-word counts and addresses do not. Address results give n, first meets condition, second meets condition, both meet, expected, right tail under swapping second words. For the outside-BH check, the author groups must be read together."
    }
    for a in ("BB", "BH", "AB", "IT"):
        d[a] = inspect((row for row in panels(cache, more, it) if row[0].startswith(a)), a)
    seq = "ايوب اسمع النداء من الجهة العليا".split()
    matches = []
    for ids, pars in parse(brl):
        for i, w in enumerate(pars, 1):
            for j in range(len(w) - 5):
                if list(w[j : j + 6]) == seq:
                    matches.append([ids[0], i, j + 1, [val(s) for s in seq], hexid(seq)])
    d["official"] = matches
    return d


if __name__ == "__main__":
    write(run(*sys.argv[1:5]), sys.argv[5])
