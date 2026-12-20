"""A string can beat a bag of letters simply by using ordinary language in reverse."""

from random import Random
from collections import Counter, defaultdict
import json
import sys
from names import dump, write, HERE
from read import rows, manuscript
from language import scores, estimates, PAIR, N
from intact_units import compare

SEED = 954202


def blocks(words, rng):
    pool = ["".join(words)]
    w = list(words)
    for _ in range(N):
        rng.shuffle(w)
        pool.append("".join(w))
    return pool


def main(folder):
    rng = Random(SEED)
    _, _, grams, ctx, hold = estimates(folder)
    score = scores(grams, ctx)
    known = manuscript(folder)
    data = rows("readings.csv")
    selected = {}
    for r in data:
        if r["kind"] in {"ring", "first-line"}:
            p = int(r["where"])
            words = known[r["id"]][p]
            if r["kind"] == "ring" and p >= 8:
                words = words[19:]
            assert "".join(words) == r["letters"]
            selected[int(r["no"])] = words
    assert len(selected) == 7
    pools = {i: blocks(w, rng) for i, w in sorted(selected.items())}
    items = [
        (int(r["no"]), r)
        for r in data
        if int(r["no"]) in selected and "plain" not in r["methods"].split()
    ]
    res, mx = compare(items, pools, score, "words")
    retained = []
    values = []
    for (i, r), row in zip(items, res):
        assert row[:2] == [i, r["methods"]]
        key = r["methods"]
        p = sum(v >= row[6] for v in mx) / len(mx)
        if p <= 0.05:
            retained.append((i, key))
        orig = "".join(t[::-1] for t in selected[i])
        order = [int(a) - 1 for a in r["positions"].split(" / ")[0].split()]
        out = "".join(orig[j] for j in order)
        if key.startswith("paired-"):
            out = out.translate(PAIR)
        # Under a reverse route, reversing word internals first gives backwards word order.
        values.append(
            (
                i,
                r["id"],
                r["where"],
                key,
                len(selected[i]),
                len(set(pools[i])),
                *(round(t, 6) for t in row[3:]),
                p,
                round(score(orig), 6),
                round(score(out), 6),
            )
        )
    write(
        "word-control.csv",
        "no id at methods words distinct_sampled score mean sd z raw_p max_p within_word combined",
        values,
    )
    reserve = {(i, p): a for i, p, a in hold}
    checks = rows("validation.csv")
    ref = json.loads((HERE / "language.json").read_bytes())["lengths"]
    extra = []
    st = defaultdict(Counter)
    for r in checks:
        n = int(r["n"])
        b = int(r["character"]) - 1
        s = reserve[r["id"], int(r["paragraph"])][b : b + n]
        assert len(s) == n and round(score(s), 6) == float(r["score"])
        t = score(s[::-1])
        exceeds = int(round(t, 6) > float(r["shuffled"]))
        weak = int(t < ref[str(n)]["threshold"])
        distinct = ""
        p = ""
        c = st[n]
        c["n"] += 1
        c["exceeds"] += exceeds
        c["weak"] += weak
        c["both"] += weak * exceeds
        if n == 356:
            z = [s[::-1]]
            w = list(s)
            for _ in range(99):
                rng.shuffle(w)
                z.append("".join(w))
            distinct = len(set(z))
            p = sum(score(q) >= t for q in z) / len(z)
            c["raw05"] += int(p <= 0.05)
            c["raw01"] += int(p <= 0.01)
            c["at_least_as_good"] += int(t >= next(row[3] for row in res if row[:2] == [2, "reverse"]))
        extra.append(
            (
                n,
                r["id"],
                int(r["paragraph"]),
                b + 1,
                r["score"],
                r["shuffled"],
                round(t, 6),
                exceeds,
                weak,
                distinct,
                p,
            )
        )
    write(
        "reverse-controls.csv",
        "n id paragraph char score shuffle reverse beats_shuffle weak variants raw_p",
        extra,
    )
    dump(
        "word-control.json",
        dict(
            seed=SEED,
            per_source=N,
            number=len(items),
            global_tail=sum(t >= mx[0] for t in mx) / len(mx),
            retained=retained,
            reverse=dict(st),
        ),
    )


if __name__ == "__main__":
    main(sys.argv[1])
