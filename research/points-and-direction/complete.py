"""When the four names complete a saying. Tests on independent triggers."""

from collections import Counter, defaultdict
from itertools import chain
import re
import sys

from voice import all_works
from echo import titles
from sources import article, save, table, scripture
from amounts import VALUES
from forecast import brl
from crossed import LABELS

VERBS = set("يتم يتحقق يصدق يثبت يتمم يكمل تتم تكمل تصدق".split())
VERBS |= {"ل" + v for v in list(VERBS)}
NOUN = set("القول الكلمة الكلمه كلمة كلمه الاية الايه".split())
SOUND = re.compile("سمع|اصغ|اذن|اذان|گوش|شنو|شنيد")
SIGHT = re.compile("بصر|عين|اعين|عيون|چشم|ديد")
ROOTS = {
    "R": "رجوع رجعت رجع يرجع ترجع رجعوا يرجعون رجعنا ترجعون ارجع بازگشت راجعون",
    "A": "عود عاد عادت عادوا عدنا يعود تعود يعودون تعودون لتعودون اعود اعاد اعيد يعودوا",
}
FAMILY = {
    p + t + s: k
    for k, vs in ROOTS.items()
    for t in vs.split()
    for s in ("", "ه", "ها", "هم", "ك", "ي", "نا")
    for p in ("", "و", "ف", "ال", "وال", "فال", "ب", "بال")
}
NAMES = {
    "اوليه": "1",
    "اولية": "1",
    "اخريه": "2",
    "اخرية": "2",
    "ظاهريه": "3",
    "ظاهرية": "3",
    "باطنيه": "4",
    "باطنية": "4",
}
AFTER = ("وهو", "وانه", "هو", "انه")
JOINED = re.compile("ليكملالقول")
FOLLOW = re.compile(
    "انماالهكملواحد|انالهكملواحد|لواحددرانماالهكم|كما(?:بدأكم|بداكم|بدئتم|بداتم)ل?تعودون"
)


def four(w):
    """All four distinct names in succession. Includes adjectival forms."""
    slots = []
    for i, t in enumerate(w):
        if t in LABELS and LABELS[t][0] in "1234":
            k = LABELS[t][0]
        elif (h := article(t)) in NAMES:
            k = NAMES[h]
        else:
            continue
        slots.append((i, k))
        if len(slots) < 4:
            continue
        q = slots[-4:]
        if len(set(k for _, k in q)) == 4 and all(b - a <= 13 for (a, _), (b, _) in zip(q, q[1:])):
            yield "".join(k for _, k in q), [j for j, _ in q]


def closing(w, i):
    p = i + 1
    if w[p : p + 1] == ["و"]:
        p += 1
    tail = w[p : p + 4]
    if not tail or tail[0] not in AFTER:
        return "-"
    return " ".join(tail)


def start_words(w):
    for i, t in enumerate(w[:-1]):
        term = article(t)
        if term == "ليكمل" and w[i + 1] == "القول":
            yield i, i + 1, "complete"
        elif term in VERBS and w[i + 1] in NOUN or t in ("تا", "وتا") and w[i + 1] in ("كلمة", "كلمه"):
            yield i, i + 1, "related"


def signals(w):
    ra = []
    for i, t in enumerate(w):
        if t in FAMILY:
            ra.append((i, FAMILY[t]))
            if len(ra) >= 4:
                r = ra[-4:]
                pos = [p for p, _ in r]
                z = "".join(k for _, k in r)
                if (
                    z in ("RAAR", "ARRA", "RARA", "ARAR")
                    and pos[-1] - pos[0] < 40
                    and all(b - a <= 13 for a, b in zip(pos, pos[1:]))
                ):
                    yield z, pos
        if t in ("انما", "ان", "وانما", "وان") and w[i + 1 : i + 3] == ["الهكم", "لواحد"]:
            yield "forward_" + article(t), list(range(i, i + 3))
        if t == "لواحد":
            for j in range(i + 1, min(i + 6, len(w) - 1)):
                if w[j] in ("ان", "انما") and w[j + 1] == "الهكم":
                    yield "back_" + w[j], [i, j, j + 1]
        if t in ("انا", "وانا", "فانا"):
            for j in range(i + 1, min(i + 7, len(w))):
                if w[j] == "راجعون":
                    yield "return", [i, j]
        if t in ("كما", "وكما", "فكما") and w[i + 1 : i + 2] and w[i + 1].startswith("بد"):
            if w[i + 2 : i + 3] in (["تعودون"], ["لتعودون"]):
                yield "beginning", [i, i + 1, i + 2]
        if t in (
            "كلمه",
            "كلمة",
            "اسم",
            "لفظ",
            "حرف",
            "حروف",
            "نام",
            "والحرف",
            "الكلمة",
            "الاسم",
            "وكلمة",
            "وحروف",
        ):
            if w[i + 2 : i + 3] in (["در"], ["في"]) and i + 3 < len(w):
                yield "in", [i, i + 1, i + 2, i + 3]


def next_run(runs, i, width):
    return next(((order, ps) for order, ps in runs if 1 <= ps[0] - i <= width), ("-", None))


def main(path, extra, simple, early, volumes):
    data = defaultdict(list)
    store = defaultdict(Counter)
    for x in chain(all_works(path, extra, simple, early), brl(volumes)):
        w = x.w
        a = x.author if x.author in ("BB", "BH", "IT", "ET", "AB", "Q.") else "BRL"
        qs = list(titles(w))
        ts = list(four(w))
        for order, ps in qs:
            u, v = ps[0], ps[-1]
            if a in ("BB", "BH"):
                senses = []
                for width in (40, 100, 250):
                    for lo, hi in ((max(u - width, 0), u), (v + 1, min(v + width + 1, len(w)))):
                        senses.append(
                            "".join(
                                "H" if SOUND.search(w[i]) else "S"
                                for i in range(lo, hi)
                                if SOUND.search(w[i]) or SIGHT.search(w[i])
                            )
                        )
                data["senses"].append([x.key, x.loc(u), order, *senses])
        for order, ps in ts:
            if order != "3412":
                continue
            gaps = " ".join(str(b - a) for a, b in zip(ps, ps[1:]))
            n, p = next_run(qs, ps[-1], 40)
            fold = all(i > 0 and w[i - 1] == "اسمه" for i in ps)
            data["before-titles"].append(
                [x.key, x.refs(ps), gaps, int(fold), n, x.loc(p[0]) if p else ""]
            )
        for i, j, rule in start_words(w):
            n, p = next_run(qs, j, 40)
            inputs = [(k, q) for k, q in ts if i - 40 <= q[0] and q[-1] < i]
            before = inputs[-1] if inputs else ("-", [])
            data["completion"].append(
                [
                    x.key,
                    x.loc(i),
                    rule,
                    w[i],
                    w[j],
                    before[0],
                    x.refs(before[1]),
                    n,
                    x.refs(p) if p else "",
                    p[0] - j if p else "",
                    closing(w, p[-1]) if p else "",
                ]
            )
        text = "".join(w)
        # All additional spelling leads are checked in context. No
        # newly concatenated form substitutes for a token-level match.
        for exp in (JOINED, FOLLOW):
            start = 0
            offset = 0
            for m in exp.finditer(text):
                while offset + len(w[start]) <= m.start():
                    offset += len(w[start])
                    start += 1
                data["without-spaces"].append([x.key, x.loc(start), m.group()])
        for label, ps in signals(w):
            n, p = next_run(qs, ps[-1], 100)
            inputs = [(k, q) for k, q in ts if ps[-1] < q[0] and q[-1] < (p[0] if p else ps[-1] + 101)]
            hit = n == "1234"
            both = hit and any(k == "1234" for k, _ in inputs)
            ref = store[a + "/" + label]
            ref["all"] += 1
            ref["names"] += int(hit)
            ref["both"] += int(both)
            if hit or (label != "in" and a in ("BB", "BH")):
                data["return"].append(
                    [
                        x.key,
                        x.refs(ps),
                        label,
                        n,
                        x.refs(p) if p else "",
                        " ".join(k for k, _ in inputs),
                    ]
                )
    for name, header in {
        "completion": "id position rule verb noun earlier first next second distance closing",
        "before-titles": "id positions gaps same_possessive next location",
        "without-spaces": "id start string",
        "senses": "id start order pre40 post40 pre100 post100 pre250 post250",
        "return": "id positions cue next titles intermediate",
    }.items():
        table(name + ".csv", header, data[name])
    checks = dict(scripture(simple))
    assert checks["37.4"] == ["ان", "الهكم", "لواحد"]

    def val(s):
        return sum(VALUES[c] for c in s)

    nums = {
        t: [val(t), val(t) + (50 if t in ("انا", "انما", "ان") else 0)]
        for t in "انا راجعون لواحد ان انما الهكم محمد رجوع عود".split()
    }
    save(
        "completion.json",
        dict(
            triggers=store,
            abjad=nums,
            has_literal=[k for k, w in checks.items() if "انما الهكم لواحد" in " ".join(w)],
            alternate=[k for k, w in checks.items() if "انما الهكم اله واحد" in " ".join(w)],
        ),
    )
    print({k: len(v) for k, v in data.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
