"""Count each paired passage once. Descriptive conditional sign tails.

Neither the five puzzles nor the two widths are independent samples.
See intrusion.md for the scope of the exchangeability assumption.
"""

from collections import Counter
from math import comb
from read_screen import load
from pathlib import Path
from number_lookup import write
import sys


def wins(entries, method):
    score = 0
    for a in entries:
        eligible = a["eligible"] if method == "centered" else [True] * 5
        data = a["scores"] if method == "centered" else a["raw_scores"]
        running = {h + 2: s for h, (ok, s) in enumerate(zip(eligible, data)) if ok}
        winners = sorted(i for i in running if running[i] == max(running.values()))
        assert winners == a[method]["winners"]
        score += winners == [a["position"]]
    return score


def compare(rows):
    d = Counter(x["difference"] for x in rows)
    w = sum(d[t] for t in d if t > 0)
    l = sum(d[t] for t in d if t < 0)
    n = w + l
    num = min(2**n, 2 * sum(comb(n, i) for i in range(min(w, l) + 1)))
    return dict(
        n=len(rows),
        wins=w,
        ties=d[0],
        losses=l,
        ordinary=sum(x["ordinary"] for x in rows),
        exchanged=sum(x["exchanged"] for x in rows),
        difference_histogram=dict(sorted(d.items())),
        sign_two_sided=num / (2**n) if n else None,
        sign_numerator=num,
        sign_denominator=2**n,
    )


def run():
    data = load(Path(__file__).with_name("intrusion-challenge.json"))
    assert len({row["host"] for row in data["cases"]}) == len(data["cases"]) == 48
    out = {}
    for width in ("1", "2"):
        out[width] = {}
        for method in ("centered", "raw"):
            rows = []
            for row in data["cases"]:
                rule = row["rules"][width]
                if not rule["anchor_available"]:
                    continue
                a, b = (
                    wins(rule["orders"][u]["positions"], method)
                    for u in ("ordinary", "exchanged")
                )
                rows.append(
                    dict(
                        id=row["id"],
                        host=row["host"],
                        language=row["language"],
                        origin="source" if row["kind"] == "source" else "composed",
                        ordinary=a,
                        exchanged=b,
                        difference=a - b,
                    )
                )
            q = compare(rows)
            for label in ("ordinary", "exchanged"):
                assert (
                    q[label]
                    == data["summary"][width][label]["placeable"][method]["all_positions"][
                        "unique"
                    ]
                )
            out[width][method] = dict(
                total=q,
                by_stratum={
                    k: compare([a for a in rows if a[f] == k])
                    for f in ("language", "origin")
                    for k in sorted({a[f] for a in rows})
                },
                cases=rows,
            )
    return out


if __name__ == "__main__":
    write(run(), sys.argv[1])
