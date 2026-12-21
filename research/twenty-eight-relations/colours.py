"""The letter counts, names of colours and associated words are separate tests.
Do not collapse two occurrences into one without retaining the exact words."""

from collections import Counter, defaultdict
from itertools import chain, groupby
from pathlib import Path
import re
import sys
from names import write, dump
from sources import works
from school import samples
from directions import cue, ALIASES

PRE = ("", "و", "ف", "ب", "وب", "فب", "ل", "ول", "فل", "ك", "وك")
Q = "1234"


def index(arr, postfixes=("",)):
    d = {}
    for i, ws in enumerate(arr, 1):
        for w in ws.split():
            for p in PRE:
                for a in ("", "ال"):
                    for s in postfixes:
                        pre = p + ("ل" if p.endswith("ل") and a else a)
                        d[pre + w + s] = str(i)
    return d


AR = ("ابيض بيضاء بيضه", "اصفر صفراء صفره", "اخضر خضراء خضره", "احمر حمراء حمره")
FA = ("سفيد سپيد", "زرد", "سبز", "قرمز سرخ")
# previous lookup retained; a separate sensitivity run for abstract nouns and spellings.
COL = index(AR) | index(FA)
ADDED = index(("بيضة بياض ابيضا", "صفرة اصفرار اصفرا", "خضرة اخضرارا اخضرا", "حمرة احمرار احمرا"))
REALMS = index(("لاهوت", "جبروت", "ملكوت", "ناسوت"))
FAC = index(
    (
        "فواد فؤاد افئده افئدة قلب قلوب دل",
        "روح ارواح",
        "نفس انفس نفوس",
        "بدن جسد جسد اجساد جسم اجسام بدن تن",
    ),
    ("", "ك", "ه", "هم", "هن", "ت", "ش", "نا"),
)
INT = index(("عقل عقول خرد",), ("", "ك", "ه", "هم", "هن", "ت", "ش", "نا"))
ACTIONS = index(("تسبيح تسبيحا", "تحميد تحميدا", "توحيد توحيدا تهليل تهليلا", "تكبير تكبيرا"))
DEV = ACTIONS.copy()
for p in ("", "و", "ف"):
    for q in ("", "ل", "فلي", "فل", "لت", "لي", "ي", "ت", "لنت", "ن", "تت"):
        for r, s in zip(Q, ("سبح", "حمد", "وحد", "كبر")):
            for suffix in ("", "ن", "ون", "وا", "ان", "نه", "ها", "ونه", "ه", "ين"):
                DEV[p + q + s + suffix] = r
# Nominal colour verbs such as 'kabbir' and other ambiguous uses need manual inspection.
SPECIAL = re.compile(
    "حرير|لباس|لبس|ثوب|ثياب|نور|انوار|رنگ|لون|الوان|ضيا|ضياء|دايره|دائره|دائرة|دايرة|قوس|ركن|اركان|مقام|مراتب|مرتبه|درجات|منزل|نقط|اسما|حرف|حروف|عكس|دوران|رجوع|طلوع|غروب|نزول|صعود"
)
SECRET = {p + q + t for p in PRE for q in ("", "ال") for t in ("سر", "مستسر")}
LINK = {p + u for p in ("", "و", "ف", "ب") for u in ("قبل", "بعد", "پيش", "پس")}


def seq(w, inds):
    return " ".join(w[i] for i in inds)


def sensitive(w):
    return " ".join(t for t in w if cue(t))


def divs(x, labels):
    return [(i, labels[t]) for i, t in enumerate(x.w) if t in labels]


def exact_sequence(z, orders):
    return "".join(orders[t] for t in z if t in orders)


def arc(x, cs, k, side):
    """No skipping a colour. For the preceding window take the nearest eligible action."""
    i = cs[k][0]
    bound = i + side * 41
    if 0 <= k + side < len(cs):
        r = cs[k + side][0]
        if abs(r - i) <= 40:
            bound = r
    lst = [j for j in range(i + side, bound, side) if 0 <= j < len(x.w) and x.w[j] in DEV]
    return lst[0] if lst else None


def label(x, cs, k, side):
    pos = [arc(x, cs, j, side) for j in range(k, k + 4)]
    return (
        "".join(DEV[x.w[j]] if j is not None else "-" for j in pos),
        " ".join(x.loc(j) if j is not None else "-" for j in pos),
        " ".join(x.w[j] if j is not None else "-" for j in pos),
    )


def paired(s, out):
    return (
        "missing"
        if "-" in out
        else "forward"
        if s == out
        else "reflected"
        if s.translate(str.maketrans("1234", "4321")) == out
        else "other"
    )


def scan(x, labels, mode, out, counts):
    w = x.w
    cs = divs(x, labels)
    z = "".join(k for i, k in cs)
    counts["records"] += 1
    counts["colours"] += len(cs)
    if not cs:
        return
    counts["with_colour"] += 1
    if mode == "base":
        for k, (i, r) in enumerate(cs):
            if i and w[i - 1] in SECRET:
                out["secret"].append(
                    (
                        x.key,
                        x.loc(i - 1),
                        r,
                        w[i - 1],
                        w[i],
                        z[k + 1 : k + 4],
                        seq(w, range(max(0, i - 3), min(len(w), i + 5))),
                    )
                )
            if k and i - cs[k - 1][0] <= 5:
                a, prev = cs[k - 1]
                mid = w[a + 1 : i]
                if any(t in LINK for t in mid):
                    out["before"].append(
                        (x.key, x.loc(a), x.loc(i), i - a - 1, prev + r, " ".join(w[a : i + 1]))
                    )
        # Enumerate each genuinely maximal four-symbol run on each sign.
        for name, order in [("direct", Q), ("reverse", Q[::-1])]:
            for m in re.finditer(order, z):
                a = cs[m.start()][0]
                b = cs[m.end() - 1][0]
                if b - a >= 150:
                    continue
                t = m.end()
                while t < len(cs) and cs[t][0] - a < 150 and t - m.end() < 3:
                    t += 1
                out["return"].append(
                    (
                        x.key,
                        x.loc(a),
                        name,
                        z[m.start() : t],
                        x.refs([p for p, r in cs[m.start() : t]]),
                        seq(w, [p for p, r in cs[m.start() : t]]),
                    )
                )
        # A run of repeated colours counts once in this auxiliary view only.
        blocks = [(r, list(g)) for r, g in groupby(cs, key=lambda t: t[1])]
        for k in range(len(blocks) - 3):
            chunk = blocks[k : k + 4]
            s = "".join(t[0] for t in chunk)
            if set(s) != set(Q):
                continue
            # Last token of first through first of fourth yields the minimum possible span.
            a, b = chunk[0][1][-1][0], chunk[3][1][0][0]
            if b - a >= 150:
                continue
            positions = [p for r, g in chunk for p, _ in g if a <= p <= b]
            out["compressed"].append(
                (
                    x.key,
                    x.loc(a),
                    x.loc(b),
                    s,
                    exact_sequence(w[a : b + 1], labels),
                    seq(w, positions),
                    sensitive(w[a : b + 1]),
                )
            )
    for k in range(len(cs) - 3):
        s = z[k : k + 4]
        if len(set(s)) != 4:
            continue
        p = [q[0] for q in cs[k : k + 4]]
        a, b = p[0], p[3]
        if b - a >= 150:
            continue
        counts["all4"] += 1
        counts["o" + s] += 1
        after = cs[k + 4 : k + 7]
        follow = "".join(q[1] for q in after)
        local = "".join(q[1] for q in after if q[0] - a < 150)
        if s == Q:
            counts["then" + local] += 1
            for t in ("21", "321", "432"):
                if follow.startswith(t):
                    counts["unbounded" + t] += 1
        first = max(0, a - 40)
        last = min(len(w), b + 41)
        nearby = w[first:last]
        inner = w[a : b + 1]
        flags = " ".join(t for t in nearby if SPECIAL.search(t))
        side_data = []
        for side, pre in ((1, "after"), (-1, "before")):
            d, where, forms = label(x, cs, k, side)
            state = paired(s, d)
            counts[pre + "_" + state] += 1
            side_data.extend((d, state, where, forms))
        out["runs"].append(
            (
                mode,
                x.key,
                x.loc(a),
                x.loc(b),
                b - a + 1,
                s,
                seq(w, p),
                x.refs(p),
                local,
                follow,
                x.refs([j for j, v in after]),
                seq(w, [j for j, v in after]),
                *side_data,
                exact_sequence(inner, ALIASES["elements"]),
                exact_sequence(nearby, ALIASES["elements"]),
                exact_sequence(nearby, FAC),
                " ".join(t for t in nearby if t in INT),
                exact_sequence(nearby, REALMS),
                sensitive(nearby),
                flags,
            )
        )
        if mode == "base":
            for name, idx in [
                ("element", ALIASES["elements"]),
                ("faculty", FAC),
                ("name", REALMS),
                ("devotion", DEV),
            ]:
                found = [j for j in range(first, last) if w[j] in idx]
                if set(idx[w[j]] for j in found) == set(Q):
                    counts["all_" + name] += 1
                    out["links"].append(
                        (
                            x.key,
                            x.loc(a),
                            s,
                            name,
                            seq(w, found),
                            x.refs(found),
                            "".join(idx[w[j]] for j in found),
                            sensitive(nearby),
                        )
                    )


def main(coll, school):
    out = defaultdict(list)
    counts = defaultdict(Counter)
    for x in chain(works(coll), samples(Path(school))):
        if x.key == "BH00267":
            for n in range(12, 17):
                w = [t for t, (p, i) in zip(x.w, x.at) if p == n]
                out["food"].append(
                    (
                        n,
                        *[
                            " ".join(t for t in w if t in lex)
                            for lex in (COL, DEV, REALMS, FAC, ALIASES["elements"])
                        ],
                        sensitive(w),
                    )
                )
        for nm, cl in (("base", COL), ("extended", COL | ADDED)):
            scan(x, cl, nm, out, counts[x.key[:2] + "-" + nm])
    write(
        "colours.csv",
        "mode id start end span order words at next_in_150 next_any next_positions next_words following state_after after_at after_words preceding state_before before_at before_words inner_elements elements faculties intellect realms movement indicators",
        out["runs"],
    )
    write("pigments.csv", "id start order sequence positions words", out["return"])
    write("colour-links.csv", "id start order series words positions sequence movement", out["links"])
    write("colour-words.csv", "id start end order actual words movement", out["compressed"])
    write("colour-before.csv", "id first second intervening pair fragment", out["before"])
    write("colour-secret.csv", "id start rank left right next_three fragment", out["secret"])
    write(
        "colour-food.csv",
        "paragraph colours possible_devotions realm faculty elements movement",
        out["food"],
    )
    dump("colours.json", dict(counts))


if __name__ == "__main__":
    main(*sys.argv[1:])
