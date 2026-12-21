"""Test a historical product pair against all positive two-part divisions of eleven."""

from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "third-word"))
from passages import c, value, normalized, raw_rows, WAW, HU, SIX, ELEVEN, NUMBERED  # noqa: E402
from openings import quran  # noqa: E402

ONE = "مجيب"
TWO = "الله"
TARGETS = ((ONE, TWO), (TWO, ONE))
PRE = ("", "و", "ب", "ف", "ك", "ل", "وب", "فب", "ول", "فل")
DIC = {p + article + ONE: ONE for p in PRE for article in ("", "ال")}
DIC.update({p + TWO: TWO for p in PRE})
DIC.update(dict.fromkeys(("لله", "ولله", "فلله", "بالله", "وبالله", "فبالله"), TWO))
SPLIT = {(11 * i, 11 * (11 - i)): i for i in range(1, 11)}
HA = re.compile(r"(?<!\S)(?:و|ف|ب|ل|ال|بال|وال|فال|لل)?ها(?:ء|ئ|ا)?(?!\S)")
FIVE = re.compile(r"(?<!\S)(?:و|ب|ف|ل|ال|بال|وال|فال)?(?:خمس[هة]?|پنج|5)(?!\S)")
OUT5 = re.compile(
    r"(?<!\S)(?:و|ب|ف|ال|وال|فال|بال|ل|لل)?(?:مجيب|م *ج *ي *ب|55|خمس[هة]? *و *خمس[يو]ن|پنجاه *و *پنج)(?!\S)"
)
OUT6 = re.compile(
    r"(?<!\S)(?:و|ب|ف|بال|ل|لل)?(?:الله|66|ست[هة]? *و *ست[يو]ن|شصت *و *شش)(?!\S)"
)
MULTIPLY = re.compile(r"تربيع|ربعت|مربع|مضاعف|ضرب|تضريب|مضروب|مضروبة")
MEANING = re.compile(
    r"(?<!\S)(?:و|ف|ب|ل|ال|بال|وال|فال|لل)?(?:حرف|حروف|رقوم|استنطاق|اسماء|تكسير|ابجد)(?!\S)"
)


def rows(base, school, qfile):
    for pin, ps in raw_rows(base, school):
        for p, s in ps:
            t = normalized(s)
            if not t:
                continue
            if MULTIPLY.search(t):
                for po in mark(t):
                    yield "op", dict(pin=pin, p=p, **po)
            words = [
                w
                for w in t.replace("ۥ", "").replace("ۦ", "").split()
                if not w.isdecimal()
            ]
            yield "text", (pin[:2], pin, p, words)
    for (ch, p), words in quran(qfile).items():
        yield "text", ("Q", "Q" + str(ch), p, words)


def mark(t):
    # A broad same-paragraph list plus a proximity diagnostic. Words for
    # the factors can be pronouns and ضرب can mean to offer an example.
    for x, n, m, y in ((5, HA, FIVE, OUT5), (6, WAW, SIX, OUT6)):
        if not (n.search(t) or m.search(t)) or not (HU.search(t) or ELEVEN.search(t)):
            continue
        flags = []
        for op in MULTIPLY.finditer(t):
            near = " ".join(
                t[: op.start()].split()[-36:] + t[op.start() :].split()[:37]
            )
            matches = (n.search(near) or m.search(near)) and (
                HU.search(near) or ELEVEN.search(near)
            )
            if matches:
                flags.append((op.start(), bool(y.search(near))))
        yield dict(
            factor=x,
            letter=int(bool(n.search(t))),
            number=int(bool(m.search(t))),
            hu=int(bool(HU.search(t))),
            eleven=int(bool(ELEVEN.search(t))),
            result=int(bool(y.search(t))),
            close=len(flags),
            complete=sum(int(yes) for _, yes in flags),
        )


@lru_cache(maxsize=131072)
def amount(w):
    return value(w)


def flags(words, a, b):
    t = " ".join(words[max(0, a - 19) : b + 20])
    return (
        int(bool(HU.search(t))),
        int(bool(HA.search(t) or WAW.search(t))),
        int(bool(NUMBERED.search(t) or MULTIPLY.search(t) or MEANING.search(t))),
    )


def main(base, school, qfile, out):
    pairs = []
    ops = []
    hits = defaultdict(Counter)
    texts = defaultdict(set)
    books = defaultdict(set)
    users = defaultdict(set)
    places = Counter()
    candidates = Counter()
    totals = defaultdict(Counter)
    for kind, item in rows(base, school, qfile):
        if kind == "op":
            ops.append(item)
            continue
        group, pin, p, w = item
        ns = [amount(t) for t in w]
        places[group] += max(0, len(ns) - 1)
        for i, (x, y) in enumerate(zip(ns, ns[1:])):
            if x is None or y is None:
                continue
            candidates[group] += 1
            f = SPLIT.get((x, y))
            if not f:
                continue
            hu, letters, num = flags(w, i, i + 1)
            a, b = w[i : i + 2]
            texts[group, f].add((a, b))
            books[group, f].add(pin)
            if hu:
                users[group, f].add(pin)
            hits[group, f].update(
                {
                    "places": 1,
                    "hu": hu,
                    "letter": letters,
                    "numeric": num,
                    "terms": int((a, b) in TARGETS),
                }
            )
            totals[group, f, a, b].update(
                {"count": 1, "hu": hu, "letter": letters, "numeric": num}
            )
        if not any(ONE in s for s in w):
            continue
        focus = [(j, DIC.get(s)) for j, s in enumerate(w) if s in DIC]
        for a, x in focus:
            if x != ONE:
                continue
            for b, y in focus:
                if y != TWO:
                    continue
                left, right = sorted((a, b))
                hu, letters, num = flags(w, left, right)
                pairs.append(
                    dict(
                        section=group,
                        pin=pin,
                        p=p,
                        first=left + 1,
                        second=right + 1,
                        distance=right - left,
                        word1=w[left],
                        word2=w[right],
                        order="5-6" if a < b else "6-5",
                        exact=int((w[left], w[right]) in TARGETS),
                        hu=hu,
                        letter=letters,
                        numeric=num,
                    )
                )
    counts = []
    for g in sorted(places):
        for i in range(1, 11):
            r = hits[g, i]
            counts.append(
                dict(
                    section=g,
                    split=i,
                    a=i * 11,
                    b=(11 - i) * 11,
                    all_places=places[g],
                    eligible=candidates[g],
                    positions=r["places"],
                    works=len(books[g, i]),
                    distinct=len(texts[g, i]),
                    hu=r["hu"],
                    hu_works=len(users[g, i]),
                    letter=r["letter"],
                    number=r["numeric"],
                    terms=r["terms"],
                )
            )
    forms = [
        dict(section=g, split=k, word1=a, word2=b, **dict(v))
        for (g, k, a, b), v in sorted(totals.items())
    ]
    comp = []
    for g in sorted(places):
        for exact in (1, 0):
            for order in ("5-6", "6-5"):
                these = [
                    t
                    for t in pairs
                    if (t["section"], t["order"], t["exact"]) == (g, order, exact)
                ]
                comp.append(
                    dict(
                        section=g,
                        order=order,
                        exact=exact,
                        pairs=len(these),
                        paragraphs=len({(q["pin"], q["p"]) for q in these}),
                        works=len({q["pin"] for q in these}),
                        within5=sum(q["distance"] <= 5 for q in these),
                        adjacent=sum(q["distance"] == 1 for q in these),
                        near_hu=sum(q["distance"] == 1 and q["hu"] for q in these),
                    )
                )
    out.mkdir(exist_ok=True, parents=True)
    for name, data in [
        ("splits", counts),
        ("pairs", pairs),
        ("forms", forms),
        ("operations", ops),
        ("summary", comp),
    ]:
        c.write(out / (name + ".csv"), data)
    print(
        "Adjacent exact",
        [
            (v["pin"], v["p"], v["first"], v["order"])
            for v in pairs
            if v["distance"] == v["exact"] == 1
        ][:24],
    )
    print("All", len(pairs), len(ops), len(forms))
    return counts, pairs, forms, ops, comp


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), HERE)
