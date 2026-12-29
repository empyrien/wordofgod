"""Score the two-stage masked reading with an exact one-sided paired comparison."""

import sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

from closing import HERE, read
from numeral_advice import write


def score(primary, answers, keys):
    votes = defaultdict(dict)
    for v in answers:
        assert v["reader"] not in votes[v["label"]]
        assert v["can_finish"] in {"C", "U", "N"} and int(v["recognized"]) in (0, 1)
        assert (v["can_finish"] == "C") == bool(v["example_sha256"])
        votes[v["label"]][v["reader"]] = v
    groups = defaultdict(dict)
    for q in keys:
        a = votes[q["label"]]
        adjudication = a["1"]["can_finish"] != a["2"]["can_finish"]
        assert ("3" in a) == adjudication
        changes = sum(x["can_finish"] == "C" for x in a.values())
        seen = any(x["recognized"] == "1" for x in a.values())
        groups[q["pair"]][q["role"]] = [
            changes >= 2,
            seen,
            q["both"] == "1",
            q["k"],
            a["1"]["can_finish"] == "C",
            a["2"]["can_finish"] == "C",
        ]
    assert len(votes) == len(keys) == 2 * len(groups)
    print(
        "First stage",
        Counter(r["primary"] for r in primary),
        Counter(r["second"] for r in primary),
        sum(r["primary"] == r["second"] for r in primary),
    )
    p = []
    for name, g in sorted(groups.items(), key=lambda item: int(item[0])):
        x, y = g["change"], g["control"]
        assert x[2:4] == y[2:4]
        p.append(
            [
                name,
                int(x[3]),
                int(x[2]),
                int(x[0]),
                int(y[0]),
                int(x[1]),
                int(y[1]),
                *map(int, (x[4], y[4], x[5], y[5])),
            ]
        )
    return p


def report(p):
    for label, a in [("majority", 3), ("first", 7), ("second", 9)]:
        for kind, criteria in [
            ("all", lambda r: True),
            ("unrecognized", lambda r: not (r[5] or r[6])),
            ("confirmed", lambda r: r[2]),
            ("confirmed_unrecognized", lambda r: r[2] and not (r[5] or r[6])),
        ]:
            t = [r for r in p if criteria(r)]
            both = sum(r[a] and r[a + 1] for r in t)
            yes = sum(r[a] for r in t) - both
            no = sum(r[a + 1] for r in t) - both
            n = yes + no
            upper = sum(comb(n, j) for j in range(yes, n + 1)) / 2**n
            yield [
                label,
                kind,
                len(t),
                yes + both,
                no + both,
                both,
                yes,
                no,
                len(t) - n - both,
                format((yes - no) / len(t), ".12g") if t else "",
                format(upper, ".12g"),
            ]


def run(out):
    f = HERE / "data"
    p = score(*[read(f / f"closing-{n}.csv") for n in ("first", "votes", "key")])
    observations = list(report(p))
    print(*observations[:4], sep="\n")
    full, unrecognized = observations[:2]
    print(
        "success",
        len(p) >= 60
        and full[6] > full[7]
        and float(full[-1]) <= 0.05
        and unrecognized[6] > unrecognized[7],
    )
    write(
        out,
        "closing-decisions",
        "pair k confirmed change control seen_change seen_control c1 u1 c2 u2",
        p,
    )
    write(
        out,
        "closing-study",
        "judge sample pairs changed controls yes_yes yes_no no_yes no_no difference upper_tail",
        observations,
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
