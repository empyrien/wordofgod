"""Search for comparable sequences, preserving actual text order and testing transfer."""

from collections import Counter, defaultdict
from itertools import combinations, groupby
import sys
from names import inputs, panel, write, dump
from catalogue import agreement, orders
from pen_transfer import BASE, FULL, mark, table

LUT = {p + v: v for p in ("", "و", "ف") for v in BASE}


def cores(x, hits, cap, cut):
    # Retain left-anchored dense windows. Count different names, not repeated occurrences.
    series = []
    for z, (start, _) in enumerate(hits):
        if len(hits) - z < cut:
            break
        s = set()
        end = start
        for j in range(z, len(hits)):
            p, t = hits[j]
            if p - start >= cap or p - end > 15:
                break
            end = p
            s.add(t)
        if len(s) >= cut:
            series.append((start, end, len(s)))
    best = []
    for row in sorted(series, key=lambda z: (-z[2], z[0])):
        a, b, n = row
        c = (a + b) // 2
        lo = max(0, c - 180)
        hi = min(len(x.w) - 1, c + 180)
        if any(not (hi < lower or lo > h) for lower, h, *_ in best):
            continue
        names = list(dict.fromkeys(t for i, t in hits if lo <= i <= hi))
        best.append((lo, hi, a, b, n, names))
    return best


def census(x, hits, rows):
    a = "361" if x.key.startswith("361.") else panel(x)
    for cap, cut in ((180, 30), (100, 12)):
        for lo, hi, start, end, cnt, names in cores(x, hits, cap, cut):
            score = agreement(names, BASE)
            rows["dense"].append(
                (
                    a,
                    x.key,
                    cut,
                    x.loc(start),
                    x.loc(end),
                    cnt,
                    x.loc(lo),
                    x.loc(hi),
                    len(names),
                    score["multi"],
                    score["same"],
                    score["within"],
                    " ".join(names),
                )
            )


def common(x, events, rows):
    a = panel(x)
    for p, group in groupby(events, key=lambda v: x.at[v[0]][0]):
        group = list(group)
        if len(group) < 2:
            continue
        blocks = defaultdict(list)
        for j, (i, t) in enumerate(group):
            blocks[t[2]].append((i, t))
            if j + 1 == len(group):
                continue
            k, u = group[j + 1]
            if k - i > 5 or t == u or t[2] != u[2]:
                continue
            points = [i, k]
            terms = [t, u]
            if j + 2 < len(group):
                h, v = group[j + 2]
                if h - k <= 5 and v[2] == t[2] and v not in (t, u):
                    points.append(h)
                    terms.append(v)
            rows["pairs"].append(
                (
                    a,
                    x.key,
                    x.refs(points),
                    t[2],
                    *terms[:2],
                    terms[2] if len(terms) == 3 else "",
                    mark(x, i),
                )
            )
        for letter, ev in blocks.items():
            if len(ev) < 3:
                continue
            for (i, t), (k, u), (h, v) in combinations(ev, 3):
                if h - i > 40 or len({t, u, v}) != 3:
                    continue
                rows["wide"].append((a, x.key, x.refs([i, k, h]), letter, t, u, v, mark(x, i)))


def results(references, rows):
    data = {}
    triples = []
    for label, ref in references.items():
        pos = {t: i for i, t in enumerate(ref)}
        for a in ("BB", "BH"):
            out = Counter()
            bucket = defaultdict(Counter)
            for panelname, key, loc, letter, f, s, h, m in rows["pairs"]:
                if panelname != a or f not in pos or s not in pos:
                    continue
                before = pos[f] < pos[s]
                out["overall"] += 1
                out["forward"] += int(before)
                out["next"] += int(pos[s] == pos[f] + 1)
                out["previous"] += int(pos[s] == pos[f] - 1)
                out["within_next"] += int(
                    before
                    and not any(g[2:3] == letter and g in BASE for g in ref[pos[f] + 1 : pos[s]])
                )
                if m:
                    out["cued"] += 1
                    if "D" in m and "A" not in m:
                        out["descent"] += 1
                        out["descent_forward"] += int(before)
                    if "A" in m and "D" not in m:
                        out["ascent"] += 1
                        out["ascent_backward"] += int(not before)
                pair = tuple(sorted((f, s)))
                for group in ((key, pair), ("*", pair)):
                    bucket[group][before] += 1
                if h and h in pos:
                    pattern = [pos[z] for z in (f, s, h)]
                    order = "".join(str(sorted(pattern).index(z) + 1) for z in pattern)
                    out["order_" + order] += 1
                    if key not in ("BB00090", "BH00089"):
                        out["other_" + order] += 1
                    triples.append((label, a, key, loc, letter, f, s, h, order, m))
            for (k, t), votes in bucket.items():
                tag = "corpus" if k == "*" else "work"
                out[
                    tag
                    + "_"
                    + (
                        "up"
                        if votes[True] > votes[False]
                        else "down"
                        if votes[True] < votes[False]
                        else "tie"
                    )
                ] += 1
            for kind in ("wide", "pairs"):
                picks = set()
                for author, k, coord, g, u, v, w, c in rows[kind]:
                    if (
                        author != a
                        or k in ("BB00090", "BH00089")
                        or not all(t in pos for t in (u, v, w))
                    ):
                        continue
                    picks.add((pos[u], pos[v], pos[w]))
                for q, r, h in picks:
                    out[kind + "_different"] += 1
                    out[kind + "_increasing"] += int(q < r < h)
                    out[kind + "_decreasing"] += int(q > r > h)
            data[label + "_" + a] = out
    write(
        "catalogue-triples.csv",
        "source panel work positions letter first second third order cue",
        triples,
    )
    dump("catalogue-pairs.json", data)


def legacy(references):
    ans = {}
    for k, row in references.items():
        if k in ("abjad", "hijai"):
            continue
        heads = {}
        lookup = {}
        for t in row:
            if t == "الله":
                continue
            parts = t.split("_")
            root = parts[0]
            c = root[2] if root.startswith("ال") else root[0]
            heads.setdefault(c, t)
            for p in ("", "و", "ف"):
                lookup[p + root] = (t, parts[1:], c)
        ans[k] = (lookup, heads)
    return ans


def templates(x, leg, rows, cnt):
    w = x.w
    a = panel(x)
    for tag, (look, heads) in leg.items():
        ev = []
        for i, t in enumerate(w):
            if t not in look:
                continue
            name, extra, c = look[t]
            if extra and w[i + 1 : i + 1 + len(extra)] != extra:
                continue
            ev.append((i, name, c))
        targets = {
            line for seq in FULL.values() for line in (seq, seq[::-1]) if set(seq) <= heads.keys()
        }
        tagc = cnt[tag + "_" + a]
        for (i, t, c), (j, u, d), (k, v, e) in zip(ev, ev[1:], ev[2:]):
            if max(j - i, k - j) > 5 or x.at[i][0] != x.at[k][0]:
                continue
            tagc["triples"] += 1
            if c + d + e not in targets:
                continue
            test = (heads[c], heads[d], heads[e]) == (t, u, v)
            tagc["row"] += 1
            tagc["head"] += int(test)
            rows["prior"].append((tag, a, x.key, x.refs([i, j, k]), c + d + e, t, u, v, int(test)))


def main(*args):
    refs = orders()
    data = defaultdict(list)
    look = legacy(refs)
    cnt = defaultdict(Counter)
    for stream in (inputs(args), table()):
        for x in stream:
            hits = [(i, LUT[t]) for i, t in enumerate(x.w) if t in LUT]
            if len(hits) >= 12:
                census(x, hits, data)
            if panel(x) in ("BB", "BH"):
                common(x, hits, data)
                templates(x, look, data, cnt)
    results(refs, data)
    for name, f, head in [
        ("pairs", "catalogue-pairs.csv.gz", "panel work positions initial first second third markers"),
        ("wide", "catalogue-wide.csv.gz", "panel work positions initial first second third markers"),
        (
            "dense",
            "catalogue-series.csv.gz",
            "panel work minimum first last different start end unique multi agree pairs list",
        ),
        (
            "prior",
            "catalogue-prior.csv",
            "source panel work positions initials first second third heads",
        ),
    ]:
        write(f, head, data[name])
    dump("catalogue-prior.json", cnt)


if __name__ == "__main__":
    main(*sys.argv[1:])
