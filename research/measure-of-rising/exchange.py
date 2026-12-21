"""Test exchanges of two images keeping their following words fixed."""

from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import sys

from values import HEADS, TERMS, TABLE, abjad, eight, c, forms
from prayers import FAMILY
from sky import head

EXPOSED = {(r["pin"], int(r["p"]), int(r["i"]), int(r["j"])) for r in eight()}
OLD_HEADS = {tuple(sorted(t)) for t in HEADS}
MODES = ["primary", "raw", "earlier", "third"]
BA = TABLE["ب"]


def parse(w, mode):
    if mode == "raw":
        return w
    if mode == "earlier":
        return head(w)
    if w[0] in "وف" and len(w) > 3:
        return w[1:]
    return w


def positions(tokens):
    # A slot starts at a potential head, immediately before a matching suffix.
    previous = defaultdict(list)
    for j, y in enumerate(tokens[1:]):
        if len(y) < 5 or not y.endswith(("يتك", "يته")):
            continue
        if len(tokens[j]) < 3 or not set(y + tokens[j]) <= TABLE.keys():
            continue
        for i in reversed(previous[y[-1]]):
            if j - i > 19:
                break
            if j - i >= 2 and tokens[i + 1] != y:
                yield i, j
        previous[y[-1]].append(j)


def collect(base):
    pops = Counter()
    rows = {m: [] for m in MODES}
    for pin, _, raw in c.inv.records(base):
        if FAMILY[pin] != pin:
            continue
        pops[pin[:2]] += 1
        for p, para in enumerate(c.inv.paragraphs(raw), 1):
            tokens = c.inv.normalize(para).split()
            display = None
            for i, j in positions(tokens):
                if display is None:
                    display = forms(para)
                x, y = tokens[i + 1], tokens[j + 1]
                vx, vy = abjad(x), abjad(y)
                old = int((pin, p, i + 1, j + 1) in EXPOSED)
                for mode in ["third"] if x.endswith("ه") else MODES[:3]:
                    a, b = parse(tokens[i], mode), parse(tokens[j], mode)
                    if a == b:
                        continue
                    gap = abs(abjad(a) - abjad(b))
                    rows[mode].append(
                        dict(
                            pin=pin,
                            p=p,
                            i=i + 1,
                            j=j + 1,
                            exposed=old,
                            known_heads=int(tuple(sorted((a, b))) in OLD_HEADS),
                            left=display[i],
                            first=display[i + 1],
                            right=display[j],
                            second=display[j + 1],
                            a=a,
                            x=x,
                            b=b,
                            y=y,
                            gap=gap,
                            vx=vx,
                            vy=vy,
                            pref_x=int(gap == vx + BA),
                            pref_y=int(gap == vy + BA),
                            bare_x=int(gap == vx),
                            bare_y=int(gap == vy),
                            litany_x=int("ب" + x in TERMS),
                            litany_y=int("ب" + y in TERMS),
                        )
                    )
    return pops, rows


def by_position(r):
    return r["pin"], r["p"], r["i"], r["j"]


def group(r):
    return tuple(sorted([r["a"], r["b"]]) + sorted([r["x"], r["y"]]))


def exchanges(rows):
    buckets = defaultdict(list)
    for r in rows:
        buckets[group(r)].append(r)
    for k in sorted(buckets):
        for s, t in combinations(buckets[k], 2):
            if s["pin"] == t["pin"]:
                continue
            h = s["a"] != t["a"]
            attr = s["x"] != t["x"]
            if not h and not attr:
                continue
            change = ("both" if attr else "heads") if h else "attributes"
            who = s["pin"][:2] if s["pin"][:2] == t["pin"][:2] else "cross"
            yield dict(
                scope=who,
                swap=change,
                words=" ".join(k),
                includes_example=max(s["exposed"], t["exposed"]),
                known_heads=s["known_heads"],
                one=".".join(map(str, by_position(s))),
                two=".".join(map(str, by_position(t))),
                gap=s["gap"],
                x=s["x"],
                y=s["y"],
                **{
                    field: s[field] * t[field]
                    for field in ("pref_x", "pref_y", "bare_x", "bare_y")
                },
            )


TESTS = ("pref_x", "pref_y", "bare_x", "bare_y")


def controls(rows):
    """Count each ordered pair of rows from distinct works exactly once per direction."""
    by_work = defaultdict(list)
    for r in rows:
        by_work[r["pin"]].append(r)
    previous_gaps, previous_x = Counter(), Counter()
    n, pairs, with_ba, without = 0, 0, 0, 0
    for work in by_work.values():
        for r in work:
            g, w = r["gap"], r["vx"]
            pairs += 2 * n
            with_ba += previous_x[g - BA] + previous_gaps[w + BA]
            without += previous_x[g] + previous_gaps[w]
        n += len(work)
        previous_gaps.update(r["gap"] for r in work)
        previous_x.update(r["vx"] for r in work)
    return dict(
        works=len(by_work),
        rows=n,
        opportunities=pairs,
        control_pref_x=with_ba,
        control_bare_x=without,
        **{field: sum(r[field] for r in rows) for field in TESTS},
    )


def main(base, out):
    out.mkdir(exist_ok=True, parents=True)
    pop, tables = collect(base)
    pairs = []
    hits = []
    totals = []
    counts = []
    for mode, rows in tables.items():
        rows.sort(key=by_position)
        c.write(out / (mode + ".csv"), rows)
        hits.extend(dict(mode=mode, **r) for r in rows if any(r[k] for k in TESTS))
        rec = list(exchanges(rows))
        pairs.extend(dict(mode=mode, **r) for r in rec)
        for remove in (0, 1):
            for who in ("BB", "BH"):
                sub = [
                    r
                    for r in rows
                    if r["pin"].startswith(who) and not (remove and r["exposed"])
                ]
                totals.append(
                    dict(mode=mode, omit_eight=remove, scope=who, **controls(sub))
                )
            for who, swap, other in product(
                ("BB", "BH", "cross"), ("heads", "attributes", "both"), (0, 1)
            ):
                sub = [
                    r
                    for r in rec
                    if r["scope"] == who
                    and r["swap"] == swap
                    and not (remove and r["includes_example"])
                    and not (other and r["known_heads"])
                ]
                counts.append(
                    dict(
                        mode=mode,
                        omit_eight=remove,
                        scope=who,
                        swap=swap,
                        other_heads=other,
                        groups=len({r["words"] for r in sub}),
                        pairs=len(sub),
                        **{
                            field: len({r["words"] for r in sub if r[field]})
                            for field in TESTS
                        },
                    )
                )
    c.write(out / "exchanges.csv", pairs)
    c.write(out / "matches.csv", hits)
    c.write(out / "groups.csv", counts)
    c.write(out / "counts.csv", totals)
    return pop, totals, counts


if __name__ == "__main__":
    pop, totals, counts = main(*map(Path, sys.argv[1:]))
    print(pop)
    for r in totals[:4]:
        print(r)
