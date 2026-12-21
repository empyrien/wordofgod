"""Concordance of two attributes and the beginnings / ends construction."""

from collections import Counter, defaultdict
from pathlib import Path
from itertools import combinations, product
import sys
from prayers import c, FAMILY, ATTR, terms, HERE

sys.path.insert(0, str(HERE.parent / "explanations"))
from original import forms  # noqa: E402

KNOWN = {FAMILY[k] for k in ("BB00038", "BH00181", "BH00267")}
HEADS = [
    ("بداية بدايه بدايات", "نهاية نهايه نهايات"),
    ("اول", "اخر"),
    ("مشرق", "مغرب"),
    ("مشارق", "مغارب"),
    ("مطلع", "مغرب"),
    ("مطالع", "مغارب"),
]


def expand(names, article):
    return {
        a + b + al + s
        for a, b, al, s in product(
            ("", "و", "ف"), ("", "ب"), ("", "ال") if article else ("",), names.split()
        )
    }


LABELS = [(expand(a, True), expand(b, True)) for a, b in HEADS]
KINDS = {
    "exact": (expand("قيوميتك", False), expand("قدوسيتك", False)),
    "family": (set(terms(ATTR[15])), set(terms(ATTR[5]))),
    "short": (expand("قيوم", True), expand("قدوس", True)),
}


def labels(first, second):
    return [
        str(i + 1) + direction
        for i, (a, b) in enumerate(LABELS)
        for s, t, direction in ((a, b, "+"), (b, a, "-"))
        if first in s and second in t
    ]


def order(pairs):
    # Return positions of different types only. The direction is word order.
    for (i, a), (j, b) in combinations(pairs, 2):
        if 0 < j - i <= 19 and a != b:
            yield i, j, a + b


def report(pin, ps, units, contexts, others):
    known = int(pin in KNOWN)
    for p, para in enumerate(ps, 1):
        plain = c.inv.normalize(para).split()
        if not plain:
            continue
        here = set(plain)
        interesting = [
            k
            for k, (a, b) in KINDS.items()
            if not (here.isdisjoint(a) or here.isdisjoint(b))
        ]
        begins, ends = LABELS[0]
        both = not (here.isdisjoint(begins) or here.isdisjoint(ends))
        if not (both or interesting):
            continue
        rendered = forms(para)
        for k in interesting:
            a, b = KINDS[k]
            pos = [
                (i, "Q" if w in a else "D")
                for i, w in enumerate(plain)
                if w in a or w in b
            ]
            for i, j, d in order(pos):
                x, y = (i, j) if d == "QD" else (j, i)
                q = plain[x - 1] if x else ""
                h = plain[y - 1] if y else ""
                tags = labels(q, h)
                units.append(
                    dict(
                        pin=pin,
                        known=known,
                        p=p,
                        mode=k,
                        i=i + 1,
                        j=j + 1,
                        gap=j - i,
                        direction=d,
                        first=rendered[i],
                        second=rendered[j],
                        before_q=rendered[x - 1] if x else "",
                        before_d=rendered[y - 1] if y else "",
                        label=" ".join(tags),
                    )
                )
                if tags:
                    contexts.append(
                        dict(
                            pin=pin,
                            p=p,
                            mode=k,
                            i=i + 1,
                            j=j + 1,
                            labels=" ".join(tags),
                            excerpt=" ".join(rendered[max(i - 1, 0) : j + 1]),
                        )
                    )
        if both:
            pos = [
                (i, "B" if w in begins else "E")
                for i, w in enumerate(plain)
                if w in begins or w in ends
            ]
            for i, j, d in order(pos):
                if j - i < 2 or j + 1 == len(plain):
                    continue
                x, y = (i, j) if d == "BE" else (j, i)
                mode = ""
                for k, (a, b) in KINDS.items():
                    if plain[x + 1] in a and plain[y + 1] in b:
                        mode = k + "+"
                        break
                    if plain[x + 1] in b and plain[y + 1] in a:
                        mode = k + "-"
                        break
                others.append(
                    dict(
                        pin=pin,
                        known=known,
                        p=p,
                        i=i + 1,
                        j=j + 1,
                        gap=j - i,
                        direction=d,
                        heading_b=rendered[x],
                        next_b=rendered[x + 1],
                        heading_e=rendered[y],
                        next_e=rendered[y + 1],
                        type=mode,
                    )
                )


def analyze(units, others):
    totals = {}
    for auth, known, k in product(("BB", "BH"), (0, 1), KINDS):
        chosen = [
            r
            for r in units
            if r["pin"].startswith(auth) and r["known"] == known and r["mode"] == k
        ]
        group = defaultdict(list)
        for r in chosen:
            group[r["pin"]].append(r)
        best = [
            min(rs, key=lambda r: (r["gap"], r["p"], r["i"], r["j"]))
            for rs in group.values()
        ]
        for r in chosen:
            r["closest"] = int(r in best)
        totals[f"{auth}_{known}_{k}"] = dict(
            works=len(group),
            pairs=len(chosen),
            closest=Counter(r["direction"] for r in best),
            all=Counter(r["direction"] for r in chosen),
            labels=Counter(v for r in chosen for v in r["label"].split()),
            both=sum(len({t["direction"] for t in rs}) > 1 for rs in group.values()),
        )
    for auth, known in product(("BB", "BH"), (0, 1)):
        chosen = [
            r for r in others if r["known"] == known and r["pin"].startswith(auth)
        ]
        totals[f"{auth}_{known}_heads"] = dict(
            works=len({r["pin"] for r in chosen}),
            pairs=len(chosen),
            kinds=Counter(r["type"] or "other" for r in chosen),
        )
    return totals


def main(base, out):
    units = []
    contexts = []
    others = []
    counts = Counter()
    for pin, _, raw in c.inv.records(base):
        if FAMILY[pin] != pin:
            continue
        ps = c.inv.paragraphs(raw)
        if not any(c.inv.normalize(p) for p in ps):
            continue
        counts[pin[:2] + str(int(pin in KNOWN))] += 1
        report(pin, ps, units, contexts, others)
    totals = analyze(units, others)
    c.write(out / "directions.csv", units)
    c.write(out / "complements.csv", others)
    c.write(out / "marked.csv", contexts)
    c.save(out / "directions.json", dict(population=counts, pairs=totals))
    for k, v in totals.items():
        print(k, dict(v))
    print(counts)
    return totals


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
