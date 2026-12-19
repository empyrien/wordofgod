"""Separate the order of four functions from that of the entities bearing them."""

from collections import defaultdict, Counter
from itertools import chain, permutations
import sys

from chain import noun_forms
from directions import ALIASES, DOT, frames, formulas, motion, cue, distance
from sources import works, save, table, scripture, pack

GRID = ["".join(p) for p in permutations("1234")]
AR = noun_forms(("ماء مياه", "لبن", "خمر خمرة خمره", "عسل"))
LIQ = noun_forms(("ماء مياه اب", "لبن شير", "خمر خمرة خمره شراب باده", "عسل انگبين"))
# Restrict two ambiguous Persian forms when adding ماء, etc. A direct
# counterpart is also recorded with no inflection beyond the conjunction.
PLAIN = {p + t: str(i) for i, t in enumerate("ماء لبن خمر عسل".split(), 1) for p in ("", "و", "ف")}
FORM = noun_forms(("خالق خلاق", "رازق رزاق", "مميت", "محي محيي"))
VERB = {
    j + p + r + s + o: str(i)
    for i, pairs in enumerate([("خلق", "خلق"), ("رزق", "رزق"), ("امات", "ميت"), ("احيا", "حيي")], 1)
    for p, r in [("", pairs[0]), *((z, pairs[1]) for z in ("ي", "ت", "ا", "ن"))]
    for j in ("", "و", "ف", "ب", "ل", "ول", "فل")
    for s in ("", "ت", "نا", "ا", "تم", "وا", "ن", "ان", "ون", "تن")
    for o in ("", "كم", "ك", "هم", "ها", "ه", "ني", "نا", "هن", "هما", "كما")
}
VERB.update(
    {
        p + k + o: i
        for p in ("", "و", "ف")
        for k, i in (
            ("يحي", "4"),
            ("تحي", "4"),
            ("احيي", "4"),
            ("نحي", "4"),
            ("امت", "3"),
            ("يمت", "3"),
            ("تمت", "3"),
            ("نمت", "3"),
        )
        for o in ("", "كم", "ك", "هم", "ها", "ه", "ني", "نا")
    }
)
GROUPS = {
    "raw": PLAIN,
    "rivers": AR,
    "mixed": LIQ,
    "verbs": VERB,
    "names": FORM,
    "intellect": noun_forms(
        ("فؤاد فواد افئدة افئده", "عقل عقول", "نفس نفوس انفس", "جسم جسد اجساد اجسام")
    ),
    "heart": noun_forms(
        (
            "فؤاد فواد افئدة افئده قلب قلوب دل",
            "عقل عقول خرد",
            "نفس نفوس انفس جان",
            "جسم جسد اجساد اجسام تن بدن پيكر",
        )
    ),
    "spirit": noun_forms(
        (
            "فؤاد فواد افئدة افئده قلب قلوب دل",
            "روح ارواح روان",
            "نفس نفوس انفس جان",
            "جسم جسد اجساد اجسام تن بدن پيكر",
        )
    ),
    "devotions": ALIASES["devotions"],
}
PRE = {"من", "ومن", "فمن"}
RIVER = {
    pre + base
    for pre in ("", "ال", "ب", "بال", "و", "وال", "ف", "فال")
    for base in ("نهر", "انهار", "نهرا", "انهر")
}


def threes(x, items):
    w = x.w
    for at in range(len(items) - 2):
        frag = items[at : at + 3]
        ps, labels = zip(*frag)
        i, j = ps[0], ps[-1]
        if len(set(labels)) != 3 or j - i >= 80:
            continue
        skip = next(iter(set("1234") - set(labels)))
        if any(i - 40 <= p <= j + 40 and k == skip for p, k in items):
            continue
        prep = all(p > 0 and w[p - 1] in PRE for p in ps)
        river = sum(p > 1 and w[p - 2] in RIVER and w[p - 1] in PRE for p in ps)
        immediate = all(
            0 < b - a <= 12 and not any(t in PRE for t in w[a : b - 1]) for a, b in zip(ps, ps[1:])
        )
        prev = next((q for q in range(i - 2, max(i - 14, -1), -1) if w[q] in PRE), None)
        prior = prev + 1 if prep and prev is not None and immediate else None
        from comparison import quantity

        val = quantity(w[prior], False) if prior is not None else None
        yield [
            x.key,
            skip,
            "".join(labels),
            x.refs(ps),
            river,
            int(prep),
            int(prep and immediate),
            x.loc(prior) if prior is not None else "",
            w[prior] if prior is not None else "",
            val[2] if val else "",
            val[1] if val else "",
            " ".join(w[p] for p in ps),
        ]


def inspect(x, name, group, markers, rows, pairs, counts):
    w = x.w
    recognized = []
    modes = (True, False) if name in ("verbs", "names") else (True,)
    for collapse in modes:
        tag = name if collapse else name + "_literal"
        for order, ps in frames(group, 4, 80, collapse):
            if len(set(order)) < 4:
                continue
            a, b = ps[0], ps[-1]
            dots = [p for p in range(max(0, a - 100), a) if DOT.fullmatch(w[p])]
            sense = motion(x, a, b, markers, 100)
            rows.append(
                [
                    x.key,
                    tag,
                    order,
                    x.refs(ps),
                    b - a + 1,
                    distance(ps),
                    " ".join(w[p] for p in ps),
                    x.refs(dots),
                    *sense,
                ]
            )
            counts[x.author + "/" + tag + "/80"][order] += 1
            if b - a < 35:
                counts[x.author + "/" + tag + "/35"][order] += 1
            if collapse:
                recognized.append((a, b, order, ps))
    for z, (a, b, o, p) in enumerate(recognized):
        for c, d, r, q in recognized[z + 1 :]:
            if c - b > 500:
                break
            if c > b:
                pairs.append(
                    [x.key, name, o, r, x.refs(p), x.refs(q), c - b, int(r == o), int(r == o[::-1])]
                )


def main(collection, extra, simple):
    rows, pairs, three = [], [], []
    counts = defaultdict(Counter)
    for x in chain(
        works(collection, extra), (pack("Q." + r, [(1, " ".join(s))]) for r, s in scripture(simple))
    ):
        markers = None
        for name, vocab in [*GROUPS.items(), ("formulas", None)]:
            g = (
                [(i, vocab[t]) for i, t in enumerate(x.w) if t in vocab]
                if vocab
                else list(formulas(x.w))
            )
            if name == "rivers" and len(g) >= 3:
                three.extend(threes(x, g))
            if len(g) < 4 or len({k for i, k in g}) < 4:
                continue
            if markers is None:
                markers = {i: s for i, t in enumerate(x.w) if (s := cue(t))}
            inspect(x, name, g, markers, rows, pairs, counts)
    table(
        "acts.csv",
        "id family order positions width gaps words points nearest before internal after",
        rows,
    )
    table("repeated.csv", "id family order next first second distance same reverse", pairs)
    table(
        "three-rivers.csv",
        "id missing order positions rivers min adjacent preceding word h1 h0 terms",
        three,
    )
    save("acts.json", {key: {k: v[k] for k in GRID} for key, v in counts.items()})
    print(len(rows), len(pairs), len(three))


if __name__ == "__main__":
    main(*sys.argv[1:])
