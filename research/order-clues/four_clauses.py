"""The first four three-word groups and Q 112. See four-clauses-plan.
All counts are retrospective. No external corpora stored in this result.
"""

import sys, itertools
from collections import defaultdict, Counter
from bisect import bisect_right
from xml.etree import ElementTree as ET
import numpy as np
from positions import val
from stage import normalize
from circle_text import conjunctions
from paired_halves import original
from reversed_clauses import runs, mask, EX
from kawthar import load, data, repeat, groups
from number_lookup import write
from official_openings import parse

T = (220, 231, 240, 311)
B = (216, 231, 240, 304)
NAMES = ["exact", "five", "seven", "two_L1_11", "two_L1_11_seven", "middle_pair"]
ORDERS = list(itertools.permutations(T))
BANDS = (120, 220, 231, 235, 240, 311, 401, 470)
FOLDS = str.maketrans("ٴھہۃے", "ءههةي")


def book(k, p):
    if k == "BH00155":
        return "tablet"
    if k == "BB00075":
        return "commentary"
    if k == "BB00003" and 1041 <= p <= 1077:
        return "IV.1"


def tally(a):
    z = np.sum(a == 0, axis=1)
    r = a.max(axis=1)
    e = (z >= 2) & (a.sum(axis=1) <= 11)
    return np.array([z == 4, r <= 5, r <= 7, e, e & (r <= 7), (a[:, 1] == 0) & (a[:, 2] == 0)])


def report(arr):
    return dict(zip(NAMES, map(int, arr.sum(axis=1))))


def local(a, b):
    return report(tally(np.abs(np.array([a]) - np.array(b))))


def store():
    return dict(numbers=Counter(), neighbors=[], best=[], middle=[], min_abs_error=10**9)


def candidate(rec, u, v, q):
    rec["numbers"]["eligible"] += int(len(u))
    if not len(u):
        return
    diff = np.abs(u - np.asarray(T))
    flags = tally(diff)
    rec["numbers"].update(report(flags))
    for j in np.flatnonzero(flags[2] | flags[3]):
        rec["neighbors"].append([*q(v[j]), u[j].tolist()])
    for j in np.flatnonzero(flags[5]):
        if len(rec["middle"]) < 50:
            rec["middle"].append([*q(v[j]), u[j].tolist()])
    errs = diff.sum(axis=1)
    e = int(errs.min())
    if e < rec["min_abs_error"]:
        rec["min_abs_error"] = e
        rec["best"] = []
    if e == rec["min_abs_error"]:
        for j in np.flatnonzero(errs == e)[:5]:
            if len(rec["best"]) < 5:
                rec["best"].append([*q(v[j]), u[j].tolist()])


def new():
    return dict(
        windows=defaultdict(store),
        permutations=defaultdict(lambda: defaultdict(Counter)),
        pairs=Counter(),
        examples=[],
        anagram_values=Counter(),
        ordered=dict(),
        unknown=Counter(),
    )


def batches(paths):
    part = defaultdict(list)
    lens = Counter()
    for k, p, t in original(paths):
        g = k[:2]
        s = conjunctions(t).split()
        part[g].append((k, p, t, s))
        lens[g] += len(s)
        if lens[g] >= 100000:
            yield g, part.pop(g)
            lens[g] = 0
    for g, seq in part.items():
        yield g, seq


def codewords(words):
    vocab = {}
    return np.array([vocab.setdefault(s, len(vocab)) for s in words])


def operations(dst, block, series, sets, widths, mode):
    words = [s for k, p, t, w in block for s in (t.split() if mode == "raw" else w)]
    sizes = np.array([len(t.split()) if mode == "raw" else len(w) for k, p, t, w in block])
    pos = sizes.cumsum()
    top = len(words)
    left = np.repeat(pos, sizes) - np.arange(top)

    def loc(i):
        j = bisect_right(pos, i)
        return (*block[j][:2], int(i - (pos[j - 1] if j else 0) + 1))

    if mode == "folded":
        words = [s.replace("ۥ", "").replace("ۦ", "").translate(FOLDS) for s in words]
    vals = np.array([val(s) if s else -1 for s in words])
    if mode == "primary":
        dst["unknown"].update(words[j] for j in np.flatnonzero(vals < 0) if len(words[j]) == 1)
    ids = codewords(words)
    invalid = np.r_[0, (vals < 0).cumsum()]
    cs = np.r_[0, vals.cumsum()]
    for d in widths:
        size = 4 * d
        if top < size:
            continue
        ok = np.flatnonzero(
            (left[: top - size + 1] >= size) & (invalid[size:] == invalid[:-size])
        )
        v = np.column_stack([cs[ok + (r + 1) * d] - cs[ok + r * d] for r in range(4)])
        prefix = str(d) if mode == "primary" else mode
        full = dst["windows"][prefix]
        full["numbers"]["raw"] += int((left >= size).sum())
        candidate(full, v, ok, loc)
        if mode == "primary":
            # For close comparisons in ANY order all values must lie between
            # min(T)-11 and max(T)+11. Count middle pairs without that filter.
            keep = ((v >= 209) & (v <= 322)).all(axis=1)
            close = v[keep]
            perms = dst["permutations"][prefix]
            middle = np.isin(v[:, 1], T) & np.isin(v[:, 2], T)
            hist = Counter(map(tuple, v[middle, 1:3].tolist()))
            for order in ORDERS:
                r = report(tally(np.abs(close - order)))
                r["middle_pair"] = hist[order[1:3]]
                perms[" ".join(map(str, order))].update(r)
        # Left of the two center words for an even width. Also count all
        # phases at this period without counting a single start twice.
        if mode == "primary" or d == 3:
            center = (d - 1) // 2
            sel = ok + center
            use = (
                (ids[sel] == ids[sel + d])
                & (ids[sel] == ids[sel + d * 2])
                & (ids[sel] == ids[sel + d * 3])
            )
            oo = ok[use]
            vv = v[use]
            for label, u, r in [("same", vv, oo)]:
                e = dst["windows"][prefix + "." + label]
                candidate(e, u, r, loc)
            yes = np.array([words[j + center] == "كل" for j in oo], dtype=bool)
            candidate(dst["windows"][prefix + ".kull"], vv[yes], oo[yes], loc)
            if d == 3:
                for label in ("same", "kull"):
                    rr = dst["windows"][prefix + "." + label]
                    walk = np.flatnonzero(left >= size) + center
                    good = (
                        (ids[walk] == ids[walk + d])
                        & (ids[walk] == ids[walk + d * 2])
                        & (ids[walk] == ids[walk + d * 3])
                    )
                    rr["numbers"]["raw"] += int(
                        good.sum()
                        if label == "same"
                        else sum(words[x] == "كل" for x in walk[good])
                    )
            if mode == "primary":
                for j, vrow in zip(oo, vv):
                    is_first = (
                        left[j] + d > (sizes[bisect_right(pos, j)])
                        or words[j + center - d] != words[j + center]
                    )
                    row = (*loc(j), words[j + center], vrow.tolist(), bool(is_first))
                    if d == 3:
                        series.append(row)
                        if is_first:
                            for label in (
                                "head",
                                "head.kull" if row[3] == "كل" else "head.other",
                            ):
                                candidate(
                                    dst["windows"][prefix + "." + label],
                                    np.array([vrow]),
                                    [j],
                                    loc,
                                )
                    if vrow[0] == 231 and vrow[1] == 240 or vrow[0] == 235 and vrow[1] == 120:
                        dst["ordered"].setdefault(prefix, []).append(row)
        if d == 3 and mode == "primary":
            for j in (1, 2, -1, -2):
                z = oo + j
                z = z[(z >= 0) & (z < top)]
                z = z[left[z] >= 12]
                z = z[np.isin(z, ok)]
                if len(z):
                    x = np.column_stack([cs[z + (r + 1) * 3] - cs[z + r * 3] for r in range(4)])
                    candidate(dst["windows"]["shift" + str(j)], x, z, loc)
            for name in ("tablet", "earlier", "commentary", "IV.1"):
                if not any(
                    book(k, p) == ("tablet" if name == "earlier" else name)
                    for k, p, t, w in block
                ):
                    continue
                m = np.array(
                    [
                        book(k, p) == ("tablet" if name == "earlier" else name)
                        and (name != "earlier" or p < 29)
                        for k, p, t, w in block
                    ]
                )
                z = m[np.searchsorted(pos, ok, side="right")]
                if z.any():
                    candidate(sets[name], v[z], ok[z], loc)
    if mode != "primary" or top < 6:
        return
    j = np.flatnonzero((left[:-5] >= 6) & (invalid[6:] == invalid[:-6]))
    a = cs[j + 3] - cs[j]
    b = cs[j + 6] - cs[j + 3]
    dst["pairs"]["eligible"] += int(len(j))
    repeatcenter = ids[j + 1] == ids[j + 4]
    for x, y in [(231, 240), (235, 120), (220, 231), (240, 311), (120, 235), (240, 231)]:
        sel = (a == x) & (b == y)
        key = str(x) + "_" + str(y)
        dst["pairs"][key] += int(sel.sum())
        dst["pairs"][key + "_center"] += int((sel & repeatcenter).sum())
        for i in j[sel]:
            if words[i + 1] == words[i + 4]:
                dst["examples"].append([key, *loc(i), words[i + 1]])
    for i, t in zip(j[a == b], a[a == b]):
        first = words[i : i + 3]
        second = words[i + 3 : i + 6]
        if first == second:
            continue
        if mask(first) != mask(second):
            continue
        dst["pairs"]["diff_anagrams"] += 1
        dst["anagram_values"][str(t)] += 1
        dst["pairs"]["diff_ana_center"] += int(first[1] == second[1])
        if int(t) in BANDS:
            dst["examples"].append(["anagram", *loc(i), int(t), first[1] == second[1]])


def across(paths):
    counts = defaultdict(Counter)
    best = defaultdict(list)
    for k, p, t in original(paths):
        if k not in best:
            best[k] = []
        best[k].extend(conjunctions(t).split())
    for k, w in best.items():
        g = k[:2]
        for j, size, s in runs(w, 3, 4):
            start = j if j > 0 else j + 3
            end = j + 3 * size - (3 if j + 3 * size - 3 == len(w) - 1 else 0)
            n = (end - start) // 3
            if n < 4:
                continue
            z = counts[g]
            z["runs"] += 1
            z["max"] = max(z["max"], n)
            if s == "كل":
                z["kull"] += 1
                z["kull_max"] = max(z["kull_max"], n)
            for r in range(start, end - 9, 3):
                vals = [val("".join(w[a - 1 : a + 2])) for a in range(r, r + 12, 3)]
                if min(vals) < 1:
                    continue
                z["eligible"] += 1
                z.update(local(vals, T))
    return counts


def qcases(q, raw, series):
    v = {key: [sum(z)] for key, z in data(q, raw, False, "written").items()}
    chapters = groups(v)
    assert tuple(chapters[112]) == T
    qq = [(k, i + 1, a[i : i + 4]) for k, a in chapters.items() for i in range(len(a) - 3)]
    short = [k for k, a in chapters.items() if len(a) == 4]
    qarr = np.array([t for k, j, t in qq])
    starts = np.array([j for k, j, t in qq]) == 1
    whole = np.array([k in short for k, j, t in qq])
    out = {}
    for g, vec in series.items():
        tbl = defaultdict(Counter)
        found = []
        closest = defaultdict(list)
        # Use first-column indexing to find all close cases. Also score all
        # 5890+ references against each unambiguous run of four.
        refs = defaultdict(list)
        for r, (k, p, t) in enumerate(qq):
            refs[t[1], t[2]].append(r)
        left = qarr[:, 0]
        for k, p, j, s, b, first in vec:
            idx = np.flatnonzero(abs(left - b[0]) <= 11)
            m = tally(abs(qarr[idx] - b))
            mid = refs.get(tuple(b[1:3]), [])
            for kind, a in (("all", None), ("open", starts), ("whole", whole)):
                c = report(m if a is None else m[:, a[idx]])
                c["middle_pair"] = len(mid) if a is None else int(a[mid].sum()) if mid else 0
                c["total"] = len(qq) if a is None else int(a.sum())
                prefix = kind + "."
                for lab in (
                    ["any"]
                    + (["kull"] if s == "كل" else [])
                    + (["head"] if first else [])
                    + (["head.kull"] if first and s == "كل" else [])
                ):
                    tbl[prefix + lab].update(c)
                if s == "كل":
                    z = np.arange(len(qq)) if a is None else np.flatnonzero(a)
                    err = abs(qarr[z] - b).sum(axis=1)
                    y = int(err.argmin())
                    r = int(z[y])
                    closest[kind].append([int(err[y]), k, p, j, qq[r][:2], first])
            for z in idx[m[2] | m[3]]:
                found.append([k, p, j, s, b, first, *qq[z]])
        out[g] = dict(
            by_scope=tbl,
            near=found,
            closest={tag: sorted(vals)[:8] for tag, vals in closest.items()},
        )
    return dict(verse_runs=len(qq), starts=int(starts.sum()), complete_chapters=short, counts=out)


def placement(a):
    # Only choices matching at least one term's loose 11 band can pass
    # any of the near rules, so prune before scoring. All choices distinct.
    pool = [[i for i, z in enumerate(a) if abs(z - x) <= 11] for x in T]
    loc = [t for t in itertools.product(*pool) if len(set(t)) == 4]

    def scores(v):
        q = np.array([[a[i] for i in t] for t in v]).reshape(-1, 4)
        out = tally(np.abs(q - T))
        return dict(
            close_to_opening=[[j + 1 for j in v[i]] for i in np.flatnonzero(out[2] | out[3])][
                :20
            ],
            counts=report(out),
        )

    blocks = [(i, i + 1) for i in range(0, 44, 2)]
    pairs = [(*u, *v) for u, v in itertools.permutations(blocks, 2)]
    rev = [s + t for j, k, l, m in pairs for s in [(j, k), (k, j)] for t in [(l, m), (m, l)]]
    all4 = scores(loc)
    del all4["counts"]["middle_pair"]
    return dict(
        all_ways=45 * 44 * 43 * 42,
        within_11_each=len(loc),
        pool=[[i + 1 for i in x] for x in pool],
        no_replacement=all4,
        oriented_blocks=dict(total=len(pairs), **scores(pairs)),
        both_orientations=dict(total=len(rev), **scores(rev)),
    )


def marked(raw, brl):
    # Confirm the exact marks in the BRL, with joined waw in both analyses.
    next(v for ids, v in parse(brl) if "534037040" in ids)
    t = next(
        "".join(p.itertext())
        for p in ET.parse(brl).iter()
        if p.tag.endswith("}p") and "کلّ دانی" in "".join(p.itertext())
    )
    t = t[t.index("علا کلّ دانی") :]
    t = conjunctions(t).split()[:12]
    norm = list(map(normalize, t))
    u = [val(s) for s in norm]
    assert tuple(sum(u[i : i + 3]) for i in (0, 3, 6, 9)) == B
    extra = [val(repeat(w, s, "all")) for w, s in zip(norm, t)]
    adjust = [b + sum(extra[i : i + 3]) for i, b in zip((0, 3, 6, 9), B)]
    qq = [
        sum(val(normalize(s)) + val(repeat(normalize(s), s, "all")) for s in raw["112." + str(j)])
        for j in range(1, 5)
    ]
    return dict(
        source=list(B), target=list(T), extra=extra, marked_source=adjust, marked_target=qq
    )


def run(args, brl):
    paths = args[3:]
    dst = defaultdict(new)
    series = defaultdict(list)
    s = defaultdict(store)
    for g, block in batches(paths):
        for mode, ws in (("primary", range(1, 6)), ("folded", [3]), ("raw", [3])):
            operations(dst[g], block, series[g], s, ws, mode)
    translation = {}
    for kind, path, pointed in [("simple", args[0], args[2]), ("uthmani", args[1], args[1])]:
        q, raw = load(path, pointed, kind)
        translation[kind] = qcases(q, raw, series)
        if kind == "simple":
            bb = marked(raw, brl)
    for g, rec in dst.items():
        rec["anagram_values"] = {
            i: n for i, n in rec["anagram_values"].items() if n > 1 or int(i) in BANDS
        }
        for d in rec["windows"].values():
            if not d["numbers"]["eligible"]:
                d["min_abs_error"] = None
        for width, order in rec["permutations"].items():
            assert order["220 231 240 311"] == {
                name: rec["windows"][width]["numbers"][name] for name in NAMES
            }
    w = next(
        w for k, p, t in original(paths) if k == EX and p == 29 for w in [conjunctions(t).split()]
    )
    a = [val("".join(w[i : i + 3])) for i in range(13, 13 + 3 * 45, 3)]
    assert tuple(a[:4]) == B
    return dict(
        note="All word coordinates 1-based in the named normalization. Triple keyword windows require the same middle word four times, including the initial run at each location. Even widths use left central word. Modes raw and folded are secondary. Folded translates high hamza, heh forms and yeh barree, removes two recitation marks and rejects resulting empty tokens. Near and best lists have locations and vector, middle has up to 50 examples per test. Exhaustive counts. Permutation middle pair is positions 2 and 3 only. no_replacement counts all close cases by enumeration of support, no middle-only test there. Anagram values listed only for predeclared bands or repeated values. q targets are verse sums, within chapter only, raw basmala excluded except at 1.1. Numeric comparisons on seen text are descriptive.",
        terms=list(T),
        controls=dst,
        regions=s,
        across=across(paths),
        q=translation,
        placement=placement(a),
        marks=bb,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:7], sys.argv[7]), sys.argv[8])
