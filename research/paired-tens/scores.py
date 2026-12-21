"""Count each different pair of forms once. Ranks compare integer numerators."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import sys

from scan import TEN, EAST, EXAMPLE, c


def assignments(s):
    if not s:
        yield ()
        return
    for i in range(1, len(s)):
        for r in assignments(s[1:i] + s[i + 1 :]):
            yield (s[0] + s[i],) + r


ALL = list(assignments(TEN))
GIVEN = [a for a in ALL if EXAMPLE.issubset(a)]
ORIGINAL = set("".join(EXAMPLE))
SMALL = list(assignments("".join(x for x in TEN if x not in ORIGINAL)))
assert len(ALL) == len(set(ALL)) == 945 and len(SMALL) == len(GIVEN) == 15


def analyze(author, scope, group, table):
    buckets = defaultdict(list)
    for r in group:
        buckets[r["local"], tuple(sorted((r["word"], r["other"])))].append(r)
    freq = {"1": Counter(), "0": Counter()}
    summary = {}
    for (band, _), hits in buckets.items():
        r = hits[0]
        config = frozenset((r["letters1"], r["letters2"]))
        freq[band][config] += 1
    for band, label in [("1", "near"), ("0", "far")]:
        chosen = [r for r in group if r["local"] == band]
        yes = [r for r in chosen if r["match"] == "1"]
        summary[label] = dict(
            observations=len(chosen),
            distinct=sum(freq[band].values()),
            configurations=len(freq[band]),
            works=len({r["pin"] for r in chosen}),
            correct=len(yes),
            correct_distinct=len({tuple(sorted([r["word"], r["other"]])) for r in yes}),
            correct_configs=len(
                {frozenset((r["letters1"], r["letters2"])) for r in yes}
            ),
            correct_works=len({r["pin"] for r in yes}),
        )
    choices = SMALL if scope == "other_letters" else ALL
    # For all rank comparisons the denominators are constant across assignments.
    near = summary["near"]["distinct"]
    far = summary["far"]["distinct"]
    local = []
    for assignment in choices:
        opts = [frozenset(q) for q in combinations(assignment, 2)]
        n, f = [sum(freq[b][q] for q in opts) for b in ("1", "0")]
        diff = n * far - f * near
        row = dict(
            author=author,
            scope=scope,
            matching=" ".join(assignment),
            historical=int(set(assignment).issubset(EAST)),
            preserved=int(EXAMPLE.issubset(assignment)),
            near_hits=n,
            far_hits=f,
            numerator=diff,
            denominator=near * far,
        )
        table.append(row)
        local.append(row)
    [h] = [z for z in local if z["historical"]]
    assert (h["near_hits"], h["far_hits"]) == (
        summary["near"]["correct_distinct"],
        summary["far"]["correct_distinct"],
    )
    for lbl, batch in (
        ("all", local),
        ("conditional", [r for r in local if r["preserved"]]),
    ):
        if not batch:
            continue
        summary[lbl] = dict(
            divisions=len(batch),
            greater_equal=sum(r["numerator"] >= h["numerator"] for r in batch)
            if near * far
            else None,
            tied=sum(r["numerator"] == h["numerator"] for r in batch)
            if near * far
            else None,
            near_greater_equal=sum(r["near_hits"] >= h["near_hits"] for r in batch)
            if near
            else None,
        )
    summary["advantage"] = (
        str(Fraction(h["numerator"], near * far)) if near * far else None
    )
    return summary


def main(out):
    data = c.read(out / "sites.csv")
    table = []
    scores = {}
    for auth in ("BB", "BH", "SH", "ET"):
        group = [x for x in data if x["author"] == auth]
        for scope, g in (
            ("primary", group),
            ("outside", [r for r in group if r["dual"] == "0"]),
            (
                "other_letters",
                [
                    r
                    for r in group
                    if not ORIGINAL.intersection(r["letters1"] + r["letters2"])
                ],
            ),
        ):
            d = analyze(auth, scope, g, table)
            scores[auth + "/" + scope] = d
            if scope == "primary":
                print(auth, d)
    c.write(out / "ranks.csv", table)
    c.save(out / "scores.json", scores)
    c.write(
        out / "matches.csv",
        [r for r in data if r["match"] == "1" and r["author"] in ("BB", "BH")],
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
