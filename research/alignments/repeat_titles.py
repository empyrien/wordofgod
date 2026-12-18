"""Recovery of a known set with and without the size or an anchor word."""

from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np

from title_order import (
    IGNORE,
    SEVEN,
    ROW,
    TAILS,
    sets,
    random_chart,
    diagnostics,
    encode,
    keys,
)
from chart import (
    BY_WORD,
    TARGET,
    FIRST,
    WORD,
    VALUE,
    NBR,
    UNIQUE,
    point,
    build,
    components,
    connected,
    address,
)
from materials import family
from title_place import split
from sentences import save

ANCHOR = TARGET[-2]
ENDING = TARGET[-1]
WANTED = frozenset(TARGET)
REF = ROW[-11:]


def grown(mode):
    points = {}
    for i in UNIQUE:
        r, c = point(i)
        extra = set()
        if mode == "corner":
            extra = {
                address(r + a, c + b)
                for a, b in product((-1, 1), repeat=2)
                if 1 <= r + a <= 19 and 1 <= c + b <= 19
            }
        if mode == "wrap" and c in (1, 19):
            extra = {address(r, 20 - c)}
        points[i] = (NBR[i] | extra) & UNIQUE
    found = {frozenset((ANCHOR,))}
    for _ in range(5):
        found = {
            z | {j} for z in found for j in set().union(*(points[v] for v in z)) - z
        }
    return found


def anchored(opts):
    calc = defaultdict(list)
    for z in sorted(tuple(sorted(u)) for u in opts):
        diff = sum(VALUE[i] for i in z) - 6 * VALUE[ANCHOR]
        if abs(diff) <= 5:
            calc["near"].append((z, diff))
        for a, b in product([0, 1], repeat=2):
            residual = diff + 45 * a - 9 * b * (ENDING in z)
            if residual == 0:
                calc[f"final{a}{b}"].append(z)
    return dict(
        total=len(opts),
        exact=calc["final00"],
        near={n: sum(abs(r) <= n for z, r in calc["near"]) for n in [0, 1, 2, 5]},
        details=dict(calc),
    )


def census(opts):
    hits = defaultdict(list)
    spellings = defaultdict(set)
    groups = Counter()
    by = set()
    tied = []
    examples = []
    for s in sorted(tuple(sorted(t)) for t in opts):
        if ANCHOR in s:
            by.add(s)
        total = sum(VALUE[j] for j in s)
        for i in s:
            if total == 6 * VALUE[i]:
                hits[i].append(s)
        valid = [i for i in s if 6 * VALUE[i] == total]
        if valid:
            groups[len(valid)] += 1
            if len(valid) > 1:
                tied.append((s, valid))
            for i in valid:
                spellings[WORD[i]].add(tuple(sorted(WORD[j] for j in s)))
                if i == ANCHOR:
                    examples.append(s)
    return dict(
        sets=len(opts),
        valid=dict(groups),
        ties=tied,
        anchors=Counter(len(hits[i]) for i in sorted(UNIQUE)),
        words=Counter(len(spellings[t]) for t in sorted(set(WORD.values()))),
        anchor=anchored(by),
        primary=examples,
    )


def alternatives():
    allsets = build(set(WORD), 6)
    distinct = {t for t in allsets if len(set(WORD[j] for j in t)) == 6}
    unique = {t for t in distinct if t <= UNIQUE}
    core = grown("plain")
    assert core == {s for s in unique if ANCHOR in s}
    return dict(
        unique=census(unique),
        distinct=census(distinct),
        full=census(allsets),
        corner=anchored(grown("corner")),
        wrap=anchored(grown("wrap")),
    )


def drop():
    out = []
    for sh, a, b, ham, art in product((0, 1), repeat=5):
        vals = [VALUE[j] + ham + 31 * art for j in FIRST]
        vals[2] += 7 * sh
        vals[3] += 30 * sh
        vals[5] -= 9 * a
        vals[6] -= 9 * b
        res = []
        nearest = []
        for i in range(7):
            v = vals[:i] + vals[i + 1 :]
            res.append(sum(v) - 6 * v[-2])
            nearest.append(min(abs(sum(v) - 6 * m) for m in v))

        def best(v):
            return [j + 1 for j, m in enumerate(v) if abs(m) == min(map(abs, v))]

        out.append(
            dict(
                doubled=sh,
                final1=a,
                final2=b,
                hamza=ham,
                article=art,
                values=vals,
                penultimate=res,
                member=nearest,
                best=best(res),
                any=best(nearest),
            )
        )
    return out


def all_connected(cells):
    # Enumerate inside each component, and stop growing at its actual size.
    universe = set(cells)
    level = {frozenset((c,)) for c in universe}
    i = 1
    while level:
        if i >= 3:
            yield from sorted(tuple(sorted(t)) for t in level)
        level = {
            v | {j}
            for v in level
            for j in (frozenset.union(*(NBR[k] for k in v)) & universe) - v
        }
        i += 1


def match(cells, v):
    s = sum(v[i] for i in cells)
    return tuple(i for i in cells if v[i] * len(cells) == s)


def covered(t):
    groups = components(t)
    size = max(map(len, groups))
    values = []
    hits = []
    for z in all_connected(t):
        values.append(len(z))
        good = match(z, VALUE)
        if not good:
            continue
        rep = [i for i in good if t.count(i) >= 2]
        both = t[0] == t[-1] and t[0] in rep
        orders = (
            list(product(*[[j + 1 for j, w in enumerate(t) if w == i] for i in TARGET]))
            if frozenset(z) == WANTED
            else []
        )
        traces = []
        for order in orders:
            p = sorted(order)
            traces.append(
                dict(
                    indices=p,
                    order=[t[j - 1] for j in p],
                    penultimate=t[p[-2] - 1] in good,
                )
            )
        hits.append(dict(group=z, anchors=good, repeated=rep, ends=both, orders=traces))
    return dict(
        sequence=t,
        components=groups,
        max=size,
        largest=[s for s in groups if len(s) == size],
        candidates=Counter(values),
        hits=hits,
    )


def sequences(rows):
    table = defaultdict(list)
    for k, n, t in rows:
        if "ال" not in t:
            continue
        for j, seq in split(t.split(), "chart"):
            if len(set(seq)) >= 3:
                table[tuple(BY_WORD[w] for w in seq)].append((k, n, j + 1))
    return table


def eligible(seq, loc):
    if frozenset(seq) in (WANTED, frozenset(FIRST)):
        return []
    return [z for z in loc if family(z[0]) not in IGNORE]


def reports(rows):
    index = defaultdict(list)
    for k, tbl in rows.items():
        for t, loc in tbl.items():
            if len(set(t)) != len(t):
                continue
            index[frozenset(t)].append((t, loc))
    by = {}
    for k, tbl in rows.items():
        counts = Counter()
        cases = []
        for t, loc in tbl.items():
            data = covered(t)
            keep = eligible(t, loc)
            data.update(loc=loc, keep=keep)
            counts["all"] += 1
            counts["sites"] += len(loc)
            if keep:
                counts["usable"] += 1
                counts["usable_sites"] += len(keep)
                counts["repeated"] += len(set(t)) < len(t)
                counts["bracketed"] += t[0] == t[-1]
                counts["has_group"] += data["max"] >= 3
            for key in ("anchors", "repeated", "ends"):
                choice = [e for e in data["hits"] if e[key]]
                if len(choice) != 1:
                    continue
                chosen = choice[0]
                good = (
                    chosen["anchors"]
                    if key == "anchors"
                    else (chosen["repeated"] if key == "repeated" else [t[0]])
                )
                seen = []
                for u, places in index[frozenset(chosen["group"])]:
                    if u[-2] not in good:
                        continue
                    if not any(
                        family(a[0]) != family(b[0]) for a, b in product(loc, places)
                    ):
                        continue
                    transfer = any(
                        family(a[0]) != family(b[0])
                        for a, b in product(keep, eligible(u, places))
                    )
                    seen.append(dict(order=u, loc=places, transfer=transfer))
                data[key] = seen
                if keep:
                    counts[key + "_pred"] += 1
                    counts[key + "_found"] += any(z["transfer"] for z in seen)
            if data["hits"] or data["max"] >= 3 or len(set(t)) < len(t):
                cases.append(data)
        by[k] = dict(counts=counts, cases=cases)
    return by


def simulations(titles, chart, digits):
    cells = tuple(sorted({BY_WORD[w] for w in titles if w in BY_WORD}))
    words = tuple("ال" + WORD[j] for j in cells)
    vals = digits @ encode(words).T
    assert vals[0].tolist() == [VALUE[j] for j in cells]
    n = len(vals)
    change = np.zeros((3, n), np.int32)
    abjad = np.zeros((3, n), np.int32)
    maximum = max(map(len, components(cells)))
    for z in all_connected(cells):
        cut = vals[:, [cells.index(j) for j in z]]
        matches = np.any(cut.sum(axis=1)[:, None] == len(z) * cut, axis=1)
        abjad[1] += matches
        if frozenset(z) == WANTED:
            abjad[2] += matches
    abjad[0] += maximum
    for j, seq in enumerate(chart[:, cells]):
        back = {int(v): c for v, c in zip(seq, cells)}
        change[0, j] = max(map(len, components(back)))
        for z in all_connected(back):
            original = tuple(back[x] for x in z)
            if match(original, VALUE):
                change[1, j] += 1
                if frozenset(original) == WANTED:
                    change[2, j] = 1
    assert (change[:, 0] == abjad[:, 0]).all()
    return {
        k: {name: diagnostics(w) for name, w in zip(("longest", "hits", "actual"), arr)}
        for k, arr in [("chart", change), ("alphabet", abjad)]
    }


def check():
    for t in (TARGET, FIRST, tuple(BY_WORD[w] for w in REF)):
        assert set(all_connected(t)) == {
            z
            for n in range(3, len(set(t)) + 1)
            for z in combinations(sorted(set(t)), n)
            if connected(z)
        }
    assert covered(TARGET)["hits"] and not match(FIRST, VALUE)
    assert all(w in BY_WORD for w in REF) and ROW[-12] not in BY_WORD
    for i in (0, 1):
        assert drop()[i]["penultimate"][1] == 0
    assert covered((ANCHOR, ANCHOR, *TARGET))["hits"]


def run(folder, original, related, q, rep=9999):
    check()
    raw = {
        k: sequences(rows)
        for k, rows in sets(folder, original, related, q)
        if k != "BRL"
    }
    versions = {}
    for name in TAILS:
        words = [name if v == TAILS[0] else v for v in REF]
        versions[name] = dict(
            missing=[w for w in words if w not in BY_WORD],
            pieces=[
                covered(tuple(BY_WORD[x] for x in seq))
                for _, seq in split(words, "chart")
            ],
            all=covered(tuple(BY_WORD[w] for w in words if w in BY_WORD)),
        )
    digits = keys(rep, 182662, True)
    chart = random_chart(rep)
    return dict(
        baselines=alternatives(),
        drop=drop(),
        versions=versions,
        data=reports(raw),
        calibration={
            "long": simulations(REF, chart, digits),
            "short": simulations(SEVEN, chart, digits),
        },
    )


if __name__ == "__main__":
    save(Path(sys.argv[5]) / "repeat-titles.json.gz", run(*sys.argv[1:5]))
