"""Compare the figures, abjad values and row-end totals as separate readings."""

from collections import defaultdict
import json
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "land-and-lord"))
from turns import c, normalized, save  # noqa: E402
from passages import value  # noqa: E402


def choices(d, limit):
    products = [
        d * sum(10**i for i in range(4) if mask & (1 << i)) for mask in range(1, 16)
    ]
    return tuple(sorted((v for v in products if v <= limit), reverse=True))


def figures(seq):
    return sum(int(i) for n in seq for i in str(n))


def count(seq, d, word):
    digits = "".join(map(str, seq))
    return dict(
        sum_integers=sum(seq),
        places=len(digits),
        nonzero=len(digits) - digits.count("0"),
        figure_sum=figures(seq),
        digital_root=(figures(seq) - 1) % 9 + 1,
        twelve_d=12 * d,
        abjad=value(word),
    )


def ordered(seq):
    return all(x >= y for x, y in pairwise(seq))


def edit(seq, allowed):
    for i in range(len(seq) + 1):
        before, rest = seq[:i], seq[i:]
        for t in allowed:
            yield "insert", i + 1, "", t, before + (t,) + rest
        if rest:
            yield "remove", i + 1, rest[0], "", before + rest[1:]
            for t in allowed:
                if t != rest[0]:
                    yield "replace", i + 1, rest[0], t, before + (t,) + rest[1:]


def seqtxt(seq):
    return " ".join(map(str, seq))


def repairs(d, seq, allowed, goal):
    for op, at, old, new, after in edit(seq, allowed):
        if figures(after) != goal:
            continue
        yield dict(
            d=d,
            operation=op,
            at=at,
            old=old,
            new=new,
            result=seqtxt(after),
            distinct=int(len(after) == len(set(after))),
            ordered=int(ordered(after)),
            complete=int(after == allowed),
        )


def numbered(p):
    words = normalized(p).split()
    a = [int(w) for w in words if w.isdecimal()]
    return tuple(a[:-1]), words[-2], a[-1]


def run(base, out):
    claims = {}
    data = {}
    for prefix, ids in (("BB", ("BB00005", "BB00047")), ("BH", ("BH00132",))):
        for k, _, raw in c.inv.records(base, prefix):
            if k in ids:
                claims[k] = sha256(raw).hexdigest()
                data[k] = {i: p for i, p in enumerate(c.inv.paragraphs(raw), 1)}
    ps = data["BB00005"]
    limit = value("المستغيث")
    rows, options, totals = [], [], []
    alphabet = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
    places, word, second = numbered(ps[1427])
    _, firstword, first = numbered(ps[1426])
    assert (
        (len(alphabet), sum(places))
        == (first, second)
        == (value(firstword), value(word))
    )
    assert places == tuple(
        sum(len(str(value(w))) == i for w in alphabet) * i for i in range(1, 5)
    )
    endings = [firstword, word]
    for d in range(1, 10):
        seq, w, printed = numbered(ps[1427 + d])
        endings.append(w)
        allowed = choices(d, limit)
        goal = value(w)
        for mode, arr in [("PI", seq), ("complete", allowed)]:
            rows.append(
                dict(
                    d=d,
                    paragraph=1427 + d,
                    reading=mode,
                    terms=seqtxt(arr),
                    name=w,
                    PI_total=printed,
                    **count(arr, d, w),
                )
            )
        candidates = list(repairs(d, seq, allowed, goal))
        options.extend(candidates)

        def unique(filters):
            return len({x["result"] for x in candidates if all(x[k] for k in filters)})

        structural = {
            z for *_, z in edit(seq, allowed) if ordered(z) and len(z) == len(set(z))
        }
        totals.append(
            dict(
                d=d,
                needed=int(seq != allowed),
                considered=sum(1 for _ in edit(seq, allowed)),
                edit_events=len(candidates),
                lists=unique(()),
                distinct=unique(["distinct"]),
                ordered=unique(["ordered"]),
                both=unique(["ordered", "distinct"]),
                both_no_goal=len(structural),
                both_known_length=sum(len(z) == len(allowed) for z in structural),
                full=unique(["complete"]),
            )
        )
    c.write(out / "calculations.csv", rows)
    c.write(out / "repairs.csv", options)
    c.write(out / "choices.csv", totals)
    openings = normalized(data["BB00047"][23]).split()
    groups = []
    numeric = False
    for token in openings:
        if token.isdecimal():
            if not groups or not numeric:
                groups.append([])
            groups[-1].append(int(token))
        numeric = token.isdecimal()
    evidence = {}
    for k, paras in [("BH00132", range(26, 38)), ("BB00005", range(1437, 1532))]:
        evidence[k] = {
            i: [
                int(t)
                for t in normalized(data[k][i]).split()
                if t.isdecimal() and int(t) in [24, 32, 36, 40, 576, 662]
            ]
            for i in paras
        }
        evidence[k] = {i: a for i, a in evidence[k].items() if a}
    stock = json.loads((HERE.parent / "machine" / "fifth.json").read_text())
    b = [value(w) for w in endings]
    assert stock["base"] == b
    possible = defaultdict(list)
    for row in stock["pi"]:
        i = row["figure"]
        for j, u in enumerate(b):
            cell = dict(
                product=i * u,
                figure=i,
                column=j + 1,
                multiplier=u,
                PI_value="",
                PI_word="",
                abjad="",
            )
            if j < len(row["figures"]):
                cell.update(
                    PI_value=row["figures"][j],
                    PI_word=row["names"][j],
                    abjad=row["values"][j],
                )
            possible[i * u].append(cell)
    grid = [x for n in sorted(possible) for x in possible[n]]
    assert len(grid) == 209
    c.write(out / "products.csv", grid)
    # Recheck every selected label and numeral against the source rather than trusting the older parsing alone.
    for x in possible[sum(b[2:])]:
        fields = normalized(ps[1508 + x["figure"]]).split()
        assert x["PI_word"] in fields and str(x["PI_value"]) in fields
        assert x["abjad"] == value(x["PI_word"])
    report = dict(
        max_ways=max(map(len, possible.values())),
        most_ways=sorted(
            k for k, a in possible.items() if len(a) == max(map(len, possible.values()))
        ),
        source_sha256=claims,
        ceiling=limit,
        alphabet=[len(alphabet), sum(len(str(value(w))) for w in alphabet)],
        writing_zeroes=sum(str(value(w)).count("0") for w in alphabet),
        places=places,
        openings=groups,
        endings=endings,
        word_sum=sum(value(w) for w in endings),
        numbers_in_rest=evidence,
        BH00132_paragraph26=[
            int(w) for w in normalized(data["BH00132"][26]).split() if w.isdecimal()
        ],
    )
    save(out / "crosschecks.json", report)
    return rows, totals, report


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else HERE)
