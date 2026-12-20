"""Conditional opportunities for reversing all shared forms. See shared-lines-plan.md."""

from collections import Counter, defaultdict
from itertools import chain, combinations, groupby
from math import factorial
import sys
from names import inputs, panel, write, dump
from lines import forms, DEF
from words import pi_parts, afnan
from sources import Work
from luminaries import ENDS, four_in

LIMITS = (20, 30, 31, 38, 40, 50, 75, 150, 10**9)
LABELS = {"الاولين": 1, "الاخرين": -1}


def sparsify(work):
    w = work.w
    for p, idx in groupby(range(len(w)), key=lambda j: work.at[j][0]):
        row = []
        for i in idx:
            if len(w[i]) < 3 or not w[i].endswith("ين"):
                continue
            y = LABELS.get(w[i + 1], 0) if i + 1 < len(w) and work.at[i + 1][0] == p else 0
            row.append((work.at[i][1], w[i], y))
        if row:
            yield (work.key, str(p), row)


def dictionary(rows, mode):
    canon = {w: "ال" + m[1] for x, p, v in rows for _, w, _ in v if (m := DEF.fullmatch(w))}
    if mode == "plus_bare":
        possible = defaultdict(set)
        for t in set(canon.values()):
            for raw, art in forms(t[2:]):
                if not art:
                    possible[raw].add(t)
        for t, ls in possible.items():
            if t not in canon and len(ls) == 1:
                canon[t] = next(iter(ls))
    return canon


def order(a, b):
    if a == b:
        return "same"
    if a == b[::-1]:
        return "reverse"
    return "other"


def marked(left, right):
    return bool(({1} & left and {-1} & right) or ({-1} & left and {1} & right))


def four_counts(pool, mode, rows, lookup, exclude):
    """Reproduce previous *any four within 40* opportunities. Only Joseph."""
    found = defaultdict(list)
    for name, p, v in rows:
        selected = [(i, lookup[w]) for i, w, _ in v if w in lookup and lookup[w] not in exclude]
        for terms, idx in four_in(selected):
            found[frozenset(terms)].append((name, p, terms, idx))
    for units in found.values():
        for (a, b, c, d), (e, f, g, h) in combinations(units, 2):
            if a == e:
                continue
            yield (
                pool,
                mode,
                int(bool(exclude)),
                a,
                b,
                " ".join(map(str, d)),
                " ".join(c),
                e,
                f,
                " ".join(map(str, h)),
                " ".join(g),
                order(c, g),
            )


def project(rows, lookup, exclude):
    units = []
    for name, p, v in rows:
        values = defaultdict(list)
        for i, w, y in v:
            if w in lookup and lookup[w] not in exclude:
                values[lookup[w]].append((i, y))
        if len(values) >= 3:
            units.append((name, p, values))
    return units


def relevant(units, cross):
    postings = defaultdict(list)
    for n, (name, p, vals) in enumerate(units):
        common = Counter(k for t in vals for k in postings[t])
        for i, k in common.items():
            if k < 3 or name == units[i][0]:
                continue
            if cross and name[:2] == units[i][0][:2]:
                continue
            yield units[i], units[n]
        for t in vals:
            postings[t].append(n)


def describe(sa, sb, keys, where):
    def project_one(side):
        terms = tuple(sorted(keys, key=lambda k: side[k][where][0]))
        at = [side[t][where][0] for t in terms]
        return terms, " ".join(map(str, at)), at[-1] - at[0]

    a, idx_a, n = project_one(sa)
    b, idx_b, m = project_one(sb)
    here = [t for t in a if marked({sa[t][where][1]}, {sb[t][where][1]})]
    return a, idx_a, b, idx_b, max(n, m), order(a, b), here


def compare(pool, mode, rows, exclude, lookup, counts, record):
    units = project(rows, lookup, exclude)
    for (a, b, vals), (c, d, other) in relevant(units, pool == "BBxPI"):
        keys = vals.keys() & other.keys()
        k = len(keys)
        once = all(len(vals[t]) == len(other[t]) == 1 for t in keys)
        first, ip, last, jp, span, kind, here = describe(vals, other, keys, 0)
        any_marks = [t for t in first if marked({x[1] for x in vals[t]}, {x[1] for x in other[t]})]
        _, _, _, _, span2, kind2, _ = describe(vals, other, keys, -1)
        label = (pool, mode, int(bool(exclude)))
        # Keep all Joseph comparisons, every marked case and every primary
        # four-term opportunity. Retain both kinds of four-term reverse
        # within 40 for sensitivity screens. Larger counts are aggregated.
        if (
            pool in ("PI", "QA", "BBxPI")
            or any_marks
            or k >= 4
            and (
                min(span, span2) <= 40
                and ((mode == "definite" and exclude) or (kind == "reverse" or kind2 == "reverse"))
            )
        ):
            record.append(
                (
                    *label,
                    a,
                    b,
                    c,
                    d,
                    k,
                    span,
                    kind,
                    int(once),
                    span2,
                    kind2,
                    " ".join(any_marks),
                    " ".join(here),
                    " ".join(first),
                    ip,
                    " ".join(last),
                    jp,
                )
            )
        lo = min(span, span2)
        if k == 3 and lo > 40:
            continue
        for bound in LIMITS:
            if lo > bound or (k == 3 and bound != 40):
                continue
            field = (*label, bound if bound != 10**9 else 0, "3" if k == 3 else "4+")
            data = counts[field]
            if span <= bound:
                data["opportunities"] += 1
                data[kind] += 1
                data["once"] += once
                data["once_reverse"] += once and kind == "reverse"
                data["marked_any"] += int(bool(any_marks))
                data["marked_any_reverse"] += int(bool(any_marks) and kind == "reverse")
                data["marked_selected"] += int(bool(here))
                data["marked_selected_reverse"] += int(bool(here) and kind == "reverse")
                data["expected"] += 1 / factorial(k)
            if span2 <= bound:
                data["last_opportunities"] += 1
                data["last_reverse"] += kind2 == "reverse"


def run(corpora, typed):
    groups = defaultdict(list)
    for x in chain(corpora, afnan(typed)):
        if x.key == "BB00002":
            for n, a, b in pi_parts(x):
                groups["PI"].extend(sparsify(Work(n, x.w[a:b], x.at[a:b])))
        else:
            groups[panel(x)].extend(sparsify(x))
    groups["BBxPI"] = groups["BB"] + groups["PI"]
    four, record = [], []
    counts = defaultdict(Counter)
    for pool, rows in groups.items():
        for mode in ("definite", "plus_bare"):
            lookup = dictionary(rows, mode)
            for exclude in (ENDS, set()):
                for bound in LIMITS:
                    counts[(pool, mode, int(bool(exclude)), 0 if bound == 10**9 else bound, "4+")]
                counts[(pool, mode, int(bool(exclude)), 40, "3")]
                if pool in ("PI", "QA"):
                    four.extend(four_counts(pool, mode, rows, lookup, exclude))
                compare(pool, mode, rows, exclude, lookup, counts, record)
        print(pool, len(rows), len(record), flush=True)
    prefix = "panel method exclude_labels"
    write("shared-fours.csv", prefix + " id1 unit1 at1 words1 id2 unit2 at2 words2 order", four)
    write(
        "shared-terms.csv.gz",
        prefix
        + " id1 unit1 id2 unit2 k span order once last_span last_order marked_any marked_here words1 at1 words2 at2",
        record,
    )
    keys = "opportunities same reverse other once once_reverse marked_any marked_any_reverse marked_selected marked_selected_reverse expected last_opportunities last_reverse"
    write(
        "shared-orders.csv",
        prefix + " limit k " + keys,
        [
            (*k, *(round(v[s], 9) if s == "expected" else v[s] for s in keys.split()))
            for k, v in counts.items()
        ],
    )
    result = {}
    for k, v in counts.items():
        p, m, e, bound, size = k
        if m == "definite" and e and bound == 40 and size == "4+":
            result[p] = {s: round(v[s], 9) for s in keys.split()}
    dump("shared-lines.json", result)


if __name__ == "__main__":
    run(inputs(sys.argv[1:-1]), sys.argv[-1])
