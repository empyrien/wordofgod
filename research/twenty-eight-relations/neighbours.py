"""Test an explicit cross on letters and the operational language surrounding the two lines.
Lexical candidates include homographs, conjunctions and false positives. No rule is inferred from proximity.
"""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import chain
import re
import sys

from amounts import LONG, FORMS
from names import dump, write, inputs, panel
from words import afnan
from lines import ROLES, forms, SINGULAR, NUM
from orders import features
from directions import UP, DOWN, DOT
from rectangle import ABC, step, string

SPACE = {
    token: d
    for d, terms in {
        "R": "يمين ايمن يمينها يمينه راست راستش ميمنة ميمنه",
        "L": "يسار ايسر يساره يسارها شمال شماله شمالها يسري ميسرة ميسره چپ چپش",
        "T": "فوق اعلي فوقها فوقه فوقيا فوقاني بالا بالاي زبر",
        "B": "تحت اسفل تحته تحتها تحتاني پايين پائين زير اسفلها اسفله",
    }.items()
    for term in terms.split()
    for token, _ in forms(term)
}
CROSS = {a: a + ABC[i - 1] + ABC[i + 1] + ABC[i + 9] + ABC[i + 18] for i, a in enumerate(ABC[:9])}
NINE = {
    token for t in "تسع تسعة تسعه تسعا تسعا تسعيا تسعا نه نهم نهمين".split() for token, _ in forms(t)
}
LINE = {z for z, v in ROLES.items() if v[0] == "lines"}
SPLIT = re.compile(r"سطر|سطور|اسطر|سطران|سطرين|شطرين|سطري|خطين|سطري|دوسطر")
CIRCLE = re.compile(r"دا[يئ]ر|مدار|تدوير|دوران|مدور|دوا[يئ]ر|محور|دور[هة]|گردش")
TAGS = {
    "take": re.compile("خ[ذد]|ا[خ]ت[ري]|گير|گزي[دن]|بردار|گزين|بگير|اثبت|التقط|التقاط|تثبت"),
    "omit": re.compile(
        "اطرح|طرح|اسقط|يسقط|اسقاط|بيانداز|بيفكن|برانداز|بگذار|احذف|حذف|جاگذار|تجاوز|اترك|تترك|متروك"
    ),
    "number": re.compile(
        "حساب|عدد|هند[س]|استنطاق|ابجد|مراتب|ايق[غع]|حروف|تربيع|ارقام|هندس[هة]|احسب|حرف|ارقام"
    ),
    "letter": re.compile("ابجد|حرف|حروف|هج[ا]|جفر|نظا[ئي]ر|ايق[غع]|اهطم|احست|الفبا|تكسير"),
    "high": re.compile("اعلي|علوي|فوق|بالا|زبر"),
    "low": re.compile("اسفل|سفلي|تحت|پايين|پائين|زير"),
    "up": UP,
    "down": DOWN,
    "points": DOT,
    "equality": re.compile("ساو[يوا]|استوا|متعادل|تساو|برابر|مساو|تعديل|اعتدال"),
    "parity": re.compile("فرد|زوج|افراد|افراد|اوتار|اشفاع|شف[ع]|وتر|طاق|جفت"),
    "partner": re.compile("نظير|نظا[ئي]ر|قرين|قران|مقابل|متقابل|تناظر"),
    "opposite": re.compile(
        "عكس|عكوس|انعك|منقلب|مقلوب|معكوس|وارون|برعكس|تقديم|تاخير|قلبه|تكسي[ر]|المؤخر|الموخر"
    ),
    "circle": CIRCLE,
    "lines": SPLIT,
    "order": re.compile("ترتيب|مرتب|مقدم|مؤخر|موخر|رتبها|ترتب|تقدي|پس از|پيش از|مسلسل"),
    "repeat": re.compile("مرا[تة]|كر[هة]|تكر|كرر|مكرر|تسع|دفعات|دفعه|باره|نهبار|مجددا"),
    "times": re.compile("مرات|كرات|تكر|كرر|مكرر|دفع[اهت]|بار[يه]?$|نهبار|مجددا|^مرة$"),
}
STEP = {
    w: n
    for n, terms in {
        2: "اثنين اثنتين اثنان اثنتان اثني ثاني ثان دو دوم",
        3: "ثلث ثلثه ثلثة ثلاث ثلاثه ثلاثة سه ثلاثا",
        4: "اربع اربعة اربعه اربعا رباع رباعا چهار چهارتا ربع",
        6: "ست ستا ستة سته شش",
        7: "سبع سبعا سبعة سبعه هفت",
    }.items()
    for t in terms.split()
    for w, _ in forms(t)
}
STRICT = {**{w: letter_form[0] for w, letter_form in LONG.items()}, **{c: c for c in ABC}}
BROAD = {**{w: letter_form[0] for w, letter_form in FORMS.items()}, **{c: c for c in ABC}}
# Include definite genitives with contracted article in the expanded screen.
BROAD.update({"لل" + w[2:]: c for w, c in BROAD.items() if w.startswith("ال")})
FORMS5 = {
    s[:5]: name
    for name, s in [
        *((f"step-{k}", string(step(k))) for k in [1, 2, 4, 7, 9, 14]),
        *((f"step-{k}-reverse", string(step(k))[::-1]) for k in [1, 2, 4, 7, 9, 14]),
        ("hijai", "ابتثجحخدذرزسشصضطظعغفقكلمنوهي"),
    ]
}
FORMS4 = {s[:4]: name for s, name in FORMS5.items()}
GROUPS = set(FORMS4) | set(FORMS5)
for c, seq in CROSS.items():
    for t in (seq, seq[::-1], c + seq[3:], (c + seq[3:])[::-1]):
        GROUPS.add(t)
RUN = re.compile("|".join(sorted(GROUPS, key=lambda s: (-len(s), s))))


def nearby(positions, i, r):
    return positions[bisect_left(positions, i - r) : bisect_right(positions, i + r)]


def crossings(x, rows, start, counts):
    w = x.w
    sign = panel(x)
    glyphs = [(i, BROAD[t]) for i, t in enumerate(w) if t in BROAD]
    pos = [z[0] for z in glyphs]
    spaces = [i for i, t in enumerate(w) if t in SPACE]
    circ = [i for i, t in enumerate(w) if t == "حرف" or t == "الحرف" or t == "حروف" or t == "الحروف"]
    for i, t in enumerate(w):
        if len(t) < 3 or len(t) > 31:
            continue
        if t in GROUPS:
            st = t
        elif (
            ("ا" in t or "غ" in t)
            and len(t) >= 4
            and (m := RUN.search(t))
            and (m[0] in FORMS4 or m[0] in FORMS5)
        ):
            st = m[0]
        else:
            continue
        counts["group"] += 1
        start.append(
            (
                sign,
                x.key,
                x.loc(i),
                t,
                st,
                int(t == st),
                FORMS5.get(st, FORMS4.get(st, "cross")),
                features(w, i, i, 15),
            )
        )
    if len(pos) < 2:
        return
    for k, (i, c) in enumerate(glyphs):
        if c not in CROSS:
            continue
        plan = CROSS[c]
        a, b = bisect_left(pos, i - 40), bisect_right(pos, i + 40)
        local = glyphs[a:b]
        chars = {z[1] for z in local}
        vertical = plan[0] + plan[3:]
        complete = set(plan) <= chars
        triple = set(vertical) <= chars
        either = bool(chars & {plan[-1], ABC[27 - ABC.index(c)]})
        si = nearby(spaces, i, 40)
        if not triple and not (either and si):
            continue
        if not triple and not (nearby(circ, i, 40) or w[i] in LONG):
            continue
        same = [(n, d) for n, d in local if x.at[n][0] == x.at[i][0]]
        per = {t for _, t in same}
        strict = {d for j, d in local if w[j] in STRICT and w[j] not in ("و", "ف", "ب", "ك", "ل")}
        # In particular read literal letter-only runs separately.
        trans = "".join(d for _, d in local)
        npos = k - a
        row = trans[npos : npos + 5]
        counts["triples"] += int(triple)
        counts["all_five"] += int(complete)
        counts["strong_triples"] += int(set(vertical) <= strict)
        counts["strong_full"] += int(set(plan) <= strict)
        if not complete and not triple and not si:
            continue
        if sign not in ("BB", "BH", "QA", "SA", "SK", "BRL") and not (
            complete or set(vertical) <= strict
        ):
            continue
        pattern = (
            plan
            if row == plan
            else (
                "first_three"
                if row.startswith(vertical)
                else ("reverse" if trans[max(0, npos - 4) : npos + 1] == plan[::-1] else "")
            )
        )
        info = {s for s in trans if s in plan}
        # Report which types of directions are present even if the referent differs.
        field = "".join(SPACE[w[j]] for j in si)
        rows.append(
            (
                sign,
                x.key,
                x.loc(i),
                w[i],
                c,
                plan,
                "".join(o for o in plan if o in info),
                int(triple),
                int(set(vertical) <= per),
                int(set(vertical) <= strict),
                int(complete),
                int(set(plan) <= per),
                int(set(plan) <= strict),
                field,
                x.refs(si),
                pattern,
                trans,
                x.refs([q[0] for q in local]),
                features(w, i, i, 9),
            )
        )


def language(x, rows, skips, nines, stats):
    w = x.w
    s = panel(x)
    # Broad screen, followed by explicit word and context review.
    sel = [
        i
        for i, t in enumerate(w)
        if t in LINE or t in SINGULAR and any(u in NUM for u in w[max(0, i - 2) : i + 3])
    ]
    nine = [i for i, t in enumerate(w) if t in NINE]
    qty = [i for i, t in enumerate(w) if t in STEP]
    pos = defaultdict(list)
    # Only label terms where one of the constructions is possible.
    if not sel and not nine and not qty:
        return
    for label in TAGS:
        rx = TAGS[label]
        if not sel and label in (
            "up",
            "down",
            "equality",
            "parity",
            "high",
            "low",
            "partner",
            "points",
        ):
            continue
        pos[label] = [i for i, t in enumerate(w) if rx.search(t)]
    for i in sel:
        grp = "dual" if w[i] in LINE else "near-number"
        groups = {}
        for radius in (15, 40, 150):
            groups[radius] = " ".join(k for k, pp in pos.items() if nearby(pp, i, radius))
        z = sorted(
            {
                j
                for k in ("omit", "partner", "letter", "opposite", "parity", "high", "low", "equality")
                for j in nearby(pos[k], i, 150)
            }
        )
        rows.append(
            (s, x.key, x.loc(i), w[i], grp, *groups.values(), x.refs(z), " ".join(w[j] for j in z))
        )
        stats[grp] += 1
    for i in pos["omit"]:
        q = nearby(qty, i, 12)
        if not q:
            continue
        t = nearby(pos["take"], i, 32)
        group = " ".join(
            k
            for k in ("circle", "number", "letter", "lines", "order", "opposite")
            if nearby(pos[k], i, 40)
        )
        if not t and not group:
            continue
        if s not in ("BB", "BH", "QA", "BRL", "SK", "SA") and "letter" not in group:
            continue
        skips.append(
            (
                s,
                x.key,
                x.loc(i),
                w[i],
                x.refs(q),
                " ".join(w[j] for j in q),
                x.refs(t),
                " ".join(w[j] for j in t),
                int(any(t1 > i for t1 in t)),
                group,
            )
        )
        stats["possible_skip"] += 1
    for i in nine:
        # Require actual wording for repetition, not nine by itself.
        times = nearby(pos["times"], i, 15)
        if not times:
            continue
        close = {
            k: nearby(pos[k], i, 150)
            for k in ("omit", "letter", "circle", "lines", "order", "opposite")
        }
        xx = nearby(qty, i, 150)
        qty47 = [j for j in xx if STEP[w[j]] in (4, 7)]
        if not any(close.values()) and not qty47:
            continue
        group = " ".join(k for k, v in close.items() if v)
        z = sorted({j for g in close.values() for j in g})
        nines.append(
            (
                s,
                x.key,
                x.loc(i),
                w[i],
                x.refs(times),
                " ".join(w[j] for j in times),
                x.refs(qty47),
                group,
                x.refs(z),
                " ".join(w[j] for j in z),
            )
        )
        stats["nine_repeat"] += 1


def main(args):
    stats = defaultdict(Counter)
    cross, groups, rows, skips, nines = [], [], [], [], []
    for x in chain(inputs(args[:-1]), afnan(args[-1])):
        s = panel(x)
        if s not in ("BB", "BH", "BRL", "QA", "SA", "SK"):
            continue
        if not x.w:
            continue
        stats[s]["words"] += len(x.w)
        stats[s]["works"] += 1
        crossings(x, cross, groups, stats[s])
        language(x, rows, skips, nines, stats[s])
    write(
        "neighbours.csv.gz",
        "panel id centre token letter model present vertical one_paragraph strong full full_paragraph full_strong directions direction_positions exact_sequence stream places cues",
        cross,
    )
    write("groupings.csv", "panel id at token portion exact group cues", groups)
    write("row-signals.csv", "panel id at token kind tags15 tags40 tags150 positions terms", rows)
    write("skip.csv", "panel id at token numbers amounts actions verbs later_action tags", skips)
    write(
        "nine-times.csv",
        "panel id at token repetitions terms four_seven tags positions markers",
        nines,
    )
    dump("neighbours.json", dict(counts=stats, models=CROSS, headings=FORMS5))


if __name__ == "__main__":
    main(sys.argv[1:])
