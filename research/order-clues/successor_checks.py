"""Score the locked word predictions on the unaltered base texts.
For manuscript readings and what was seen before prediction see successors.md.
No editorial changes, token insertions, or stemming are used here.
"""

from collections import Counter, defaultdict
from itertools import permutations
import sys
from nine_frame import books
from number_lookup import write
from successors import GO, END, seq, positions, leading


HOUR = ("الي", "اخر", "الذي", "لا", "اخر", "له")
NAMES = (
    ("علي", "محمد"),
    ("علي", "ومحمد"),
    ("محمد", "رسول", "الله"),
    ("محمد",),
    ("عيسي",),
    ("روح",),
    ("موسي",),
)
OPPOSITES = [
    ("قبل", "بعد"),
    ("فوق", "تحت"),
    ("يمين", "شمال"),
    ("امام", "خلف"),
    ("ظاهر", "باطن"),
    ("خارج", "داخل"),
]
PAIRS = {x: y for a, b in OPPOSITES for x, y in ((a, b), (b, a))}
THREE = ("ثم", "في", "يوم")
AFTER = "بعد"
BEFORE = "قبل"


def contains(w, s):
    return bool(positions(w, s))


def runs(w, side=AFTER, flex=False):
    stop = 0
    for i, t in enumerate(w):
        if i < stop or (leading(t) if flex else t) != side:
            continue
        stop = seq(w, i + 1, side)
        yield i, stop


def marked(w, side, only=()):
    return [[i + 1, j - i] for i, j in runs(w, side) if not only or i + 1 in only]


def quote(w):
    return " ".join(w)


def score(w, forecast):
    expected = forecast.split() if isinstance(forecast, str) else list(forecast)
    obs = list(w[: len(expected)])
    return dict(
        expected=quote(expected),
        seen=quote(obs),
        positions_right=sum(a == b for a, b in zip(expected, obs)),
        exact=expected == obs,
    )


def counting(w):
    v = [(i, j) for i, j in runs(w) if tuple(w[i - 3 : i]) == GO and tuple(w[j : j + 3]) == END]
    indices = [i for i, j in v]
    counts = [j - i for i, j in v]
    start = v[0][0] - 3
    early = w[max(start - 100, 0) : start]
    prefixed = [
        " ".join((a + "من", "يظهر", "من", "بعد") + END)
        for a in "وبلف"
        if contains(early, (a + "من", "يظهر", "من", "بعد") + END)
    ]
    return dict(
        positions=[z + 1 for z in indices],
        order=counts,
        arrangements=len(set(permutations(counts))),
        day=[w[i - 4] == "يوم" for i, j in v],
        strict_prefixes=prefixed,
        unlimited=contains(w[v[-1][1] :], HOUR),
    )


def shared(w1, i, w2, j):
    assert w1[i] == w2[j] == "بعد"
    a = b = 0
    while i > a and j > a and w1[i - a - 1] == w2[j - a - 1]:
        a += 1
    while i + b < len(w1) and j + b < len(w2) and w1[i + b] == w2[j + b]:
        b += 1
    return dict(length=a + b, left=a, through_right=b)


def details(p):
    f = p["BB00005", 705]
    s = p["BB00003", 274]
    m = p["BB00003", 206]
    note = p["BB00003", 208]
    thin = p["BB00003", 1417]
    e = p["BB00003", 557]
    b = p["BH00004", 704]
    k = p["BB00658", 51]
    h = p["BB00063", 12]
    gap = positions(thin, ("بعد", "بعد", "من"))[0]
    fc = "يوم يذكر بعد بعد بعد بعد من يظهره الله جل"
    title = "ثم في يوم بعد بعد من يظهره الله"
    a1 = counting(h)
    a2 = counting(k)
    assert a1["order"] == [2, 2, 3, 4, 4] and a2["order"] == [2, 3, 4]
    assert marked(f, AFTER) == [[68, 1], [81, 2], [94, 2], [111, 4]]
    assert score(s[61:], fc)["exact"] and s[71] != "ارتفاعه"
    assert m[31:38] == [*THREE, AFTER, *END]
    assert b[55] == BEFORE and b[61:63] == [BEFORE] * 2 and b[67:70] == [BEFORE] * 3
    # The first two runs were known. Keep the original off-by-one forecast
    # as well as the corresponding phrases with aligned first words.
    raw = f[81:93]
    return {
        "BB00063.12": dict(
            a1,
            all=marked(h, AFTER, range(90, 162)),
            three=score(h[123:], "وفي يوم من يظهر من بعد بعد بعد من يظهره الله"),
        ),
        "BB00658.51": dict(
            a2,
            all=marked(k, AFTER, range(38, 74)),
            first=score(k[37:], "من يظهر من بعد من يظهره الله"),
            thens=[i + 1 for i in positions(k, ("ثم", "من", "يظهر"))],
        ),
        "BB00003.274": dict(
            all=marked(s, AFTER),
            third=score(s[51:], "يوم يذكر بعد بعد بعد من يظهره الله جل ارتفاعه"),
            fourth=score(s[61:], fc),
            last=score(s[71:], "ارتفاعه"),
            epithets=[s[i - 1] for i in (34, 42, 51, 61, 72)],
            no_next=AFTER not in s[72:],
        ),
        "BB00005.705": dict(
            all=marked(f, AFTER),
            second=score(f[79:], "ظهور بعد بعد من يظهره الله"),
            third=score(f[92:], "ظهور بعد بعد بعد من يظهره الله"),
            literal_copy=score(f[93:], [AFTER] + raw),
            aligned_copy=score(f[93:], [AFTER] + f[80:93]),
            end=contains(f[114:164], HOUR),
            n_remaining=len(f[114:]),
        ),
        "BB00003.206": dict(
            preceding=quote(m[31:38]),
            following=quote(m[38:41]),
            note=score(note[4:], title),
            main_has_insertion=contains(m, tuple(title.split())),
            third=contains(m + note, ("بعد",) * 3),
            heading=quote(p["BB00003", 209][:4]),
        ),
        "BB00003.1417": dict(
            start=gap + 1, missing=score(thin[gap:], "بعد بعد من يظهره الله الي ان ينتهي")
        ),
        "BB00003.557": dict(
            repeated=score(e[13:], "تحت تحت"),
            other_directions={t: t in e[13:33] for t in ("يمين", "شمال", "امام", "خلف")},
            actual=quote(e[4:15]),
        ),
        "BH00004.704": dict(
            all=marked(b, BEFORE),
            full=quote(b[53:71]),
            first_name=contains(b[56:64], NAMES[0]),
            later_moses="موسي" in b[71:131],
            later_four=any(
                contains(b[71:131], (u,) + (BEFORE,) * 4 + ("موسي",))
                for u in ("از", "واز", "فاز")
            ),
        ),
        "BH00123.37": dict(
            flexible=[[i + 1, j - i] for i, j in runs(p["BH00123", 37], BEFORE, True)]
        ),
        "BH.shared": shared(p["BH00004", 61], 38, p["BH00343", 12], 68),
        "BB00175.15": marked(p["BB00175", 15], AFTER),
    }


def following(w, j):
    # Enumerate all forms, including a shorter word embedded in two longer names.
    return [
        (t, x - j + 1)
        for t in NAMES
        for x in range(j, min(len(w), j + 9 - len(t)))
        if w[x] == t[0] and tuple(w[x : x + len(t)]) == t
    ]


def titles(w, i, j, window):
    found = {}
    for title in ["قران", "انجيل", "تورات", "محمد", "عيسي"]:
        found[title] = [
            x - j + 1 if x >= j else x - i
            for x in range(max(0, i - window), min(len(w), j + window))
            if w[x] == title
        ]
    return found


def spatial(k, w, at, totals, examples):
    # Exact opposing word after a conjunction, or single vs. doubled pair.
    # Test separately when an attached conjunction or b- introduces the first.
    stop = 0
    for i, t in enumerate(w):
        x = t if t in PAIRS else t[1:] if t[:1] in ("ب", "و", "ف") else ""
        if x not in PAIRS or i < stop:
            continue
        j = seq(w, i + 1, x)
        stop = j
        g = k[:2] + "." + x
        double = j - i > 1
        totals[g]["repeated" if double else "single"] += 1
        if j == len(w):
            continue
        b = j + 1 if w[j] in ("او", "ام", "ثم", "يا", "و") else j
        if b >= len(w):
            continue
        y = w[b] if w[b] in PAIRS else leading(w[b])
        if y == PAIRS[x]:
            v = seq(w, b + 1, y) - b
            totals[g][("many" if double else "one") + "." + ("many" if v > 1 else "one")] += 1
        if double:
            examples.append(
                dict(
                    loc=[k, *at(i)],
                    pair=x,
                    form=t,
                    n=j - i,
                    opposite=PAIRS[x],
                    actual=quote(w[j : j + 4]),
                    right=y == PAIRS[x] and b + 1 < len(w) and w[b + 1] == y,
                )
            )


def additional(k, w, at, para, qr, continuity):
    if k == "BB00005":
        j = next(i for i in range(len(w)) if at(i) == (705, 114)) + 1
        continuity["50_after"] = contains(w[j : j + 50], HOUR)
    if k in ("BH00004", "BH00101", "BH06739"):
        n = 704 if k == "BH00004" else 19 if k == "BH00101" else 4
        off = 62 if n == 704 else 26 if n == 4 else 1 + para[k, n].index("كليم")
        j = next(i for i in range(len(w)) if at(i) == (n, off))
        if n == 704:
            early = w[j - 60 : j]
            continuity["name_offsets"] = [z - 60 for z in positions(early, ("علي", "محمد"))]
            continuity["single_az_offsets"] = [
                z - 60 for z in positions(early, ("از", "قبل")) if early[z + 2 : z + 3] != ["قبل"]
            ]
        elif n == 19:
            continuity["next_40"] = {
                t: [z + 1 for z, q in enumerate(w[j + 1 : j + 41]) if t == q]
                for t in ("محمد", "فرقان", "الفرقان", "ابراهيم")
            }
        else:
            continuity["prior_40"] = {
                "first": contains(w[max(0, j - 40) : j], ("اول", "اول")),
                "last": contains(w[max(0, j - 40) : j], ("اخر", "اخر")),
            }
    if k[:2] in ("BB", "BH"):
        for i, t in enumerate(w):
            if t not in ("الاول", "اول", "والاول", "واول", "هو"):
                continue
            keyed = qr[k[:2]]
            if t == "هو" and w[i + 1 : i + 5] == ["الاول", "والاخر", "والظاهر", "والباطن"]:
                keyed["q57.3.prefix"] += 1
                if w[i + 5 : i + 9] == ["وهو", "بكل", "شيء", "عليم"]:
                    keyed["q57.3.whole"] += 1
            if t in ("الاول", "اول", "والاول", "واول"):
                pure = leading(t)
                if t == pure and i and leading(w[i - 1]) == pure:
                    continue
                other = "اخر" if pure == "اول" else "الاخر"
                near = seq(w, i + 1, pure)
                if near < len(w) and leading(w[near]) == other:
                    v = seq(w, near + 1, other)
                    keyed[f"{pure}.{near - i}.{v - near}"] += 1


def evaluate(paths):
    population = defaultdict(Counter)
    name_results = defaultdict(Counter)
    matches = []
    directions = defaultdict(Counter)
    examples = []
    persian = defaultdict(Counter)
    per_case = []
    para = {}
    qr = defaultdict(Counter)
    continuity = {}
    need = dict(
        BH00101=[19],
        BH06739=[4],
        BB00001=[1100],
        BB00003=[206, 208, 209, 274, 557, 1417],
        BB00005=[705],
        BB00658=[51],
        BB00063=[12],
        BH00004=[61, 704],
        BH00123=[37],
        BH00343=[12],
        BB00175=[15],
    )
    for k, w, at in books(paths):
        if k in need:
            for i, t in enumerate(w):
                n, _ = at(i)
                if n in need[k]:
                    para.setdefault((k, n), []).append(t)
        additional(k, w, at, para, qr, continuity)
        spatial(k, w, at, directions, examples)
        if k[:2] not in ("BB", "BH"):
            continue
        for side in [BEFORE, AFTER]:
            for i, j in runs(w, side, True):
                g = f"{k[:2]}.{side}.{j - i}"
                population[g]["initial_any"] += 1
                pure = w[i] == side
                if pure:
                    population[g]["initial_bare"] += 1
                cand = following(w, j)
                if cand:
                    population[g]["opportunities_with_a_name"] += 1
                    if pure:
                        population[g]["bare_opportunities_with_a_name"] += 1
                    for t, x in cand:
                        name_results[g][quote(t)] += 1
                    if j - i > 1:
                        matches.append(
                            dict(
                                loc=[k, *at(i)],
                                cue=w[i],
                                n=j - i,
                                names=cand,
                                text=quote(w[i : j + 8]),
                            )
                        )
                if k == "BB00001":
                    marks = titles(w, i, j, 80)
                    group = f"{side}.{j - i}"
                    persian[group]["n"] += 1
                    for t, b in marks.items():
                        persian[group][t] += int(bool(b))
                    n, z = at(i)
                    if j - i >= 2 and side == BEFORE:
                        issued = titles(w, i, j, 100 if n == 439 else 80)
                        per_case.append(
                            dict(
                                loc=[k, n, z],
                                marks=issued,
                                hundred=[
                                    x - j + 1
                                    for x in range(j, min(len(w), j + 86))
                                    if w[x] == "صد"
                                ],
                            )
                        )
    res = details(para)
    assert res["BH00123.37"]["flexible"] == [[53, 1], [54, 2], [56, 3]]
    b = para["BB00001", 1100]
    s = positions(b, ("فرقان", "همين", "قسم", "بود", "وقبل", "قبل"))[0]
    continuity["BB00001.1100"] = dict(
        phrase=score(b[s - 4 :], "قبل او در نقطه فرقان"),
        actual=quote(b[s - 6 : s + 10]),
        single=marked(b[s - 9 : s + 3], BEFORE),
        point=contains(b[s - 9 : s + 3], ("نقطه", "فرقان")),
        torah="تورات" in b[s + 10 : s + 40],
    )
    return dict(
        fixed=res,
        extra=continuity,
        first_last=qr,
        population=population,
        mentions=name_results,
        double_or_more=matches,
        directions=directions,
        repeated_directions=examples,
        persian_bayan=persian,
        forecasts=per_case,
    )


if __name__ == "__main__":
    result = evaluate(sys.argv[1:4])
    print(len(result["double_or_more"]), len(result["repeated_directions"]))
    write(result, sys.argv[4])
