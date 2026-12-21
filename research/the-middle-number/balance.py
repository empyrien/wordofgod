"""Compare the difference between two verbs with the average of their complements."""

from pathlib import Path
from collections import defaultdict, Counter
import sys

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "measure-of-rising"
sys.path.insert(0, str(PREV))
from exchange import c, TABLE, abjad, parse, FAMILY, forms, by_position  # noqa: E402

EXAMPLE = "BH03676"
VERBS = {"يخضع", "يخشع"}
COMPS = {"لالوهيتك", "لازليتك", "الوهيتك", "ازليتك"}


def one(a, b):
    return len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1


def mark(k, p, i, j, a, x, b, y):
    vx = abjad(x)
    vy = abjad(y)
    gap = abs(abjad(a) - abjad(b))
    return dict(
        pin=k,
        p=p,
        i=i,
        j=j,
        a=a,
        x=x,
        b=b,
        y=y,
        gap=gap,
        vx=vx,
        vy=vy,
        delta=vx + vy - 2 * gap,
        equal=int(vx == vy),
        mean=int(vx + vy == 2 * gap and vx != vy),
        ordered=int((vx - gap, vy - gap) == (2, -2)),
        reverse=int((vx - gap, vy - gap) == (-2, 2)),
        one=int(one(a, b)),
        lam=int(x[0] == y[0] == "ل"),
    )


def stored(mode):
    for r in c.read(PREV / (mode + ".csv")):
        s = mark(
            r["pin"],
            int(r["p"]),
            int(r["i"]),
            int(r["j"]),
            r["a"],
            r["x"],
            r["b"],
            r["y"],
        )
        assert all(int(r[k]) == s[k] for k in ("gap", "vx", "vy"))
        yield s


def prospect(w):
    for i, x in enumerate(w[1:]):
        if x[0] not in "لب" or x[-1] != "ك" or len(x) < 4:
            continue
        a = parse(w[i], "primary")
        if len(a) >= 3 and a[0] in "يتان" and set(a + x) <= TABLE.keys():
            yield i, a, x


def extend(base, blocked):
    panels = {"lam": [], "ba": []}
    concord = []
    pairs = []
    for k, _, raw in c.inv.records(base):
        if FAMILY[k] != k:
            continue
        for p, s in enumerate(c.inv.paragraphs(raw), 1):
            w = c.inv.normalize(s).split()
            previous = defaultdict(list)
            if k != EXAMPLE:
                for j, b, y in prospect(w):
                    key = (b[0], len(b), y[0])
                    for i, a, x in reversed(previous[key]):
                        if j - i > 19:
                            break
                        if (
                            j - i >= 2
                            and one(a, b)
                            and x != y
                            and (k, p, i + 1, j + 1) not in blocked
                        ):
                            panels["lam" if x[0] == "ل" else "ba"].append(
                                mark(k, p, i + 1, j + 1, a, x, b, y)
                            )
                    previous[key].append((j, b, y))
            # Exact four forms with and without attached preposition. Conjunctions
            # may attach to verbs. Retain the surface spelling for every occurrence.
            terms = []
            for i, word in enumerate(w):
                if word in COMPS:
                    terms.append((i, word, "complement"))
                if word[-3:] in ("خضع", "خشع"):
                    a = parse(word, "primary")
                    if a in VERBS:
                        terms.append((i, a, "verb"))
            if not terms:
                continue
            surface = forms(s)
            for i, term, kind in terms:
                concord.append(
                    dict(
                        pin=k,
                        p=p,
                        i=i + 1,
                        kind=kind,
                        word=term,
                        surface=surface[i],
                        following=surface[i + 1] if i + 1 < len(w) else "",
                    )
                )
                for j, other, code in terms:
                    if j > i and code == kind and term != other:
                        pairs.append(
                            dict(
                                pin=k,
                                p=p,
                                i=i + 1,
                                j=j + 1,
                                kind=kind,
                                within=int(2 <= j - i <= 19),
                                first=term,
                                second=other,
                                next1=surface[i + 1],
                                next2=surface[j + 1] if j + 1 < len(w) else "",
                            )
                        )
    return panels, concord, pairs


def controls(rows):
    # A row is compared with every row from all other works in both directions.
    sources = Counter()
    sums = Counter()
    by = defaultdict(Counter)
    for r in rows:
        k = r["pin"]
        sources[k] += 1
        if r["vx"] == r["vy"]:
            continue
        for key in [("m", r["vx"] + r["vy"]), ("v", r["vx"], r["vy"])]:
            sums[key] += 1
            by[k][key] += 1
    mcount = ocount = rcount = 0
    for r in rows:
        k, g = r["pin"], r["gap"]

        def n(key):
            return sums[key] - by[k][key]

        mcount += n(("m", 2 * g))
        ocount += n(("v", g + 2, g - 2))
        rcount += n(("v", g - 2, g + 2))
    return dict(
        rows=len(rows),
        works=len(sources),
        mean=sum(r["mean"] for r in rows),
        ordered=sum(r["ordered"] for r in rows),
        reverse=sum(r["reverse"] for r in rows),
        coincident=sum(r["delta"] == 0 and r["equal"] for r in rows),
        near=sum(0 < abs(r["delta"]) <= 4 for r in rows),
        opportunities=len(rows) ** 2 - sum(n * n for n in sources.values()),
        control_mean=mcount,
        control_ordered=ocount,
        control_reverse=rcount,
    )


def repeats(rows):
    sets = defaultdict(list)
    for r in rows:
        key = " ".join(sorted(r[k] for k in ("a", "x", "b", "y")))
        sets[key].append(r)
    return [
        dict(
            words=key,
            works=len({r["pin"] for r in bucket}),
            rows=len(bucket),
            hits=sum(r["mean"] for r in bucket),
            coordinates=" ".join(".".join(map(str, by_position(r))) for r in bucket),
        )
        for key, bucket in sorted(sets.items())
        if len({r["pin"] for r in bucket}) >= 2
    ]


def main(base, out):
    out.mkdir(exist_ok=True, parents=True)
    panels = {m: list(stored(m)) for m in ["primary", "raw", "earlier", "third"]}
    wide, concord, pairs = extend(base, set(map(by_position, panels["primary"])))
    panels.update(wide)
    c.write(
        out / "occurrences.csv",
        sorted(concord, key=lambda r: (r["pin"], r["p"], r["i"])),
    )
    c.write(out / "together.csv", sorted(pairs, key=by_position))
    near = []
    stats = []
    shared = []
    extra = []
    for mode, rows in panels.items():
        rows.sort(key=by_position)
        if mode in wide:
            extra.extend(dict(panel=mode, **r) for r in rows)
        near.extend(dict(panel=mode, **r) for r in rows if abs(r["delta"]) <= 4)
        shared.extend(dict(panel=mode, **r) for r in repeats(rows))
        for code in ("BB", "BH"):
            pool = [r for r in rows if r["pin"].startswith(code)]
            for exclude in [0, 1] if code == "BH" and mode not in wide else [0]:
                for label in (
                    ("all", "one", "one_lam") if mode not in wide else ("all",)
                ):
                    sub = [
                        r
                        for r in pool
                        if (not exclude or r["pin"] != EXAMPLE)
                        and (label == "all" or r["one"])
                        and (label != "one_lam" or r["lam"])
                    ]
                    stats.append(
                        dict(
                            panel=mode,
                            author=code,
                            omit_example=int(exclude or mode in wide),
                            subset=label,
                            **controls(sub),
                        )
                    )
    c.write(out / "wider.csv", extra)
    c.write(out / "near.csv", near)
    c.write(out / "summary.csv", stats)
    c.write(out / "repeated.csv", shared)
    return stats, near, concord, pairs


if __name__ == "__main__":
    summary, hits, concord, pairs = main(*map(Path, sys.argv[1:]))
    print(len(summary), len(hits), len(concord), len(pairs))
