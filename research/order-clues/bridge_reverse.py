"""A scoped prediction after observing a reversal. All possible target words count."""

from pathlib import Path
from collections import Counter
import json
import sys
from bridge import LEX, KNOWN, records, write, load
from bridge_scores import sign

MOTIVE = {"BH00102", "BH01124", "BH03636"}
LEAD = ("المقتدر", "العزيز")


def cases(text, frm, to, general):
    for k, w in sorted(text.items()):
        if k in MOTIVE:
            continue
        first = {}
        for i, word in enumerate(w):
            if word != frm:
                continue
            if general:
                j = i + 1
                while j < len(w) and w[j] in LEX:
                    j += 1
                if j - i < 3 or w[j - 1] not in KNOWN or w[i + 1 : j - 1] == LEAD:
                    continue
                lead = w[i + 1 : j - 1]
            else:
                if w[i + 1 : i + 3] != LEAD or i + 3 >= len(w) or w[i + 3] not in KNOWN:
                    continue
                lead = LEAD
            first.setdefault(lead, i)
        for lead, i in sorted(first.items(), key=lambda pair: pair[1]):
            r = len(lead) + 1
            for j in range(i + r + 1, len(w) - r):
                if w[j] != to or w[j + 1 : j + r] != lead:
                    continue
                src = w[i + r]
                actual = w[j + r]
                other = next(iter(KNOWN - {src}))
                yield dict(
                    pin=k,
                    source=i + r + 1,
                    target=j + r + 1,
                    lead=lead,
                    seen=src,
                    predicted=other,
                    actual=actual,
                )
                break
            else:
                continue
            break


def measure(rows):
    wins = sum(r["actual"] == r["predicted"] for r in rows)
    losses = sum(r["actual"] == r["seen"] for r in rows)
    return dict(
        n=len(rows),
        switch=wins,
        stay=losses,
        neither=len(rows) - wins - losses,
        p=sign(wins, losses),
    )


def main(path, out):
    text = records(path)
    order = json.loads((out / "bridge-order.json").read_text())
    drop = {k for z in order.values() for x, y, *_ in z["top"] for k in (x, y)}
    assert MOTIVE <= drop
    seven = {
        k: {w[i : i + 7] for i in range(len(w) - 6)}
        for k, w in text.items()
        if k in drop
    }
    report = dict(omit=sorted(drop), overlap={}, cases={})
    for mode, z in order.items():
        data = load(out / ("bridge-order-" + mode + ".json.gz"))
        matches = []
        for k, m, edges, n, c, path in data:
            if n != z["counts"]["maximum"]:
                continue
            matches.append(
                [k, m, len(seven[k] & seven[m]), len(seven[k]), len(seven[m]), c]
            )
        report["overlap"][mode] = matches
    for mode, x, y in [
        ("plain", "هو", "انت"),
        ("emphatic", "لهو", "لانت"),
        ("other", "هو", "انت"),
    ]:
        for a, b in [(x, y), (y, x)]:
            label = mode + " " + a + " " + b
            rows = list(cases(text, a, b, mode == "other"))
            assert len({r["pin"] for r in rows}) == len(rows)
            before = measure(rows)
            after = measure([r for r in rows if r["pin"] not in drop])
            print(label, before, after, Counter(r["actual"] for r in rows))
            report["cases"][label] = dict(omit_three=before, omit_all=after, calls=rows)
    write(report, out / "bridge-reversal.json")


if __name__ == "__main__":
    w = "هو المقتدر العزيز العلام انت المقتدر العزيز اخر انت المقتدر العزيز المنان"
    assert (
        list(cases({"X": tuple(w.split())}, "هو", "انت", False))[0]["actual"] == "اخر"
    )
    main(sys.argv[1], Path(sys.argv[2]))
