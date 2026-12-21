"""Find the frozen word pairs, their matched alternatives and source overlap."""

from collections import defaultdict, Counter
from itertools import groupby, product
from fractions import Fraction
from math import comb
from pathlib import Path
import sys
from collect import c, FAMILY, HERE, inventory, PREFIXES
from source import key

NAMED = {FAMILY[t] for t in ["BH00004", "BH00007", "BH00648"]}
EXCLUDE = NAMED | {
    FAMILY[r["pin"]]
    for r in c.read(HERE.parent / "ruby-and-certainty/passages.csv")
    if r["mode"] == "all" and r["author"] in ["BB", "BH"]
}
GROUPS = ("explanation", "different")


def library(base):
    for k, p, w in inventory(base, "BH"):
        if k not in EXCLUDE:
            yield k, p, w


def before(school, history):
    sys.path.insert(0, str(HERE.parent / "points-and-direction"))
    from school import samples
    from historical import pages

    for book in samples(school):
        for p, g in groupby(enumerate(book.at), lambda z: z[1][0]):
            yield "SH", book.key, p, [book.w[i] for i, _ in g]
    for k, p, s in pages(history):
        yield "ET", k, p, s.split()


def lookup(stems):
    a = defaultdict(dict)
    for x in sorted(stems):
        for v in ("", "و", "ف"):
            for w in ("", "ب", "ك", "ل"):
                a[v + w + x][x] = False
        for p in PREFIXES:
            a[p + x][x] = True
    return {k: tuple(v.items()) for k, v in a.items()}


def marginal(base, forms):
    # This pass uses the frequency of each word alone.
    df = defaultdict(set)
    for k, p, w in library(base):
        for token in set(w):
            for x, _ in forms.get(token, ()):
                df[x].add(k)
    return {x: len(v) for x, v in df.items()}


def blocks(pairs, freq):
    chosen = []
    layouts = []
    for group in GROUPS:
        rows = [r for r in pairs if r["group"] == group]
        grade = "G" if group == "explanation" else "R"
        order = sorted(rows, key=lambda r: (-int(r[grade]), *key(r)))
        used = set()
        kept = []
        for r in order:
            x, y = key(r)
            record = dict(
                group=group,
                left=x,
                right=y,
                agreed=r[grade],
                n_left=freq.get(x, 0),
                n_right=freq.get(y, 0),
                block="",
            )
            if not record["n_left"] or not record["n_right"]:
                record["status"] = "absent"
            elif used.intersection((x, y)):
                record["status"] = "reused"
            else:
                record["status"] = "odd"
                used.update([x, y])
                kept.append(record)
            chosen.append(record)
        kept.sort(key=lambda r: (r["n_right"], *key(r)))
        for i in range(0, len(kept) - 1, 2):
            a, b = kept[i : i + 2]
            n = i // 2 + 1
            for r in (a, b):
                r["status"] = "matched"
                r["block"] = n
            x, y = key(a)
            s, t = key(b)
            assert len({x, y, s, t}) == 4
            layouts.append((group, n, (x, y), (s, t), (x, t), (s, y)))
    return chosen, layouts


def possible_text(w, i, j):
    # Is there any exact sequence, length >=6 and contained in this paragraph,
    # covering both tokens? Long intervals only need their minimum span checked.
    if j - i + 1 >= 6:
        yield tuple(w[i : j + 1])
    else:
        for a in range(max(0, j - 5), min(i, len(w) - 6) + 1):
            yield tuple(w[a : a + 6])


def contacts(data, forms, edges):
    df = defaultdict(set)
    defined = defaultdict(set)
    records = []
    phrases = defaultdict(list)
    desired = defaultdict(set)
    for x, y in edges:
        desired[x].add(y)
    stats = Counter()
    keys = set()
    for k, p, w in data:
        if not w:
            continue
        keys.add(k)
        stats["units"] += 1
        stats["tokens"] += len(w)
        at = defaultdict(list)
        for i, u in enumerate(w):
            matches = forms.get(u, ())
            if len(matches) > 1:
                stats["ambiguous_tokens"] += 1
            for x, article in matches:
                at[x].append((i, article))
                df[x].add(k)
                if article:
                    defined[x].add(k)
        for x in sorted(set(at) & desired.keys()):
            for y in sorted(desired[x] & at.keys()):
                for (m, am), (n, an) in product(at[x], at[y]):
                    if m == n or abs(m - n) > 19:
                        continue
                    i, j = sorted((m, n))
                    if k.startswith("BH"):
                        for v in possible_text(w, i, j):
                            phrases[v].append(len(records))
                    records.append(
                        dict(
                            pin=k,
                            p=p,
                            left=x,
                            right=y,
                            at_left=m + 1,
                            at_right=n + 1,
                            gap=j - i,
                            article=int(am and an),
                            shared=0,
                        )
                    )
    stats["nonempty"] = len(keys)
    return df, defined, records, phrases, stats


def source_overlap(base, phrases, rows):
    wanted = defaultdict(set)
    for phrase in phrases:
        wanted[phrase[:2]].add(len(phrase))
    for k, p, w in inventory(base):
        for i in range(len(w) - 1):
            match = wanted.get((w[i], w[i + 1]))
            if match:
                for length in match:
                    if i + length > len(w):
                        continue
                    u = tuple(w[i : i + length])
                    for idx in phrases.get(u, ()):
                        rows[idx]["shared"] = 1


def summarize(name, edges, records, df, defined, output):
    scores = {}
    methods = ["primary", "article", "unshared"] if name == "BH" else [name]
    for method in methods:
        sources = defined if method == "article" else df
        keep = defaultdict(set)
        for r in records:
            if method == "article" and not r["article"]:
                continue
            if method == "unshared" and r["shared"]:
                continue
            keep[key(r)].add(r["pin"])
        for x, y in sorted(edges):
            n = len(sources[x])
            m = len(sources[y])
            both = len(keep[x, y])
            assert both <= min(n, m)
            q = Fraction(both, n) if n else Fraction(0)
            scores[method, x, y] = q
            output.append(
                dict(
                    method=method,
                    left=x,
                    right=y,
                    n_left=n,
                    n_right=m,
                    near=both,
                    rate=str(q),
                )
            )
    return scores


def sign(blocks):
    n = sum(b != 0 for b in blocks)
    k = sum(b > 0 for b in blocks)
    tail = Fraction(sum(comb(n, a) for a in range(k, n + 1)), 2**n)
    return dict(
        wins=k, losses=n - k, ties=len(blocks) - n, tail=str(tail), p=float(tail)
    )


def comparisons(layouts, scores):
    rows = []
    stats = {}
    for group in GROUPS:
        for m in ("primary", "article", "unshared", "SH", "ET"):
            diffs = []
            for g, n, *edges in layouts:
                if g != group:
                    continue
                a, b, d, e = (scores[m, *pair] for pair in edges)
                delta = a + b - d - e
                diffs.append(delta)
                rows.append(
                    dict(
                        group=g,
                        method=m,
                        block=n,
                        left1=edges[0][0],
                        right1=edges[0][1],
                        left2=edges[1][0],
                        right2=edges[1][1],
                        original1=str(a),
                        original2=str(b),
                        swap1=str(d),
                        swap2=str(e),
                        difference=str(delta),
                    )
                )
            stats[group + "/" + m] = sign(diffs)
    return rows, stats


def sortpos(r):
    return (r["pin"], int(r["p"]), *sorted((r["at_left"], r["at_right"])), *key(r))


def readings(pairs, rows, counts):
    yes = {key(r) for r in pairs if r["group"] == "explanation"}
    eligible = [
        r for r in counts if r["method"] == "primary" and key(r) in yes and r["near"]
    ]
    chosen = sorted(
        eligible, key=lambda r: (r["near"], r["n_left"] * r["n_right"], *key(r))
    )[:8]
    viewed = [min((r for r in rows if key(r) == key(t)), key=sortpos) for t in chosen]
    bridges = []
    used = Counter()
    last = {}
    for r in sorted(rows, key=sortpos):
        if key(r) not in yes or r["gap"] < 3:
            continue
        k, p = r["pin"], r["p"]
        i, j = sorted((r["at_left"], r["at_right"]))
        if i <= last.get((k, p), 0):
            continue
        last[k, p] = j
        used[k] += 1
        bridges.append(dict(**r, number=used[k], take1=j - 2, take2=j - 1))
    return (
        viewed,
        bridges,
        dict(
            works=len(used),
            pairs=len(bridges),
            maximum=max(used.values(), default=0),
            openings=sum(n >= 4 for n in used.values()),
            continued=sum(n >= 8 for n in used.values()),
        ),
    )


def main(base, school, history, out, source=HERE):
    out.mkdir(exist_ok=True, parents=True)
    pairs = [r for r in c.read(source / "pairs.csv") if r["group"] in GROUPS]
    stems = set(a for r in pairs for a in key(r))
    forms = lookup(stems)
    freq = marginal(base, forms)
    chosen, layouts = blocks(pairs, freq)
    edges = {key(r) for r in pairs} | {
        pair for layout in layouts for pair in layout[2:]
    }
    c.write(out / "cohorts.csv", chosen)
    counts = []
    stats = {}
    df, art, rows, phrases, stats["BH"] = contacts(library(base), forms, edges)
    assert freq == {x: len(v) for x, v in df.items()}
    source_overlap(base, phrases, rows)
    scores = summarize("BH", edges, rows, df, art, counts)
    rows.sort(key=sortpos)
    c.write(out / "contacts.csv", rows)
    nearest = {}
    for r in rows:
        entry = (key(r), r["pin"])
        if entry not in nearest or r["gap"] < nearest[entry]["gap"]:
            nearest[entry] = r
    c.write(out / "nearest.csv", sorted(nearest.values(), key=sortpos))
    viewed, bridges, stats["stream"] = readings(pairs, rows, counts)
    cols = list(rows[0])
    c.write(out / "selected.csv", viewed, fields=cols)
    c.write(out / "intervals.csv", bridges, fields=cols + ["number", "take1", "take2"])
    print("BH", stats["BH"], stats["stream"], len(viewed), flush=True)
    for name, group in groupby(before(school, history), lambda r: r[0]):
        df, art, sites, _, stats[name] = contacts(
            ((k, p, w) for _, k, p, w in group), forms, edges
        )
        scores.update(summarize(name, edges, sites, df, art, counts))
    diffs, stats["comparisons"] = comparisons(layouts, scores)
    stats["excluded_families"] = sorted(EXCLUDE)
    c.write(out / "differences.csv", diffs)
    c.write(out / "edges.csv", counts)
    c.save(out / "totals.json", stats)
    print(stats["comparisons"], flush=True)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
