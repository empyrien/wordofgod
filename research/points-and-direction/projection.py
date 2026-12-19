"""When are the two ends actually ordered? All projections are explicit."""

from collections import Counter, defaultdict
from itertools import chain, permutations
import sys
import re
from sources import table, save
from directions import UP, DOWN
from echo import titles
from crossed import LABELS
from complete import four
from school import samples
from forecast import brl
from voice import all_works
from amounts import LABELS as LETTERS, VALUES

A = {"1": "5", "2": "6", "3": "6", "4": "5"}
B = {"1": "5", "2": "6", "3": "5", "4": "6"}
POSITIONS = list(map("".join, permutations("1234")))
SIGN = re.compile(
    "^[وفل]?(?:انما|ان|لم|ما|لماذا|كيف|ثم)?(?:ي)?(?:قدم|تقدم|تقديم|تاخر|اخر|تقدمت|اسبق|يتقدم|قبل|يسبق|مقدم|مقدمه|سبقت|يقدم|سبق|مقابل|عكس|بالعكس)[هوات]*$"
)
SIGNAL = re.compile("اول|اخر|ظاهر|باطن")
EXPLICIT = re.compile("نزول|تنزل|ينزل|المنزول|صع[و]?د|عروج|ارتقا|ترق[يي]|هبوط")
FIRST = re.compile("بد[اء]|اصل|اول|نخست|پيش")
LAST = re.compile("نهاي|اخر|ختم|پايان")
STEMS = {"1": "العلي", "2": "الحي", "3": "القيوم"}


def mapit(code, policy):
    return "".join(policy[k] for k in code)


def event(t):
    return ("D" if DOWN.search(t) else "") + ("A" if UP.search(t) else "")


def levels(x, ps, order, mode):
    w = x.w
    parts = []
    for a, b in (
        (max(0, ps[0] - 100), ps[0]),
        (ps[0], ps[-1] + 1),
        (ps[-1] + 1, min(len(w), ps[-1] + 101)),
    ):
        q = [j for j in range(a, b) if event(w[j]) or EXPLICIT.search(w[j])]
        parts.extend(["".join(event(w[j]) or "?" for j in q), " ".join(w[j] for j in q), x.refs(q)])
    return [x.key, mode, x.refs(ps), order, mapit(order, A), mapit(order, B), *parts]


def proposals(x, rows):
    w = x.w
    ts = [(i, LABELS[t][0]) for i, t in enumerate(w) if t in LABELS and LABELS[t][0] in "1234"]
    for n in range(len(ts) - 1):
        a, t = ts[n]
        b, s = ts[n + 1]
        if b - a > 13 or t + s not in ("12", "21", "34", "43"):
            continue
        pos = range(max(0, a - 8), min(len(w), b + 8))
        hits = [q for q in pos if SIGN.fullmatch(w[q]) and q not in (a, b)]
        length = range(max(0, a - 40), min(len(w), b + 41))
        terms = [i for i in length if EXPLICIT.search(w[i])]
        if hits or terms:
            rows["priority"].append(
                [
                    x.key,
                    x.loc(a),
                    x.loc(b),
                    t + s,
                    w[a],
                    w[b],
                    x.refs(hits),
                    " ".join(w[h] for h in hits),
                    x.refs(terms),
                    " ".join(w[q] for q in terms),
                ]
            )
    # Verbatim open strings (joined titles allowed) for reasons tied to each pair.
    for order, ps in titles(w):
        rows["sites"].append(levels(x, ps, order, "strict"))
    for order, ps in four(w):
        if x.author in ("BB", "BH") or x.key in ("SA025", "SK004", "SK125"):
            rows["sets"].append(levels(x, ps, order, "loose"))
    liter = [
        (i, t.replace("وال", "ال"))
        for i, t in enumerate(w)
        if t
        in ("الهاء", "الواو", "والهاء", "والواو", "فالهاء", "فالواو", "بالهاء", "بالواو", "هاء", "واو")
    ]
    for n, (i, t) in enumerate(liter[:-1]):
        j, u = liter[n + 1]
        if j - i > 50 or t.endswith("هاء") == u.endswith("هاء"):
            continue
        window = range(max(0, i - 30), min(j + 31, len(w)))
        f = [a for a in window if FIRST.search(w[a])]
        last = [a for a in window if LAST.search(w[a])]
        direct = [a for a in window if EXPLICIT.search(w[a]) or SIGN.fullmatch(w[a])]
        if f and last:
            rows["ends"].append(
                [
                    x.key,
                    x.loc(i),
                    x.loc(j),
                    w[i],
                    w[j],
                    " ".join(w[p] for p in f),
                    " ".join(w[p] for p in last),
                    " ".join(w[p] for p in direct),
                ]
            )


def weights():
    bare = "الحيالقيوم"
    vals = {}
    for s in (
        bare,
        bare.replace("ال", ""),
        "الحييالقييوم",
        "الحيالقييوم",
        "حيقيوم",
        "هو",
        "علي",
        "العلي",
    ):
        vals[s] = {"letters": len(s), "weight": sum(VALUES[c] for c in s), "times_hu": 11 * len(s)}
    names = {v: k for k, v in LETTERS.items()}
    expanded = {c: names[c].rstrip("ء") for c in set(bare)}
    cols = {}
    for part in ("الحي", "القيوم"):
        cols[part] = "".join(dict.fromkeys("".join(expanded[c] for c in part)))
    assert [len(s) for s in cols.values()] == [6, 7]
    return vals, cols


def main(path, extra, simple, early, schoolpath, volumes):
    rows = defaultdict(list)
    for x in chain(all_works(path, extra, simple, early), samples(schoolpath), brl(volumes)):
        proposals(x, rows)
    for code in POSITIONS:
        letters = mapit(code, A)
        rows["all"].append(
            [
                code,
                letters,
                mapit(code, B),
                int(letters == letters[::-1]),
                int(set(code[:2]) in (set("12"), set("34"))),
                int(code.index("1") < code.index("2") and code.index("3") < code.index("4")),
            ]
        )
    vals, expanded = weights()
    save(
        "projection.json",
        dict(values=vals, expanded=expanded, readings=Counter(mapit(s, A) for s in POSITIONS)),
    )
    fields = "source mode positions order assignment alternative pre prewords prepos mid midwords midpos post postwords postpos"
    for k, h in {
        "sites": fields,
        "sets": fields,
        "priority": "source left right pair one two cue signs motion directions",
        "ends": "source left right one two first last markers",
        "all": "order assignment alternative palindrome intact internal",
    }.items():
        table("projection-" + k + ".csv", h, rows[k])
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
