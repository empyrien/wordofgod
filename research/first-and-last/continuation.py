"""How far can we carry the rest of a four-pair parallel?"""

from collections import Counter
from pathlib import Path
import sys
from pairs import c, FAMILY, expand, forms

STARTS = [
    "ظهورات قيوميتك و بطونات قدوسيتك".split(),
    "ظهورات قيوميتك وبطونات قدوسيتك".split(),
]
PIVOT = expand("قدوسيتك", False)
KNOWN = ("BB00055", 31, 10)
FORECAST = ("BB00005", 282, 70)
FIRST = "و سؤونات سبوحيتك و علامات بدوحيتك".split()
FURTHER = "ليس لهم رجاء الا انت و لا دعاء الا انت".split()


def aligned(words, at):
    # Only the three preannounced conjunction slots can consume a prefix.
    # A wrong word consumes one position. Never skip a missing word by hand.
    index = at
    pending = ""
    values = []
    tokens = []
    for expected in FIRST + FURTHER:
        if pending:
            values.append(pending)
            tokens.append(index)
            pending = ""
        elif index == len(words):
            values.append("")
            tokens.append(None)
        else:
            w = words[index]
            index += 1
            if expected == "و" and w.startswith("و") and len(w) > 1:
                pending = w[1:]
                w = "و"
            values.append(w)
            tokens.append(index)
    return values, tokens


def compare(actual, pattern):
    same = [a == b for a, b in zip(actual, pattern, strict=True)]
    return sum(same), (same.index(False) if False in same else len(same))


def count(pin, p, words, original):
    for n, word in enumerate(words, 1):
        if word not in PIVOT:
            continue
        start = next(
            (
                n - len(seq) + 1
                for seq in STARTS
                if n >= len(seq) and words[n - len(seq) : n] == seq
            ),
            0,
        )
        actual, tokens = aligned(words, n)
        a = actual[: len(FIRST)]
        b = actual[len(FIRST) :]
        first, run = compare(a, FIRST)
        second, second_run = compare(b, FURTHER)
        alt, alt_run = compare(a, ["و", "شؤونات", *FIRST[2:]])
        names = sum(a[i] == FIRST[i] for i in (2, 5))
        c0 = int(a[0] == "و") + int(a[3] == "و")
        label = (
            "source"
            if (pin, p, n) == KNOWN
            else "target"
            if (pin, p, n) == FORECAST
            else "other"
        )
        row = dict(
            pin=pin,
            p=p,
            position=n,
            case=label,
            begin=start,
            full_s=int(first == 6),
            full_either=int(max(first, alt) == 6),
            prefix_s=run,
            prefix_either=max(run, alt_run),
            content_s=first - c0,
            content_either=max(first, alt) - c0,
            names=names,
            conjunctions=c0,
            further_hits=second,
            further_prefix=second_run,
            slots=" ".join(str(k or "-") for k in tokens),
        )
        focus = None
        if start or names == 2 or max(first, alt) == 6:
            raw = forms(original)
            last = max(t or n for t in tokens)
            focus = dict(
                **row,
                opening=" ".join(raw[(start - 1 if start else n - 1) : n]),
                rest=" ".join(raw[n:last]),
                expected_slots=FIRST + FURTHER,
                matched_slots=actual,
            )
        yield row, focus


def main(base, out):
    out.mkdir(parents=True, exist_ok=True)
    details = []
    pool = []
    for pin, meta, raw in c.inv.records(base):
        if FAMILY[pin] != pin:
            continue
        for p, s in enumerate(c.inv.paragraphs(raw), 1):
            w = c.inv.normalize(s).split()
            for row, focus in count(pin, p, w, s):
                pool.append(row)
                if focus:
                    details.append(focus)

    def by(r):
        return r["pin"], r["p"], r["position"]

    details.sort(key=by)
    pool.sort(key=by)
    assert {r["case"] for r in details if r["begin"]} >= {"source", "target"}
    assert (
        next(r for r in details if r["case"] == "source")["matched_slots"]
        == FIRST + FURTHER
    )
    totals = {}
    for auth in ("BB", "BH"):
        sub = [r for r in pool if r["pin"][:2] == auth and r["case"] != "source"]
        totals[auth] = dict(
            pivots=len(sub),
            works=len({r["pin"] for r in sub}),
            openings=sum(bool(r["begin"]) for r in sub),
            complete=sum(r["full_s"] for r in sub),
            allowed=sum(r["full_either"] for r in sub),
            names=Counter(r["names"] for r in sub),
            long=sum(r["full_either"] and r["further_hits"] == 10 for r in sub),
        )
    c.write(out / "follow.csv", pool)
    c.save(out / "follow.json", dict(totals=totals, details=details))
    return totals, details


if __name__ == "__main__":
    total, details = main(*map(Path, sys.argv[1:]))
    print(total)
    for r in details:
        print(
            r["pin"],
            r["p"],
            r["case"],
            r["prefix_s"],
            r["content_either"],
            r["names"],
            r["rest"],
        )
