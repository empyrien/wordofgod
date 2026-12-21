"""Test two exact word-form correspondences and their directional controls."""

from collections import Counter, defaultdict
from itertools import permutations
from math import comb
from pathlib import Path
import sys

from sentences import save
from materials import cache

SAMPLES_A = ["شهد", "نطق"]
SAMPLES_B = [("سلطان", "عزيز"), ("مقتدر", "قدير")]


def pair_a(s):
    x, y, z = s
    return f"الله العلي م{x}{y}و{z}ا", f"لهو ال{x}ا{y}{z} العليم"


def pair_b(pair):
    x, y = pair
    return f"{x}ا {y}ا ولله", f"هو ال{x} ال{y}"


def bag(s):
    return Counter(s.replace(" ", ""))


def clean(pair):
    a, b = pair
    return (
        a != b
        and min(len(a), len(b)) >= 2
        and not a.startswith("ال")
        and not b.startswith("ال")
    )


def endings(a, b):
    if a.endswith("ا") and b.endswith("ا"):
        pair = a[:-1], b[:-1]
        if clean(pair):
            return pair


def parse(t):
    w = t.split()
    for i, c in enumerate(w):
        if len(c) == 6 and c[0] == "م" and c[3] == "و" and c[5] == "ا":
            root = c[1] + c[2] + c[4]
            yield "passive", root, i + 1
            if i >= 2 and w[i - 2 : i] == ["الله", "العلي"]:
                yield "A_left", root, i - 1
        if len(c) == 6 and c.startswith("ال") and c[3] == "ا":
            root = c[2] + c[4] + c[5]
            yield "active", root, i + 1
            if i > 0 and w[i - 1] == "لهو" and w[i + 1 : i + 2] == ["العليم"]:
                yield "A_right", root, i
        if i >= 1 and c.endswith("ا"):
            pair = endings(w[i - 1], c)
            if pair:
                yield "bare", pair, i
                if i + 1 < len(w) and (
                    w[i + 1] == "ولله"
                    or (w[i + 1] == "و" and w[i + 2 : i + 3] == ["لله"])
                ):
                    yield "B_left", pair, i
        if (
            c == "هو"
            and i + 2 < len(w)
            and w[i + 1].startswith("ال")
            and w[i + 2].startswith("ال")
        ):
            pair = w[i + 1][2:], w[i + 2][2:]
            if clean(pair):
                yield "B_right", pair, i + 1


def index(original, related):
    hits = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for j, path in enumerate([original, related]):
        for k, n, t in cache(path, j == 1):
            for key, group, pos in parse(t):
                hits[k[:2]][key][group].append([k, n, pos])
    return hits


def flags(source, target, strict):
    first = {a for a, _ in target}
    second = {b for _, b in target}
    a = set(source)
    good = set(strict)
    clean = Counter()
    for x, y in a:
        v = (x, y)
        clean["types"] += 1
        clean["after"] += int(v in good)
        clean["xy"] += int(v in target)
        clean["yx"] += int((y, x) in target)
        clean["both"] += int(v in target and (y, x) in target)
        clean["separate"] += int(x in first and y in second)
        clean["separate_either"] += int({x, y} <= (first | second))
    score = Counter()
    for x, y in a:
        if (y, x) in a:
            continue
        right = (x, y) in target
        rev = (y, x) in target
        if rev != right:
            score["identical" if right else "reversed"] += 1
    n = sum(score.values())
    p = sum(comb(n, k) for k in range(score["identical"], n + 1)) / 2**n
    return dict(counts=clean, orientation=dict(score), trials=n, p=p)


def directional(hits, source, target):
    s, t = hits[source], hits[target]
    a = {
        "left": len(s["A_left"]),
        "right": len(t["A_right"]),
        "found": sorted(set(s["A_left"]) & set(t["A_right"])),
        "permuted": [
            [r, y]
            for r in sorted(s["A_left"])
            for y in sorted(
                {"".join(m) for m in permutations(r)} & set(t["A_right"]) - {r}
            )
        ],
        "unframed": [r for r in sorted(s["A_left"]) if r in t["active"]],
        "any_context": len(set(s["passive"]) & set(t["active"])),
    }
    b = {}
    for lab, use in [
        ("new", lambda x: len(x[0]) + len(x[1]) + 6 != 15),
        ("old", lambda x: len(x[0]) + len(x[1]) + 6 == 15),
    ]:
        left = {z for z in s["B_left"] if use(z)}
        right = set(t["B_right"])
        anyleft = {z for z in s["bare"] if use(z)}
        first = {x for x, y in right}
        second = {y for x, y in right}
        freq = Counter()
        for x, y in left:
            for place in s["B_left"][x, y]:
                freq["all"] += 1
                if (x, y) in right:
                    freq["direct"] += 1
                if (y, x) in right:
                    freq["reversed"] += 1

        def compare(m):
            return {
                "any": flags(m, right, left),
                "in_position": flags(
                    {(x, y) for x, y in m if x in first and y in second}, right, left
                ),
            }

        b[lab] = dict(
            strict=compare(left),
            without=compare(anyleft - left),
            full=compare(anyleft),
            found=sorted(left & right),
            reverse=sorted(z for z in left if z[::-1] in right),
            repeated_occurrences=freq,
            aligned=[
                dict(stems=z, left=s["B_left"][z], right=t["B_right"][z])
                for z in sorted(left & right)
            ],
        )
    return dict(A=a, B=b)


def verify():
    for root in ["كتب", "قدر", *SAMPLES_A]:
        p, q = pair_a(root)
        assert bag(p) == bag(q)
        assert ("A_left", root, 1) in list(parse(p))
        assert ("A_right", root, 1) in list(parse(q))
        assert ("A_right", root, 1) not in list(parse(q.replace("العليم", "العظيم")))
    for pair in [("غفور", "رحيم"), ("كريم", "رحمن"), *SAMPLES_B]:
        p, q = pair_b(pair)
        assert bag(p) == bag(q)
        assert ("B_left", pair, 1) in list(parse(p))
        assert ("B_left", pair, 1) in list(parse(p.replace("ولله", "و لله")))
        assert ("B_right", pair, 1) in list(parse(q))
        assert ("B_right", pair, 1) not in list(parse(q.replace("هو ", "هو و ")))
        assert bag(p) != bag(q + "د")


def run(original, related):
    verify()
    hits = index(original, related)
    out = {}
    for left, right in [
        ("BB", "BH"),
        ("BB", "AB"),
        ("BH", "BB"),
        ("BH", "AB"),
        ("AB", "BB"),
        ("AB", "BH"),
    ]:
        out[left + "-" + right] = directional(hits, left, right)
    assert set(SAMPLES_A) <= set(out["BB-BH"]["A"]["found"])
    assert set(SAMPLES_B) <= set(out["BB-BH"]["B"]["old"]["found"])
    for label, cur in hits.items():
        for root in cur["A_left"]:
            assert len(root) == 3 and bag(pair_a(root)[0]) == bag(pair_a(root)[1])
        for w in cur["B_left"]:
            assert bag(pair_b(w)[0]) == bag(pair_b(w)[1])
    return dict(
        directions=out,
        inventory={
            k: {
                tag: dict(types=len(xx), occurrences=sum(map(len, xx.values())))
                for tag, xx in v.items()
            }
            for k, v in hits.items()
        },
        observations={
            k: {
                tag: {
                    (m if isinstance(m, str) else " ".join(m)): v
                    for m, v in sorted(items.items())
                }
                for tag, items in row.items()
                if tag in ["A_left", "A_right", "B_left", "B_right"]
            }
            for k, row in hits.items()
        },
    )


if __name__ == "__main__":
    save(Path(sys.argv[3]) / "patterns.json.gz", run(*sys.argv[1:3]))
