"""Test the derivation attached to Q 19:1. Keep lexical screens distinct from numerical fits."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product, permutations
from difflib import SequenceMatcher
import re
import sys
from names import inputs, panel, dump, write
from amounts import VALUES, NUMS, LABELS, SHORT
from diadem import PREFIX, INV

V = VALUES
ORDER = "كهيعص"
SPLIT = {**LABELS, **SHORT, **{g: g for g in V}}
SPLIT.update(
    {p + t: g for t, g in list(SPLIT.items()) for p in ("ال", "و", "وال", "ف", "فال") if len(t) > 1}
)
FULL = {p + s: t for p in PREFIX for s, t in LABELS.items()}
QUANT = {
    p + t: INV[v]
    for v in (2, 4, 5, 10, 20, 50, 70, 90)
    for t in NUMS[v].split() + [str(v)]
    for p in PREFIX
}
BE = {p + "كن" for p in ("", "ف", "و", "ب", "ل", "وب", "فب", "ك")}
OP = re.compile(
    "ضرب|مضروب|جمعت|تجمع|مجموع|اضفت|زادت|يزيد|اضاف|استنطق|استنطاق|عدد|تكر|كرر|حاصل|يبلغ|يساوي|[مض]عف|عشرات|مرات|مجموع|مساوي|مرتبت|برابر|حساب|تربيع|ارباع|تثني|ضممت"
)
UNIQUE = set(ORDER + "ن")
EQUATIONS = {
    "4H": "دهك",
    "2H": "بهي",
    "HY": "هين",
    "KN": "كنع",
    "KA": "كعص",
    "BY": "بيك",
    "KN_word": "!ع",
    "20N": "كن",
    "5_to_50": "هن",
    "2_to_20": "بك",
}
OPENINGS = {
    2,
    3,
    7,
    10,
    11,
    12,
    13,
    14,
    15,
    19,
    20,
    26,
    27,
    28,
    29,
    30,
    31,
    32,
    36,
    38,
    40,
    41,
    42,
    43,
    44,
    45,
    46,
    50,
    68,
}
assert len(OPENINGS) == 29


def test(s):
    if len(s) != 5 or any(c not in V for c in s):
        return ""
    k, h, y, a, c = map(V.get, s)
    return "".join(
        str(int(t)) for t in (4 * h == k, 2 * h == y, h * y == V["ن"], k + h * y == a, k + a == c)
    )


@lru_cache(None)
def match(t):
    if t in FULL:
        return ("name", FULL[t])
    if t in BE:
        return ("be", "!")
    if t in V and t in "كهينعصبد":
        return ("sign", t)
    if t in QUANT:
        return ("num", QUANT[t])
    if t in ("ها", "يا", "الها", "اليا"):
        return ("short", SPLIT[t])
    return None


def forms(w):
    for i, t in enumerate(w):
        if "كهي" in t or "صعيهك" in t or (4 <= len(t) <= 7 and set(t) in [set(ORDER), UNIQUE]):
            yield i, i, t, "compact"
        if SPLIT.get(t) in ("ك", "ص"):
            seq = ""
            for j in range(i, min(len(w), i + 12)):
                if w[j] == "و":
                    continue
                if w[j] not in SPLIT:
                    break
                seq += SPLIT[w[j]]
                if (len(seq) in (5, 6) and set(seq) in (set(ORDER), UNIQUE)) or (
                    len(seq) == 5 and seq.startswith("كهي")
                ):
                    yield i, j, seq, "letters"


def candidates(x, rows):
    p = panel(x)
    key = x.key
    w = x.w
    if p == "Q":
        _, s, v = key.split(".")
        if int(s) in OPENINGS and v == "1":
            group = w[4] if w[:4] == ["بسم", "الله", "الرحمن", "الرحيم"] else w[0]
            if s == "42":
                group += "عسق"
            rows["q"].append((int(s), group, len(group), test(group)))
    for i, j, s, method in forms(w):
        clean = (
            s
            if s in (ORDER, ORDER[::-1])
            else next(
                (
                    s[len(f) :]
                    for f in PREFIX
                    if s.startswith(f) and s[len(f) :] in (ORDER, ORDER[::-1])
                ),
                s,
            )
        )
        nearby = w[max(0, i - 150) : j + 151]
        names = "".join(FULL[z] for z in nearby if z in FULL and FULL[z] in UNIQUE)
        rows["title"].append(
            (
                p,
                key,
                x.loc(i),
                x.loc(j),
                method,
                s,
                clean,
                test(clean),
                names,
                int(any(t in BE for t in nearby)),
                " ".join(t for t in nearby if OP.search(t)),
                " ".join(w[max(0, i - 6) : j + 7]),
            )
        )
    if p not in ("BB", "BH", "SK", "SA", "BRL", "AB"):
        return
    events = [(i, a[0], a[1]) for i, t in enumerate(w) if (a := match(t))]
    # Only a result in this set can complete the stated triads, in either direction.
    # Retain material on each side. Two nested screens distinguish a close step from a long derivation.
    for ix, (i, f, g) in enumerate(events):
        if g not in "كينعص":
            continue
        for radius in [20, 40, 150]:
            lo = ix
            hi = ix + 1
            while lo and events[lo - 1][0] >= i - radius:
                lo -= 1
            while hi < len(events) and events[hi][0] <= i + radius:
                hi += 1
            scope = events[lo:hi]
            symbols = {v for j, ty, v in scope}
            keys = [k for k, eq in EQUATIONS.items() if eq[-1] == g and set(eq) <= symbols]
            if not keys:
                continue
            z = w[max(0, i - radius) : i + radius + 1]
            ops = [t for t in z if OP.search(t)]
            marks = {v for j, ty, v in scope if ty in ("name", "sign")}
            nums = {v for j, ty, v in scope if ty == "num"}
            if not marks and len(nums) < 3 and "!" not in symbols:
                continue
            if not ops and radius > 20 and "ن" not in marks:
                continue
            if radius == 150 and not (
                len(marks & UNIQUE) >= 3
                or (len(nums & UNIQUE) >= 3 and ops)
                or ("ن" in marks and "ه" in marks and "ي" in symbols)
                or ("ك" in marks and "ن" in marks)
                or ("ع" in marks and "ص" in marks)
            ):
                continue
            rows["step"].append(
                (
                    p,
                    key,
                    x.loc(i),
                    radius,
                    f,
                    g,
                    " ".join(keys),
                    "".join(sorted(marks)),
                    "".join(sorted(nums)),
                    " ".join(t for t in ops[:12]),
                    " ".join(w[j] for j, ty, v in scope if ty != "short" or v == "ه")[:350],
                )
            )
            if radius == 40 and (
                ("HY" in keys or "4H" in keys or "KN" in keys or "KA" in keys or "BY" in keys)
                and (ops or "ن" in marks)
                or ({"ك", "ن"} <= marks)
                or ("KN_word" in keys and ops and "ع" in marks)
            ):
                rows["short"].append(
                    (p, key, x.loc(i), " ".join(keys), " ".join(w[max(0, i - 10) : i + 11]))
                )


def main(*args):
    rows = defaultdict(list)
    dup = {}
    for x in inputs(args):
        if x.key in ("SK023", "SK060"):
            dup[x.key] = x
        candidates(x, rows)
    a, b = dup["SK023"], dup["SK060"]
    match = SequenceMatcher(None, a.w, b.w, autojunk=False).find_longest_match()
    assert any(r[1] == "SK029" and r[6] == ORDER for r in rows["title"])
    assert len(rows["q"]) == 29
    perms = [(s, test(s)) for s in map("".join, permutations(ORDER))]
    assert [s for s, t in perms if t == "11111"] == [ORDER]
    pairs = [
        (op, c, a, b, V[a], V[b], V[c])
        for a, b in product(V, repeat=2)
        for c in "كينعص"
        for op in ("+", "*")
        if (V[a] + V[b] if op == "+" else V[a] * V[b]) == V[c]
    ]
    # The five equations determine h positively by h*2h=50. Check over all 28 choices, with no free permutation.
    solutions = [
        s
        for g, h in V.items()
        if 2 * h * h == 50
        for s in [
            "".join(INV.get(k, "?") for k in (4 * h, h, 2 * h, 4 * h + 2 * h * h, 8 * h + 2 * h * h))
        ]
        if "?" not in s
    ]
    assert solutions == [ORDER]
    for tag, file, h in [
        ("q", "kun-openings.csv", "chapter letters size checks"),
        (
            "title",
            "kun-mary.csv",
            "panel work start end kind raw cleaned checks marks150 be150 ops150 context",
        ),
        (
            "step",
            "kun-steps.csv.gz",
            "panel work site radius form letter checks named amounts operators items",
        ),
        ("short", "kun-review.csv.gz", "panel work site checks context"),
    ]:
        write(file, h, rows[tag])
    write("kun-pairs.csv", "operation result first second v1 v2 total", pairs)
    write("kun-orders.csv", "order checks", perms)
    dump(
        "kun.json",
        dict(
            duplicate=[
                len(a.w),
                len(b.w),
                match.size,
                a.loc(match.a),
                a.loc(match.a + match.size - 1),
                b.loc(match.b),
                b.loc(match.b + match.size - 1),
            ],
            matches={
                p: Counter(r[6] for r in rows["title"] if r[0] == p)
                for p in ("BB", "BH", "SK", "SA", "AB", "BRL", "Q")
            },
            pairs=Counter(op + c for op, c, *_ in pairs),
            orders=Counter(k for _, k in perms),
            solutions=solutions,
        ),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
