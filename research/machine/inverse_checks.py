"""Audit the reconstruction against held-aside textual facts and each order option."""

import sys
import json
from pathlib import Path
from math import factorial
from itertools import product
from between import sources
from states import val, numbers


def data(name):
    return json.loads(Path(name + ".json").read_text())


def value(b, steps, r, c):
    return b[c - 1] * r + sum(d for j, t, d in steps if j == c and t <= r)


def expand(sol):
    return product(
        *[[(c, t, d) for t in range(a, z + 1)] for c, a, z, d in sol["steps"]]
    )


def check(src, W, N):
    d = data("inverse-" + src)
    b = numbers()["base"]
    assert sum(b) == val("متكبر") == 662 and val("المستغيث") == 2041
    assert val("المتكبر") == 693
    assert all(
        b[i] == val(w) for i, w in [(0, "وحيد"), (1, "محبوب"), (2, "بيدوي"), (10, "حق")]
    )
    (main,) = d["ordered"]["solutions"]
    assert main["b"] == b and main["steps"] == [[5, 2, 9, -4], [7, 7, 7, 20]]
    for key in ("by_label", "without_five"):
        (x,) = d[key]["solutions"]
        assert x["b"] == b and x["steps"] == main["steps"]
    for key in ["fixed_28", "fixed_108"] + [f"omit_{i}" for i in range(1, 20)]:
        (x,) = d[key]["solutions"]
        assert (
            d[key]["free"] == [2]
            and x["b"] == [None if c == 2 else v for c, v in enumerate(b, 1)]
            and x["steps"] == [[5, 6, 9, -4], [7, 7, 7, 20]]
        )
    for key in ["none_28", "none_108"]:
        (x,) = d[key]["solutions"]
        assert (
            x["free5"] == [1, 1000]
            and d[key]["free"] == [2]
            and x["b"] == [None if c in (2, 5) else v for c, v in enumerate(b, 1)]
        )
    scales = []
    for sol in d["sum"]["solutions"]:
        z = sol["b"]
        assert sum(z) == 662
        crossings = set()
        for steps in [(), *expand(sol)]:
            crossings.add(
                min(
                    (i, c, value(z, steps, i, c))
                    for i in range(1, 20)
                    for c in range(1, 12)
                    if value(z, steps, i, c) > 2041
                )
            )
        (one,) = crossings
        scales.append(
            dict(
                first=z[0],
                second=z[1],
                largest=max(z),
                first_crossing=one,
                unused_line2_sums=sum(val(W[r, 2]) == r * z[1] for r in range(1, 20)),
            )
        )
    assert [x["first_crossing"][0] for x in scales] == [4, 6, 10, 19]
    q = [
        (c, r)
        for c in range(1, 12)
        if c != 2
        for r in range(1, 20)
        if b[c - 1] * r % 29 == 0
    ]
    assert not q
    shares = []
    collisions = set()
    for steps in expand(main):
        vals = [value(b, steps, 5, c) for c in range(11, 4, -1)]
        shares.append(
            dict(
                start=steps[0][1],
                amounts=vals,
                exact=sum(
                    x == y for x, y in zip(vals, [540, 480, 420, 360, 300, 240, 180])
                ),
            )
        )
        for c, r in product(range(1, 12), range(1, 20)):
            v = value(b, steps, r, c)
            if c != 2 and v % 58 == 0 and 1 <= v // 58 <= 19:
                collisions.add((v // 58, 2, r, c, v))
    assert collisions == {(8, 2, 13, 5, 464)}
    h = data("inverse-hold-" + src)
    free_positions = []
    free_changes = []
    broader = []
    for k, y in h.items():
        if any(z["b"] != b for z in y["solutions"]):
            free_positions.append(int(k))
        if any(
            [(a, v) for a, _, _, v in z["steps"]] != [(5, -4), (7, 20)]
            for z in y["solutions"]
        ):
            free_changes.append(int(k))
        if any(z["steps"] != main["steps"] for z in y["solutions"]):
            broader.append(int(k))
    assert free_positions == [19] and free_changes == [11, 19]
    assert h["5"] == d["without_five"]
    o = data("inverse-joint-" + src)
    assert (
        o["count"] == 2 and len(o["solutions"]) == 16 and o["with_clue"]["count"] == 1
    )
    assert o["with_clue"]["fixed"] == list(range(1, 20))
    lone = [
        r
        for r in range(1, 20)
        if all(list(W.values()).count(w) == 1 for (s, c), w in W.items() if s == r)
    ]
    assert lone == [1, 13]
    for order, steps in o["solutions"]:
        assert tuple(map(tuple, steps)) in set(expand(main))
        assert all(order[i - 1] == i for i in range(1, 20) if i not in lone)
    for mode in ["pair", "name"]:
        tests = data("inverse-order")[src + "_" + mode]
        assert all(
            tests[str(i)]["count"] == 2
            and tests[str(i)]["historical"] == tests[str(i)]["best"]
            for i in range(2, 10)
        )
        assert tests["pooled"]["options"] == o["options"]
        assert tests["0"]["best"] == tests["0"]["historical"]
    # Check the common product alternatives before using any letter sums.
    ex = []
    for word in ["رشد", "فرح", "ترف"]:
        pos = sorted(p for p, w in W.items() if w == word)
        nums = [b[c - 1] * r for r, c in pos]
        after = sorted(
            {tuple(value(b, steps, r, c) for r, c in pos) for steps in expand(main)}
        )
        common = sorted(
            set.intersection(*[{b[c - 1] * m for m in range(1, 20)} for _, c in pos])
        )
        ex.append(
            dict(
                word=word, cells=pos, before=nums, shifted=after, common_ordinary=common
            )
        )
    assert ex[0]["common_ordinary"] == [504] and ex[1]["common_ordinary"] == [288, 576]
    return dict(
        scales=scales,
        terminal_multiple=b[10] * 19,
        deficit=b[10] * 19 - 2041,
        shares=shares,
        unused_alternatives=sorted(collisions),
        example_cells=ex,
        unlinked=lone,
        permutations=factorial(19),
        uncertain_bases=free_positions,
        uncertain_changes=free_changes,
        uncertain_locations=broader,
        collision_checks=[
            [r, c, W[r, c], val(W[r, c]), N[r, c]] for r, c in [(8, 2), (13, 5)]
        ],
    )


if __name__ == "__main__":
    sha, w, n, _, _, p, q = sources(Path(sys.argv[1]))
    out = dict(ocean=check("ocean", w, n), pi=check("pi", p, q), source_sha256=sha)
    Path("inverse-checks.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1) + "\n"
    )
