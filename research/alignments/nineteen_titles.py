"""Measure the reach of a title list in the Book of Thirty Prayers."""

from collections import Counter, defaultdict
from pathlib import Path
from math import prod
import sys

from six_orders import sets
from sentences import stable, save
from two_scales import num
from joined import YEAR
from materials import family

STOP = set(
    "الذي التي اللذي اللتي الذين اللذين اللذان اللتان اللتين اللاتي اللواتي اللائي الي الا الان".split()
)
NAME = {"اسمك", "باسمك"}
SEED = "BB00011"
ROW = tuple(
    "المكنون المخزون المصون الطهر الطاهر المطهر العالي العلي الاعلي الامنع الارفع الابدع الاظهر الاقدر الاعز الاجل الاجمل الابهي الاعلي".split()
)
FINAL = ROW[-2:]
REF = tuple(w[2:] for w in ROW)
ABC = tuple(map(num, REF))
DIGEST = stable(" ".join(ROW))


def segments(w, stop):
    start = 0
    for i, word in enumerate((*w, "")):
        if len(word) > 2 and word[:2] == "ال" and word not in stop:
            continue
        if i - start >= 3:
            yield start, tuple(w[start:i])
        start = i + 1


def overlap(t):
    """All maximal exact blocks of at least two matching tokens. Starts are one-based."""
    pairs = []
    for j, v in enumerate(t):
        if v not in ROW:
            continue
        for i, r in enumerate(ROW):
            if v != r or (i and j and ROW[i - 1] == t[j - 1]):
                continue
            n = 1
            while i + n < len(ROW) and j + n < len(t) and t[j + n] == ROW[i + n]:
                n += 1
            if n >= 2:
                pairs.append([i + 1, j + 1, n])
    return pairs


def evidence(row):
    ends = row[3:6] == ROW[3:6]
    after = row[6:9] == ROW[6:9]
    return dict(second=ends, third=after, both=ends and after)


def vote(t):
    forms = [w[2:] for w in t]
    values = [num(v) for v in forms]
    m = 19
    assert len(t) == m
    r = []
    for start in range(m):

        def first(i):
            return (i - 1 + start) % m

        r.append(
            dict(
                strict=all(t[first(i)] == ROW[i - 1] for i in (9, 18, 19)),
                one=t[first(18)] == FINAL[0],
                years=[i for i, a in enumerate(YEAR, 1) if forms[first(i)] == a],
                equal=[i for i in range(1, 20) if values[first(i)] == i],
            )
        )
    return dict(
        values=values,
        observed=r[0],
        rotations={
            name: [
                int(x[name]) if isinstance(x[name], bool) else len(x[name]) for x in r
            ]
            for name in r[0]
        },
    )


def exact(distributions):
    freq = [1]
    for hist in distributions:
        nxt = [0] * (len(freq) + max(hist))
        for i, c in enumerate(freq):
            for j, value in hist.items():
                nxt[i + j] += c * value
        freq = nxt
    return freq


def combine(entries):
    tests = list(entries.values())
    out = {}
    for field in ("strict", "one", "years", "equal"):
        obs = sum(t["rotations"][field][0] for t in tests)
        choices = [Counter(t["rotations"][field]) for t in tests]
        dist = exact(choices)
        denominator = prod(sum(h.values()) for h in choices)
        assert denominator == sum(dist) == 19 ** len(entries)
        out[field] = dict(
            observed=obs,
            possible=sum(max(h) > 0 for h in choices),
            distribution=dist,
            denominator=denominator,
            upper=sum(dist[obs:]) / denominator,
            mean=sum(sum(t["rotations"][field]) for t in tests) / 19,
        )
    return out


def measure(rows):
    counts = Counter()
    pref = defaultdict(list)
    long = []
    full = {}
    positions = defaultdict(list)
    matches = []
    top = 0
    distinct = set()
    for k, n, at, previous, t in rows:
        site = [k, n, at]
        length = len(t)
        counts[length] += 1
        digest = stable(" ".join(t))
        known = family(k) == family(SEED) or digest == DIGEST
        if length >= 18:
            long.append([*site, length, digest, known])
        if length == 19:
            if digest not in full:
                full[digest] = vote(t)
            positions[digest].append(site)
            if not known:
                distinct.add(digest)
        if previous in NAME:
            pref["name"].append([*site, length, known, digest])
        begins = t[:3] == ROW[:3]
        hits = overlap(t)
        if begins:
            pref["formula"].append([*site, length, known, digest, evidence(t)])
        if known:
            continue
        best = max((z[-1] for z in hits), default=0)
        top = max(top, best)
        if best >= 2:
            matches.append([*site, length, hits, digest])
    return dict(
        lengths=dict(sorted(counts.items())),
        prefixes=pref,
        long=long,
        unique=full,
        locations=positions,
        overlap=matches,
        longest=top,
        eligible=sorted(distinct),
        comparison=combine({x: full[x] for x in sorted(distinct)}),
    )


def survey(rows):
    segs = {"stops": [], "raw": []}
    ends = {"forward": [], "reverse": []}
    for k, n, t in rows:
        if "ال" not in t:
            continue
        w = t.split()
        for name, stop in (("stops", STOP), ("raw", ())):
            for i, r in segments(w, stop):
                segs[name].append((k, n, i + 1, w[i - 1] if i else None, r))
        for j, word in enumerate(w[:-1]):
            if word not in FINAL:
                continue
            if (word, w[j + 1]) == FINAL:
                ends["forward"].append([k, n, j + 1])
            if (word, w[j + 1]) == FINAL[::-1]:
                ends["reverse"].append([k, n, j + 1])
    return dict(runs={k: measure(data) for k, data in segs.items()}, endings=ends)


def validate():
    assert list(map(num, YEAR)) == list(range(1, 20))
    assert ABC[17] == 18 and REF[17] == YEAR[17]
    sample = ["اسمك", *ROW, "الذي", "قال"]
    assert list(segments(sample, STOP)) == [(1, ROW)]
    assert list(segments(sample, ())) == [(1, (*ROW, "الذي"))]
    assert list(segments(sample[2:], STOP)) == [(0, ROW[1:])]
    assert overlap(ROW) == [[1, 1, 19]]
    assert evidence(ROW)["both"] and not evidence(ROW[:8])["both"]
    assert evidence(ROW[:6])["second"]
    match = vote(ROW)
    assert match["observed"] == dict(strict=True, one=True, years=[18], equal=[18])
    assert combine({"1": match})["one"]["upper"] == 1 / 19
    z = vote(ROW[1:] + ROW[:1])
    assert combine({"1": match, "2": z})["one"]["distribution"] == [324, 36, 1]
    assert len(vote(tuple("ال" + a for a in YEAR))["observed"]["equal"]) == 19
    assert combine({})["one"]["upper"] == 1
    assert list(segments(list(ROW[:2]), STOP)) == []


def run(folder, original, related, path):
    validate()
    table = {name: survey(rows) for name, rows in sets(folder, original, related, path)}
    assert [SEED, 129, 18, 19, DIGEST, True] in table["BB"]["runs"]["stops"]["long"]
    return dict(seed=dict(words=list(ROW), sums=ABC, digest=DIGEST), tables=table)


if __name__ == "__main__":
    save(Path(sys.argv[5]) / "nineteen-titles.json.gz", run(*sys.argv[1:5]))
