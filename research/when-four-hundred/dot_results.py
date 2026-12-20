"""Score letter points, abjad differences, and whole words separately."""

from math import comb
from collections import defaultdict, Counter
from dots import points, groups, first, RULES
from measure import A, T, number
from score import sign_tail, association


def answer(row, x):
    delta = number(row["a"], x)
    actual = points(x, row["rule"])
    sign = row["sign"]
    signed = bool(sign) and delta == (400 if sign == "+" else -400)
    return {k: row[k] for k in ("id", "at", "rule", "kind")} | dict(
        actual=x,
        points=actual if actual is not None else "",
        delta=delta,
        count_hit=int(row["expect"] == actual),
        signed=int(signed),
        exact=int(row["word"] == x),
        observed="+" if x == T else "-" if x == A else "",
        sum7=actual + row["dots"] if actual is not None and row["dots"] != "" else "",
    )


def tally(rows, hit, field, cands):
    result = dict(
        n=len(rows), works=len({r["id"] for r in rows}), hits=sum(r[hit] for r in rows)
    )
    for cmp, f in cands.items():
        pairs = Counter((r[hit], int(r[field] == f(r))) for r in rows)
        a, b = pairs[1, 0], pairs[0, 1]
        result[cmp] = dict(right=b + pairs[1, 1], win=a, loss=b, p=sign_tail(a, b))
    return result


def binary(rows):
    sub = [r for r in rows if r["sign"]]
    out = {
        "opportunities": len(rows),
        "works": len({r["id"] for r in rows}),
        "all": len(sub),
    }
    a = list(first(sub))
    out["choice"] = tally(
        a,
        "exact",
        "actual",
        dict(short=lambda r: A, long=lambda r: T, simple=lambda r: r["baseline"]),
    )
    out["margins"] = association(a)
    out["nearby"] = {}
    for v in range(15, 24):
        c = list(first([r for r in rows if r["dots"] in (v - 6, v - 4)]))
        out["nearby"][v] = dict(right=sum(r["sum7"] == v for r in c), n=len(c))
    return out


def open_score(rows):
    def s(cases):
        return dict(
            points=tally(
                cases,
                "count_hit",
                "points",
                dict(
                    four=lambda r: 4,
                    six=lambda r: 6,
                    repeat=lambda r: r["start_dots"],
                    bb=lambda r: r["base_dots"],
                ),
            ),
            words=tally(
                cases,
                "exact",
                "actual",
                dict(
                    repeat=lambda r: r["a"],
                    bb=lambda r: r["baseline"],
                    opposite=lambda r: r["against"],
                ),
            ),
            sign=sum(r["signed"] for r in cases),
            opposite=sum(
                r["delta"] == (-400 if r["sign"] == "+" else 400) for r in cases
            ),
            missing_value=sum(r["delta"] == "" for r in cases),
            unreadable=sum(r["points"] == "" for r in cases),
            successes=len({r["masked"] for r in cases if r["exact"]}),
        )

    out = {"all": s(rows), "first": s(list(first(rows)))}
    for sign in "+-":
        out[sign] = s(list(first([r for r in rows if r["sign"] == sign])))
    return out


def perm(rows, keys):
    """Within each retained stratum the conditional count is hypergeometric."""
    buckets = defaultdict(list)
    for r in first(rows, keys):
        buckets[r["a"], r["x"], r["length"]].append(r)
    poly = [1]
    vary = hit = base = sites = trials = 0
    for sub in buckets.values():
        n = len(sub)
        a = sum(r["center"] == 5 for r in sub)
        b = sum(r["count_hit"] for r in sub)
        t = sum(r["count_hit"] for r in sub if r["center"] == 5)
        hit += t
        base += b
        trials += n
        sites += a
        vary += int(0 < a < n and 0 < b < n)
        # Incrementally shift degenerate masses as well.
        mult = [comb(a, i) * comb(n - a, b - i) for i in range(min(a, b) + 1)]
        nxt = [0] * (len(poly) + len(mult) - 1)
        for i, h in enumerate(mult):
            if h:
                for j, p in enumerate(poly):
                    nxt[i + j] += h * p
        poly = nxt
    return dict(
        n=trials,
        middle=sites,
        hits=hit,
        other=trials - sites,
        other_hits=base - hit,
        strata=len(buckets),
        variable=vary,
        tail=sum(poly[hit:]) / sum(poly),
    )


def score(table, answers):
    rt = [answer(r, answers[r["id"], r["at"]]) for r in table]
    merged = [r | s for r, s in zip(table, rt, strict=True)]
    out = {}
    for rule in RULES:
        for label, sub in groups([r for r in merged if r["rule"] == rule]):
            result = {}
            for name, check in [
                ("all", lambda r: True),
                ("known_nouns", lambda r: r["familiar"]),
                ("new_nouns", lambda r: not r["familiar"]),
                ("wisdom", lambda r: r["wisdom"]),
            ]:
                z = [r for r in sub if check(r)]
                y = [r for r in z if r["kind"] == "binary"]
                q = [r for r in z if r["kind"] == "open"]
                h = [r for r in q if r["center"] == 5]
                rest = [r for r in q if r["center"] != 5]
                result[name] = dict(
                    binary=binary(y),
                    joined=binary([r for r in y if r["conj"]]),
                    five=open_score(h),
                    seven=open_score([r for r in h if r["front"] == 4]),
                    others=dict(n=len(rest), hits=sum(r["count_hit"] for r in rest)),
                )
                if label == "base":
                    result[name]["strata"] = perm(q, ("a", "x", "length"))
                    result[name]["per_work"] = perm(q, ())
            out[rule + "." + label] = result
    return out, rt
