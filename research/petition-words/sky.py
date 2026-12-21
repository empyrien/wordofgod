"""Count the images attached to two Arabic attributes, including the alternatives."""

from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys
from directions import c, FAMILY, order, expand, forms, HERE


LIGHT = {w: k for k in ("شمس", "قمر") for w in expand(k, True)}
START = {FAMILY[k] for k in ("BH00612", "BH05800", "BH00181")}
Q = "قيوميتك"
D = "قدوسيتك"
A = "قيومتك"
B = "قدوريتك"
FAMILY_SPELLINGS = {w: k for k in (Q, D, A, B) for w in expand(k, False)}
assert len(FAMILY_SPELLINGS) == 24
LABEL_PREFIX = [x + y + z for x, y, z in product(("", "و", "ف"), ("", "ب"), ("", "ال"))]


def head(form):
    w = c.inv.normalize(form)
    # One deterministic parse for grouping labels, alongside raw spellings.
    return min(
        [w]
        + [
            w[len(p) :]
            for p in LABEL_PREFIX
            if w.startswith(p) and len(w) - len(p) >= 3
        ],
        key=len,
    )


def naming(rows, kind):
    labels = defaultdict(list)
    for r in rows:
        q, d = (
            head(r[x]) if kind == "strip" else c.inv.normalize(r[x])
            for x in ("before_q", "before_d")
        )
        labels[tuple(sorted([q, d]))].append((r["pin"], q, d))
    return [
        dict(label=list(k), both=len({(q, d) for pin, q, d in v}) == 2, records=v)
        for k, v in sorted(labels.items())
        if len(v) > 1
    ]


def exceptions(path):
    pool = [
        r
        for r in c.read(path)
        if r["pin"].startswith("BB") and r["known"] == "0" and r["mode"] == "exact"
    ]
    closest = [r for r in pool if r["closest"] == "1"]
    first = {}
    for r in sorted(pool, key=lambda r: tuple(int(r[a]) for a in ("p", "i", "j"))):
        first.setdefault(r["pin"], r)
    info = {}
    for name, rows in [
        ("closest", closest),
        ("first", list(first.values())),
        ("all", pool),
    ]:
        contrasts = Counter(r["direction"] for r in rows)
        reversals = [(r["pin"], r["p"], r["i"]) for r in rows if r["direction"] == "DQ"]
        info[name] = dict(counts=contrasts, reversed=reversals)
        if name == "closest":
            info[name]["repeated"] = {k: naming(rows, k) for k in ("raw", "strip")}
    return info


def main(base, out, inputs=HERE):
    events = []
    pairs = []
    variants = []
    for pin, _, raw in c.inv.records(base):
        if pin != FAMILY[pin]:
            continue
        for p, s in enumerate(c.inv.paragraphs(raw), 1):
            words = c.inv.normalize(s).split()
            symbols = []
            names = []
            for i, w in enumerate(words):
                if w in LIGHT and i + 1 < len(words):
                    nxt = words[i + 1]
                    if len(nxt) >= 5 and nxt.endswith("يتك"):
                        symbols.append((i, LIGHT[w]))
                if w in FAMILY_SPELLINGS:
                    names.append((i, "Q" if FAMILY_SPELLINGS[w] in (A, Q) else "D"))
            opposite = list(order(names))
            if not symbols and not opposite:
                continue
            original = forms(s)
            for i, sym in symbols:
                events.append(
                    dict(
                        pin=pin,
                        known=int(pin in START),
                        p=p,
                        i=i + 1,
                        image=sym,
                        form=original[i],
                        following=original[i + 1],
                        family=words[i + 1],
                    )
                )
            for i, j, _ in order(symbols):
                x, y = (i, j) if LIGHT[words[i]] == "شمس" else (j, i)
                pairs.append(
                    dict(
                        pin=pin,
                        p=p,
                        i=i + 1,
                        j=j + 1,
                        gap=j - i,
                        first=LIGHT[words[i]],
                        sun=words[x + 1],
                        moon=words[y + 1],
                        surface=" ".join(
                            [original[x], original[x + 1], original[y], original[y + 1]]
                        ),
                    )
                )
            for i, j, d in opposite:
                x, y = (i, j) if d == "QD" else (j, i)
                q, h = FAMILY_SPELLINGS[words[x]], FAMILY_SPELLINGS[words[y]]
                k = (
                    "standard"
                    if q == Q and h == D
                    else (
                        "both" if q == A and h == B else ("short" if q == A else "ra")
                    )
                )
                variants.append(
                    dict(
                        pin=pin,
                        p=p,
                        i=i + 1,
                        j=j + 1,
                        direction=d,
                        mode=k,
                        q=original[x],
                        d=original[y],
                        before_q=original[x - 1] if x else "",
                        before_d=original[y - 1] if y else "",
                    )
                )
    exact = {
        (r["pin"], str(r["p"]), str(r["i"]), str(r["j"]))
        for r in variants
        if r["mode"] == "standard"
    }
    assert exact == {
        (r["pin"], r["p"], r["i"], r["j"])
        for r in c.read(inputs / "directions.csv")
        if r["mode"] == "exact"
    }
    c.write(out / "adjacency.csv", events)
    c.write(out / "solar.csv", pairs)
    c.write(out / "spelling.csv", variants)
    result = {"orders": exceptions(inputs / "directions.csv")}
    for auth in ("BB", "BH"):

        def subset(arr):
            return [r for r in arr if r["pin"].startswith(auth)]

        comp = defaultdict(set)
        for r in subset(pairs):
            comp[r["sun"], r["moon"]].add(r["pin"])
        tagged = [r for r in subset(events) if r["family"] in (Q, D)]
        stats = {}
        for mode in ("standard", "short", "ra", "both"):
            v = [r for r in subset(variants) if r["mode"] == mode]
            stats[mode] = [len(v), len({r["pin"] for r in v})]
        result[auth] = dict(
            occurrences=len(subset(events)),
            positions=Counter(r["image"] for r in subset(events)),
            exact=tagged,
            variants=stats,
            paired=len(subset(pairs)),
            works=len({r["pin"] for r in subset(pairs)}),
            assignments=len(comp),
            repeated=[
                dict(
                    sun=a,
                    moon=b,
                    works=sorted(pins),
                    opposite=sorted(comp.get((b, a), [])),
                )
                for (a, b), pins in sorted(comp.items())
                if len(pins) > 1
            ],
            swapped=[(a, b) for a, b in comp if a < b and (b, a) in comp],
        )
    c.save(out / "sky.json", result)
    return result


if __name__ == "__main__":
    d = main(*map(Path, sys.argv[1:]))
    for auth in ("BB", "BH"):
        print(
            auth,
            {k: v for k, v in d[auth].items() if k not in ("repeated", "exact")},
            len(d[auth]["repeated"]),
            len(d[auth]["exact"]),
        )
