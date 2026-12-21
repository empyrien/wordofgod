"""How often do other alphabets reproduce a route? Also audit source context."""

from volumes import (
    load,
    save,
    profile,
    official,
    documents,
    val,
    incidence,
    V,
    BAGS,
    dice,
    walk,
    LEX,
)
from volume_test import collision_groups
from refrain_factor import keys
from collections import Counter, defaultdict
from recite import location
from materials import catalog
from pathlib import Path
import sys
import re
import numpy as np


def check_steps(rows, series, classes, labels):
    P = incidence(rows)
    den = P.sum(axis=1)
    words = [r["pin"] for r in rows]
    match = P @ P.T
    literal, dm = dice(P, None)
    assert np.array_equal(match, literal)
    same = np.ones(len(labels), dtype=bool)
    prefix = np.zeros(len(labels), dtype=np.int32)
    result = []
    for n, (x, y) in enumerate(zip(series, series[1:]), 2):
        i, j = words.index(x), words.index(y)
        gains = np.tile(match[i].astype(np.int16), (len(labels), 1))
        for cl, ids in classes.items():
            if not any(P[i, u] for u in cl) or all(P[i, u] for u in cl):
                continue
            h = P[:, list(cl)]
            a = np.minimum(h[i].sum(), h.sum(axis=1)) - h @ h[i]
            w = np.flatnonzero(a)
            if len(w):
                gains[np.ix_(ids, w)] += a[w].astype(np.int16)
        for r in [0, 1, 2, 3, len(labels) - 1]:
            expected, _ = dice(P, labels[r])
            assert np.array_equal(gains[r], expected[i])
        gains[:, i] = 0
        denom = den[i] + den
        target = gains[:, j].copy()
        gains[:, j] = 0
        better = target[:, None] * denom > gains * denom[j]
        forced = better.all(axis=1)
        assert forced[0]
        same &= forced
        prefix += same
        gain = int(target[0] - match[i, j])
        delta = set(rows[i]["titles"]) - set(rows[j]["titles"])
        extra = set(rows[j]["titles"]) - set(rows[i]["titles"])
        unequal = sorted(
            (a, b, val(a)) for a in delta for b in extra if val(a) == val(b)
        )
        result.append(
            dict(
                start=x,
                end=y,
                matched=int(match[i, j]),
                gain=gain,
                unequal=unequal,
                den=int(denom[j]),
                forced=int(forced[1:].sum()),
                prefix=int(same[1:].sum()),
            )
        )
    return result, (prefix + 1).tolist()


def setview(rows, path):
    ids = [r["pin"] for r in rows]
    P = incidence(rows)
    result = {}
    _, bag = np.unique(BAGS, axis=0, return_inverse=True)
    for key, x in [("abjad", V), ("anagram", bag), ("spelling", None)]:
        m, d = dice(P, x)
        score = 2 * m / d
        np.fill_diagonal(score, 0)
        observed = []
        for k in path:
            if k not in ids:
                observed.append(dict(missing=k))
                continue
            i = ids.index(k)
            win = (
                np.flatnonzero(score[i] == score[i].max()) if score[i].max() > 0 else []
            )
            observed.append(
                dict(
                    pin=k,
                    best=float(score[i].max()),
                    ties=len(win),
                    ids=[ids[j] for j in win[:10]],
                )
            )
        start = path[0]
        seq = []
        while start not in seq and start in ids:
            seq.append(start)
            i = ids.index(start)
            win = (
                np.flatnonzero(score[i] == score[i].max()) if score[i].max() > 0 else []
            )
            if len(win) != 1:
                break
            start = ids[win[0]]
        n = 0
        for a, b in zip(seq, path):
            if a != b:
                break
            n += 1
        result[key] = dict(
            walk=seq,
            prefix=n,
            continued_by=start if start in seq and len(win) == 1 else None,
            detail=observed,
        )
    return result


def stricter(d, head):
    valid = set(d.names())
    if head:
        for row in d.paragraphs.values():
            t = [w[0] for w in row]
            if tuple(t[:2]) in {
                ("هو", "الله"),
                ("بسم", "الله"),
                ("باسم", "ربنا"),
                ("بسم", "ربنا"),
            }:
                v = []
                for w in t[2:]:
                    if w in LEX:
                        v.append(w)
                    else:
                        break
                if len(v) >= 2:
                    valid.update(v)
    return sorted(valid)


def sources(D, folder, original, path):
    cat = catalog(Path(folder))
    addr = defaultdict(set)
    for k, row in cat.items():
        if k not in D:
            continue
        for v in re.findall(r"bahai[.]org/r/(\d+)[^>]*>BRL_DA#", row["Publications"]):
            addr[v].add(k)
    new = []
    audit = {}
    conv = {}
    for r in original:
        k = r["pin"]
        ids = D[k].refs.split(",")
        pins = set().union(*(addr[i] for i in ids))
        if len(pins) != 1:
            continue
        pin = next(iter(pins))
        d = D[pin]
        other = profile(d)
        if not other:
            continue
        conv.setdefault(pin, []).append(k)
        new.append(dict(other, pin=k))
        if k in path:
            p, i = r["first"]
            a, b = other["first"]
            audit[k] = dict(
                pin=pin,
                official=[p, i + 1, D[k].word(p, i - 1)],
                other=[a, b + 1, d.word(a, b - 1)],
                added=sorted(set(other["titles"]) - set(r["titles"])),
                removed=sorted(set(r["titles"]) - set(other["titles"])),
                date=cat[pin]["Date"],
                source=d.refs,
            )
    return (
        [
            r
            for r in new
            if r["pin"]
            not in {k for group in conv.values() if len(group) > 1 for k in group}
        ],
        audit,
        conv,
    )


def paths_at_start(D, rows, path):
    ids = [r["pin"] for r in rows]
    P = incidence(rows)
    x, y = dice(P, V)
    z = x / y
    nearest, steps = walk(rows, z)
    before = []
    for route in steps:
        if len(route) < 6:
            continue
        seq = []
        for i in route:
            r = rows[i]
            w = location(D, r, -1)
            if w is None:
                break
            seq.append(w[-1])
        if len(seq) >= 6:
            before.append(seq)
    actual = "انت الله الله ربنا ربنا الله هو ربك".split()
    return dict(
        size=len(ids),
        all_starts=len(before),
        six=sum(q[:6] == actual[:6] for q in before),
        eight=sum(q[:8] == actual for q in before),
    )


def sensitivity(D, off, folder, trace, path):
    base = [r for _, r in trace if r]
    pi, details, mapping = sources(D, folder, base, path)
    official_all = [v for d in off.values() if (v := profile(d))]
    variants = {
        "base": base,
        "full": official_all,
        "omit_once": [
            dict(r, titles=sorted(set(r["titles"]) - {"العفو"}))
            if r["pin"] == path[2]
            else r
            for r in base
        ],
        "omit_all": [
            dict(r, titles=sorted(set(r["titles"]) - {"العفو"}))
            for r in base
            if set(r["titles"]) - {"العفو"}
        ],
        "parallel": pi,
    }
    for name, head in [("runs", False), ("headers_and_runs", True)]:
        variants[name] = [
            dict(r, titles=q) for r in base if (q := stricter(D[r["pin"]], head))
        ]
    result = {}
    for k, records in variants.items():
        assert all(len(r["titles"]) for r in records)
        result[k] = dict(n=len(records), **setview(records, path))
        if k in ("base", "full", "omit_once", "omit_all"):
            result[k].update(paths_at_start(D, records, path))
        z = result[k]
        print(
            k,
            z["n"],
            z["abjad"]["prefix"],
            z["abjad"]["walk"][:8],
            z.get("six"),
            flush=True,
        )
    return dict(
        variants=result,
        correspondence=details,
        ambiguous=[t for t in mapping.values() if len(t) > 1],
    )


def main(src, folder, xhtml):
    D = documents(src, folder)
    off = official(xhtml)
    D.update(off)
    panels = load("volumes-records.json.gz")
    study = load("volume-neighbors.json")
    alph = keys(9999, 302109, True) @ BAGS.T
    classes = defaultdict(list)
    for i, row in enumerate(alph.tolist()):
        for cl in collision_groups(row):
            classes[cl].append(i)
    res = {}
    prefixes = {}
    for label, panel in panels.items():
        series = study[label]["walks"][0]
        rows = next(
            [r for _, r in trace if r]
            for trace in panel.values()
            if any(r and r["pin"] == series[0] for _, r in trace)
        )
        summary = setview(rows, series)
        assert summary["abjad"]["walk"] == series
        stats, v = check_steps(rows, series, classes, alph)
        res[label] = dict(routes=summary, steps=stats, lengths=Counter(v[1:]))
        prefixes[label] = v
        print(
            label,
            summary["spelling"]["prefix"],
            [s["prefix"] for s in stats],
            flush=True,
        )
    res["source_check"] = sensitivity(
        D, off, folder, panels["official"]["DA"], study["official"]["walks"][0]
    )
    save("dependency.json", res)
    save("dependency-trials.json.gz", prefixes)


if __name__ == "__main__":
    main(*sys.argv[1:])
