"""Summarize the fixed five-choice reader returns and test if the options leak the key.
python3 -B unquoted_results.py QURAN_JSON SIMPLE GENERATED OUT
"""

import csv
import sys
from collections import defaultdict
from math import comb
from pathlib import Path

from moon_limits import source
from numeral_advice import write

HERE = Path(__file__).resolve().parent


def rows(dir, key):
    with (dir / ("unquoted-" + key + ".csv")).open() as f:
        return list(csv.DictReader(f))


def tail(n, k):
    return sum(comb(n, m) * 4 ** (n - m) for m in range(k, n + 1)) / 5**n


def run(j, t, raw, o):
    q = {s * 1000 + i: list(w) for (s, i), w in source(j, t)["simple"].items()}
    choices = {(r["packet"], r["item"]): r for r in rows(raw, "choices")}
    screen = {r["event"]: r for r in rows(raw, "screen")}
    overlap = {(r["event"], r["part"]): r for r in rows(raw, "overlap")}
    ans = rows(HERE / "data", "readings")
    reviews = {r["packet"]: r["review"] for r in rows(HERE / "data", "readers")}
    assert len(choices) == len(ans) == 129 and len(reviews) == 39
    votes = defaultdict(dict)
    for a in ans:
        assert a["review"] == reviews[a["packet"]]
        e = choices.pop((a["packet"], a["item"]))
        assert a["choice"] in list("ABCDE") and a["assessment"] in ("strong", "possible", "absent")
        k = (e["event"], e["part"])
        r = screen[k[0]]
        assert set(r["options"].split()) == {e[ch] for ch in "ABCDE"}
        assert r["middle"] == e[e["answer"]] and e["reader"] not in votes[k]
        votes[k][e["reader"]] = (e[a["choice"]], a["assessment"])
    assert not choices and set(votes) == set(overlap)
    events = []
    results = []
    model = []
    leaks = []
    for k in sorted(votes, key=lambda k: (k[1], int(k[0]))):
        g = votes[k]
        r = screen[k[0]]
        z = overlap[k]
        v = r["middle"]
        s = r["status"]
        w = k[1]
        a = [g[str(i)] for i in (1, 2, 3)]
        pos = sum(opt == v for opt, f in a)
        high = sum(opt == v and f == "strong" for opt, f in a)
        anyfit = sum(opt == v and f != "absent" for opt, f in a)
        ok = int(pos >= 2)
        firm = int(high >= 2)
        lexical = int(z["target_best"]) / int(z["ties"])
        events.append(
            [
                *k,
                s,
                r["work"],
                v,
                *[" ".join(opt) for opt in a],
                int(len({j for j, f in a}) == 1),
                pos,
                high,
                anyfit,
                ok,
                firm,
                lexical,
            ]
        )
        model.append(
            (s, w, r["work"], [int(x == v) for x, f in a], ok, int(anyfit >= 2), firm, lexical)
        )
        if w != "last":
            continue
        # Options-only diagnostics. These measures are not fed to the readers.
        opts = list(map(int, r["options"].split()))

        def foils(x):
            return sorted(
                [j for j in q if j // 1000 == x // 1000 and 1 < abs(j - x) <= 10],
                key=lambda j: (abs(len(q[x]) - len(q[j])), abs(j - x), j),
            )[:4]

        for label, fn in [
            ("central-length", lambda x: sum(abs(len(q[x]) - len(q[y])) for y in opts)),
            ("central-location", lambda x: sum(abs(x - y) for y in opts)),
            ("no-neighbours", lambda x: sum(abs(x - y) == 1 for y in opts)),
            ("simulate-choice", lambda x: 4 - len(set(foils(x)) & set(opts))),
        ]:
            scores = [fn(x) for x in opts]
            best = min(scores)
            count = scores.count(best)
            leaks.append([k[0], s, label, *scores, count, int(scores[0] == best) / count])
    for s in ("primary", "extra", "exposed"):
        for w in ("last", "prior"):
            z = [r for r in model if r[:2] == (s, w)]
            n = len(z)
            for code, scores in [
                ("reader" + str(i + 1), [r[3][i] for r in z]) for i in range(3)
            ] + [
                ("consensus", [r[4] for r in z]),
                ("some-fit", [r[5] for r in z]),
                ("strong", [r[6] for r in z]),
                ("word-overlap", [r[7] for r in z]),
            ]:
                k = sum(scores)
                results.append(
                    [
                        s,
                        w,
                        code,
                        n,
                        len({r[2] for r in z}),
                        k,
                        tail(n, k) if code.startswith("reader") or code == "consensus" else "",
                    ]
                )
            print(s, w, *[f"{r[2]}={r[5]}/{r[3]}" for r in results[-4:]])
    for name in sorted({r[2] for r in leaks}):
        z = [r for r in leaks if r[1] == "primary" and r[2] == name]
        print(name, len(z), round(sum(r[-1] for r in z), 4), sum(r[-1] == 1 for r in z))
    write(
        o,
        "unquoted-calls",
        "event part status pin middle r1 r2 r3 identical chosen strong some_fit consensus strong_majority lexical",
        events,
    )
    write(o, "unquoted-summary", "status part criterion n works score descriptive_1_in_5", results)
    write(
        o,
        "unquoted-options",
        "event status test target_score foil1 foil2 foil3 foil4 ties lower_is_best_credit",
        leaks,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
