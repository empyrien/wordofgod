"""Are reversals between two praises better described as inherited phrases?"""

import csv
import sys
from collections import Counter, defaultdict
from names import inputs, panel, HERE, write, dump
from five_verses import BASE, events, contiguous
from last_two import evaluate, find

LINKS = {"و", "ف"}


def reduced(w):
    # Remove unbound conjunctions and split only known conjunction + words.
    return [
        a[1:]
        if a
        in (
            "والذي",
            "فالذي",
            "وله",
            "فله",
            "وما",
            "فما",
            "وملك",
            "فملك",
            "والمهيمن",
            "والمهمين",
            "والقيوم",
            "والعزيز",
            "والمحبوب",
        )
        else a
        for a in w
        if a not in LINKS
    ]


def standard(w):
    return "".join(w).replace("السماوات", "السموات")


def adjacent(w, a, b):
    return all(t in LINKS for t in w[a + 1 : b])


def external(x, rows):
    w = x.w
    ev = [i for i, t in enumerate(w) if BASE.get(t) in (4, 5)]
    for n, i in enumerate(ev):
        a = ev[n - 1] if n else -100
        b = ev[n + 1] if n + 1 < len(ev) else len(w) + 100
        other = 9 - BASE[w[i]]
        close = any(0 < abs(p - i) <= 40 and BASE[w[p]] == other for p in ev[max(n - 40, 0) : n + 41])
        linked = int(
            a >= 0
            and adjacent(w, a, i)
            and BASE[w[a]] == other
            or b < len(w)
            and adjacent(w, i, b)
            and BASE[w[b]] == other
        )
        s = w[i + 1 : i + 15]
        r = reduced(s)
        for core, rec in (("ملك", "K"), ("ما", "W")):
            target = ["الذي", "له", core]
            if s[:3] != target and r[:3] != target:
                continue
            ms = standard(s)
            full = int(
                any(
                    ms.startswith("الذيله" + core + st)
                    for st in [
                        "السمواتوالارضومابينهما",
                        "فيالسمواتوالارضومابينهما",
                        "فيالسمواتومافيالارضومابينهما",
                        "فيالسمواتوفيالارضومابينهما",
                        "السمواتوالارضمابينهما",
                        "فيالسمواتالارضمابينهما",
                        "فيالسمواتمافيالارضمابينهما",
                    ]
                )
            )
            rows["phrase"].append(
                (
                    panel(x),
                    x.key,
                    x.loc(i),
                    BASE[w[i]],
                    rec,
                    int(s[:3] == target),
                    full,
                    int(close),
                    linked,
                    int((BASE[w[i]], rec) in ((4, "K"), (5, "W"))),
                )
            )
    if x.key.startswith("BH") or panel(x) == "BRL":
        for q, (i, j) in enumerate(zip(ev, ev[1:])):
            if j - i > 40 or BASE[w[i]] == BASE[w[j]] or adjacent(w, i, j):
                continue
            pre = int(q > 0 and BASE[w[ev[q - 1]]] != BASE[w[i]] and adjacent(w, ev[q - 1], i))
            nxt = int(
                q + 2 < len(ev) and BASE[w[ev[q + 2]]] != BASE[w[j]] and adjacent(w, j, ev[q + 2])
            )
            rows["links"].append(
                (
                    panel(x),
                    x.key,
                    x.loc(i),
                    x.loc(j),
                    str(BASE[w[i]]) + str(BASE[w[j]]),
                    j - i,
                    pre,
                    nxt,
                    int(x.at[i][0] != x.at[j][0]),
                    " ".join(w[max(0, i - 3) : i + 4]),
                    " ".join(w[j - 3 : j + 4]),
                )
            )
    for s, pos in contiguous(events(w)["praise"]):
        if pos[-1] - pos[0] < 300 and x.key != "BB00003":
            rows["five"].append((panel(x), x.key, x.refs(pos), s, pos[-1] - pos[0] + 1))


def test(x):
    pos = {x.loc(i): i for i in range(len(x.w))}
    data = []
    for r in csv.DictReader((HERE / "last-two.csv").open(encoding="utf8")):
        i, j = [pos[r[p]] for p in ("p1", "p2")]
        k = next(
            (b for b in range(j + 1, min(len(x.w), j + 31)) if BASE.get(x.w[b]) in (4, 5)), j + 31
        )
        spans = [x.w[i + 1 : min(j, i + 31)], x.w[j + 1 : k]]

        def more(z):
            z = [a.replace("المهمين", "المهيمن") for a in reduced(z)]
            return find(z[:6])[0] or "-", find(z)[2] or "-"

        (a, c), (b, d) = map(more, spans)
        old = "".join(r[p] for p in ("names1", "names2"))
        r2 = {"KW": "45", "WK": "54"}.get(a + b, "")
        data.append(
            (
                r["unit"],
                r["split"],
                int(r["block"]),
                r["order"],
                r["predicted"],
                r2,
                a + b,
                old,
                c + d,
                int(c + d in ("12", "21")),
            )
        )
    stats = {}
    for split in ("held", "all"):
        s = [r for r in data if split == "all" or r[1] == split]
        stats[split] = dict(
            repeated=evaluate([(r[2], int(r[3] == "54"), int(r[4] == "54")) for r in s if r[4]]),
            relaxed=evaluate([(r[2], int(r[3] == "54"), int(r[5] == "54")) for r in s if r[5]]),
            names=evaluate([(r[2], int(r[3] == "54"), r[-1]) for r in s]),
        )
    write(
        "relaxed-closes.csv",
        "unit split block order predicted alternate objects names relaxed_names both",
        data,
    )
    return stats


def main(*args):
    rows = defaultdict(list)
    for x in inputs(args):
        if x.key == "BB00003":
            checks = test(x)
        external(x, rows)
    for k, f, h in [
        ("phrase", "dominion.csv", "panel work start marker noun literal longer near linked right"),
        ("links", "overlaps.csv", "panel work start next order gap prior post crossed before after"),
        ("five", "five-controls.csv", "panel work positions order span"),
    ]:
        write(f, h, rows[k])
    stats = {}
    for a in sorted({r[0] for r in rows["phrase"]}):
        rr = [r for r in rows["phrase"] if r[0] == a]
        stats[a] = {}
        for name, subset in (
            ("exact", [r for r in rr if r[5]]),
            ("standalone", [r for r in rr if r[5] and not r[7]]),
            ("all", rr),
        ):
            stats[a][name] = dict(
                n=len(subset),
                counts=Counter(str(r[3]) + r[4] for r in subset),
                works=Counter(s for s, t in {(str(r[3]) + r[4], r[1]) for r in subset}),
            )
    group = {}
    for a in ("BH", "BRL"):
        for order in ("45", "54"):
            s = [r for r in rows["links"] if r[0] == a and r[4] == order]
            group[a + order] = dict(
                n=len(s),
                both=sum(r[6] * r[7] for r in s),
                cross=sum(r[8] for r in s),
                either=sum(int(bool(r[6] or r[7])) for r in s),
                combined=sum(int(bool(r[6] and r[7] or r[8])) for r in s),
            )
    dump("dominion.json", dict(recheck=checks, statistics=stats, overlaps=group))


if __name__ == "__main__":
    main(*sys.argv[1:])
