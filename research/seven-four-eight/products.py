"""Find explicit number words and the contexts of multiplication in five panels."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import product
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "land-and-lord"))
from turns import corpus, save, ARTICLES, PREFIXES  # noqa:E402

TWO = "مائتين مائتان مايتين مايتان ماتين ماتان مئتين مئتان ميتين ميتان".split()
FOUR = "اربعة اربعه اربع اربعا".split()
SEVEN = "سبعة سبعه سبع سبعا".split()
EIGHT = "ثمانية ثمانيه ثمان ثمانيا ثماني ثمنية ثمنيه".split()
SIX = "ست ستة سته ستا".split()
HALVES = {
    4: FOUR + ["چهار", "چار", "4"],
    7: SEVEN + ["هفت", "7"],
    8: EIGHT + ["هشت", "8"],
}
MULTIPLY = "ضرب ضربا ضربها ضربهم ضربه ضربتها ضربت ضربتكم ضربنا يضرب تضرب اضرب نضرب تضربها يضربها مضروب ناتجضرب مضروبا مضروبة مضروبه مضروبين ضربوا انضربت تضربه حاصلضرب".split()


def lookup():
    table = defaultdict(set)

    def add(terms, key):
        for prefix, term in product(PREFIXES + ARTICLES, terms):
            table[prefix + term].add(str(key))

    for k, vs in HALVES.items():
        add(vs, k)
    add(MULTIPLY, "multiply")
    return table


INDEX = lookup()
LIMIT = 128


def patterns():
    rows = defaultdict(set)

    def put(n, terms):
        for p in PREFIXES + ARTICLES:
            for j in product(*terms):
                for sep in product(("", " ", " و", " و ", "و"), repeat=len(j) - 1):
                    # Consecutive word numbers normally contain a conjunction.
                    # Include joined and separated spellings and missing conjunction.
                    text = p + j[0] + "".join(s + t for s, t in zip(sep, j[1:]))
                    parts = tuple(text.split())
                    rows[parts[0]].add((parts, str(n)))

    for n in (56, 224, 228):
        rows[str(n)].add(((str(n),), str(n)))
    put(56, [SIX, ["خمسون", "خمسين"]])
    put(56, [["پنجاه"], ["شش"]])
    for n, units, per in ((224, FOUR, ["چهار", "چار"]), (228, EIGHT, ["هشت"])):
        put(n, [TWO, units, ["عشرين", "عشرون"]])
        put(n, [["دويست", "دويصد", "دوصد"], ["بيست"], per])
    return rows


PATS = patterns()


def numbers(w):
    for i, item in enumerate(w):
        if item in PATS:
            matches = [
                (len(x), n) for x, n in PATS[item] if tuple(w[i : i + len(x)]) == x
            ]
            if matches:
                ln, n = max(matches)
                yield i, i + ln - 1, n


def marks(w):
    positions = defaultdict(list)
    for i, s in enumerate(w):
        for k in INDEX.get(s, ()):
            positions[k].append(i)
    return positions


def around(pos, a, b):
    return (
        pos[bisect_left(pos, a - LIMIT) : bisect_left(pos, a)]
        + pos[bisect_right(pos, b) : bisect_right(pos, b + LIMIT)]
    )


def cite(at, i):
    return "%d.%d" % at[i]


def emit(k, w, at, g, a, b, n):
    near = {t: around(g[t], a, b) for t in ("multiply", "4", "7", "8")}

    def positions(t):
        return " | ".join(f"{cite(at, i)}={w[i]}" for i in near[t])

    return dict(
        pin=k,
        unit=n,
        start=cite(at, a),
        end=cite(at, b),
        surface=" ".join(w[a : b + 1]),
        close=int(
            all(near[t] for t in ("multiply", "7", "8"))
            and (n == "56" or bool(near["4"]))
        ),
        multiply=positions("multiply"),
        seven=positions("7"),
        eight=positions("8"),
        four=positions("4"),
        before=" ".join(w[max(0, a - 7) : a]),
        after=" ".join(w[b + 1 : b + 8]),
    )


def dump(p, rows):
    with p.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(
            sorted(
                rows,
                key=lambda r: (
                    r["pin"],
                    tuple(map(int, r["start"].split("."))),
                    r["unit"],
                ),
            )
        )


def compute(base, school, out):
    totals = defaultdict(Counter)
    known = []
    contexts = []
    for k, w, at in corpus(base, school):
        counts = totals[k[:2]]
        counts["records"] += 1
        counts["tokens"] += len(w)
        g = marks(w)
        for a, b, n in numbers(w):
            r = emit(k, w, at, g, a, b, n)
            known.append(r)
            counts[n] += 1
            counts[n + "_close"] += r["close"]
        for i in g["multiply"]:
            counts["multiplication_words"] += 1
            if not all(around(g[t], i, i) for t in ("7", "8", "4")):
                continue
            r = emit(k, w, at, g, i, i, "operation")
            r.pop("close")
            contexts.append(r)
            counts["all_factors_by_operation"] += 1
    dump(out / "numbers.csv", known)
    dump(out / "other-products.csv", contexts)
    save(out / "total.json", totals)
    return totals


if __name__ == "__main__":
    print(compute(*(Path(a) for a in sys.argv[1:]), HERE))
