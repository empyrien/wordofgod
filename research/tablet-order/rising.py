"""Prayers in increasing thirty-letter groups. Optimize no language scores."""

from materials import documents, save, stable, holm, val
from prayers import selected, whole
from language import nearby, packet
from refrain_exact import vector
from refrain_factor import keys
from collections import Counter, defaultdict
from itertools import groupby
import numpy as np
import sys


def digest(path):
    return stable("/".join(path))


def numbered(D):
    lex = sorted(
        {t for d in D.values() for r in [d.runs[0], d.runs[-1]] for t in r.titles}
    )
    idx = {w: i for i, w in enumerate(lex)}
    data = []
    for k, d in sorted(D.items()):
        a, b = [[idx[x] for x in r.titles] for r in (d.runs[0], d.runs[-1])]
        data.append((d.code, d.letters // 30, k, tuple(a), tuple(b)))
    return lex, sorted(data, reverse=True)


def match(data, labels, single=False):
    # Proceed in descending bin order. For each prefix, retain all records
    # in the closest higher bin where that prefix was seen.
    known = {}
    answers = {}
    for (lang, b), rows in groupby(data, lambda z: z[:2]):
        group = list(rows)
        for code, x, k, first, end in group:
            best = None
            choices = []
            for i in range(1, 1 + (1 if single else len(end))):
                marker = (code, tuple(labels[t] for t in end[-i:]))
                if marker not in known:
                    continue
                dist, items = known[marker]
                for z, a in items:
                    spelling = sum(t == v for t, v in zip(a, end[-i:]))
                    priority = dist - x, -i, -spelling
                    if best is None or priority < best:
                        best = priority
                        choices = []
                    if priority == best:
                        choices.append(z)
            if choices:
                answers[k] = (best[0], -best[1], -best[2], sorted(choices))
        for code, x, k, first, end in group:
            for i in range(1, 1 + (1 if single else len(first))):
                marker = (code, tuple(labels[t] for t in first[:i]))
                if marker not in known or known[marker][0] > x:
                    known[marker] = (x, [])
                known[marker][1].append((k, first[:i]))
    return answers


def direct(data, letters):
    # Exhaustive pairwise check independent of the prefix table.
    out = {}
    for code, x, k, a, b in data:
        cand = defaultdict(list)
        for lang, y, q, c, d in data:
            if code != lang or x >= y:
                continue
            for u in range(1, 1 + min(len(c), len(b))):
                z = list(zip(b[-u:], c[:u]))
                if all(letters[left] == letters[r] for left, r in z):
                    cand[y - x, -u, -sum(left == r for left, r in z)].append(q)
        if cand:
            w = min(cand)
            out[k] = (w[0], -w[1], -w[2], sorted(cand[w]))
    return out


def paths(data, answers, step=False):
    routes = {}
    for code, x, k, a, b in data:
        p = answers.get(k)
        if p and len(p[3]) == 1 and (not step or p[0] == 1):
            routes[k] = [k] + routes[p[3][0]]
        else:
            routes[k] = [k]
    return routes


def counts(data, A, step=False):
    by = defaultdict(list)
    for code, x, k, a, b in data:
        by[code].append(k)
    routes = paths(data, A, step)
    res = {}
    for tag, ids in [("all", list(routes)), *by.items()]:
        t = [A[k] for k in ids if k in A and (not step or A[k][0] == 1)]
        v = [routes[k] for k in ids]
        use = [q for q in v if len(q) >= 6]
        res[tag] = dict(
            starts=len(ids),
            linked=len(t),
            ties=sum(len(i[3]) > 1 for i in t),
            unique=sum(len(i[3]) == 1 for i in t),
            changed=sum(len(i[3]) == 1 and i[1] != i[2] for i in t),
            reachable=len({k for q in v for k in q[1:]}),
            longest=max(map(len, v)),
            six=len(use),
            in_six=len(set(k for q in use for k in q)),
            twelve=sum(len(q) >= 12 for q in v),
        )
    return res


def trials(data, lex, alphabet):
    nums = alphabet @ np.array([vector(w) for w in lex], dtype=np.int32).T
    assert nums[0].tolist() == [val(w) for w in lex]
    saved = {}
    result = []
    for row in nums.tolist():
        group = {}
        equiv = tuple(group.setdefault(x, i) for i, x in enumerate(row))
        if equiv not in saved:
            A = match(data, equiv)
            saved[equiv] = max(map(len, paths(data, A).values()))
        result.append(saved[equiv])
    return result, len(saved)


def readers(D, part, routes):
    joins = []
    letters = []
    leading = {}
    prefixes = []
    sizes = Counter()
    for lang in sorted(set(d.code for d in D.values())):
        group = [k for k, d in D.items() if d.code == lang]
        walks = sorted(
            (routes[k] for k in group if len(routes[k]) >= 6),
            key=lambda v: (-len(v), digest(v)),
        )
        if not walks:
            continue
        path = walks[0]
        leading[lang] = path
        joins.extend(
            whole(
                D, part + "/rise/" + lang + "/" + digest(path), path[2], path[3], group
            )
        )
        for path in walks:
            for side in [1, -1]:
                z = []
                for k in path:
                    row = D[k].at(0, side)
                    if not row:
                        break
                    z.append(row)
                sizes[len(z)] += 1
                if len(z) >= 6:
                    prefixes.append(
                        (-len(z), digest([*path, str(side)]), side, path, z)
                    )
    chosen = []
    for length, ident, side, path, words in sorted(prefixes)[:3]:
        loc = words[:6]
        near = [D[k].at(0, 2 * side) or D[k].at(0, -side) for k in path[:6]]
        if not all(near):
            role = "reversed"
            near = loc[::-1]
        else:
            role = "neighbor"
        shuffle = [loc[i - 1] for i in (3, 1, 5, 2, 6, 4)]
        for r, q in [
            ("ordered", loc),
            ("shuffled", shuffle),
            (role, near),
            ("prose", nearby(D, loc, 6)),
        ]:
            letters.append((part + "/word/" + ident, r, q))
        chosen.append(
            dict(
                path=path,
                id=ident,
                direction=side,
                length=-length,
                control=role,
                next_positions=[x[:-1] for x in words[6:12]],
            )
        )
    return dict(leaders=leading, complete_prefix=sizes, cases=chosen), joins, letters


def main(src, folder, work):
    D = documents(src, folder)
    summary = {}
    locations = {}
    randomized = {}
    p = {}
    alph = keys(9999, 302017, True)
    joins = []
    letters = []
    for part in ["explore", "reserve"]:
        pool = selected(D, part)
        lex, data = numbered(pool)
        codes = [val(t) for t in lex]
        ordinary = match(data, codes)
        literal = match(data, range(len(lex)))
        assert direct(data, codes) == ordinary
        assert direct(data, range(len(lex))) == literal
        one = match(data, codes, True)
        routes = paths(data, ordinary)
        info = dict(
            standard=counts(data, ordinary),
            exact=counts(data, literal),
            one_name=counts(data, one),
            next_bin=counts(data, ordinary, True),
        )
        locations[part] = dict(
            lex=lex, units=data, ordinary=ordinary, literal=literal, one=one
        )
        info["readers"], seams, words = readers(pool, part, routes)
        joins += seams
        letters += words
        print(part, {k: v["all"] for k, v in info.items() if "all" in v}, flush=True)
        y, distinct = trials(data, lex, alph)
        assert y[0] == max(map(len, routes.values()))
        randomized[part] = y
        p[part] = sum(x >= y[0] for x in y) / len(y)
        info["null"] = dict(
            observed=y[0],
            mean=float(np.mean(y[1:])),
            table=Counter(y[1:]),
            distinct=distinct,
            p=p[part],
        )
        print(part, info["null"], flush=True)
        summary[part] = info
    summary["holm"] = holm(p)
    for name, rows, seed in [("whole", joins, 220674), ("words", letters, 220675)]:
        summary[name] = packet(work, "rise-" + name, rows, seed)
        print(name, len(rows))
    save("rising.json", summary)
    save("rising-locations.json.gz", locations)
    save("rising-trials.json.gz", randomized)


if __name__ == "__main__":
    main(*sys.argv[1:])
