"""A second way to make 161. See qadr-plan.md. No omitted openings and no free spelling changes."""

from itertools import permutations
from collections import Counter, defaultdict
import sys, re
from positions import val
from stage import read
from number_lookup import write
from kawthar import load, data, KEYS

# Normalization already handles Persian and Arabic kaf, ya, hamzated alif and marks.
# Keep references to shared words outside the strong screen, including أَنزلناه
# in other quotations. A bare قدر is too polysemous to be a sura title.
PREF = r"(?<!\S)(?:[وفبكل]\s*){0,2}(?:ال\s*)?"
TITLE = PREF + r"(?:سور(?:ه|ة|ت|تي|تين|تا)|تفسير|شرح)\s*(?:ال)?"
PATTERNS = {
    "97": {
        "title": TITLE + r"(?:قدر|انا\s*انزلن[ا]?ه|ليلة\s*القدر)",
        "first": PREF + r"انا\s*انزلن[ا]?ه",
        "second": PREF + r"انزلن[ا]?ه",
        "rest": PREF + r"ليل[ةه]\s*(?:ال)?قدر",
    },
    "108": {
        "title": TITLE + r"(?:كوثر|انا\s*اعطين[ا]?ك)",
        "first": PREF + r"انا\s*اعطين[ا]?ك",
        "second": PREF + r"اعطين[ا]?ك",
        "rest": PREF + r"كوثر",
    },
    "112": {
        "title": TITLE + r"(?:اخلاص|توحيد|قل\s*هو\s*الله)",
        "first": PREF + r"قل\s*هو\s*الله(?:\s*احد)?",
        "joined": PREF + r"قل\s*(?:و\s*)?الله",
        "rest": PREF + r"الله\s*الصمد",
    },
}
MATH = {
    "number": "عدد|اعداد|عده|عدة|عدت|حساب|ابجد|هجاي|هجائي|شماره|شمارش|ارقام|رقم|مقدار|سي ?و ?پنج|خمس[ةه]? ?و ?ثلا?ث",
    "letter": "حرف|حروف|احرف|حروفي|الفبا",
    "operation": "قسمت|تقسيم|بدل|ناقص|تفريق|نقص|طرح|تطرح|كم كن|كسر|كاستن|منها كن|اضاف|زايد|زائد|جمع|تنقيص|اسقاط|تجزي|ساقط|انداز|منقسم|تجريد",
    "equal": "طبق|تطابق|يطابق|مطابق|تساوي|مساوي|معادل|برابر|ميزان|موافقت|موافق|متساوي",
}


NAMED = "BB00075 BB00559 BH00512 BB00176 BB00007 BB00687 BH00134".split()


def text_screen(cache):
    pattern = {
        tag: {i: re.compile(p + r"(?=\s|$)") for i, p in codes.items()}
        for tag, codes in PATTERNS.items()
    }
    math = {i: re.compile(p) for i, p in MATH.items()}
    evidence = defaultdict(lambda: defaultdict(dict))
    paragraphs = defaultdict(dict)
    for k, p, s in read(cache):
        paragraphs[k][p] = s
        if not any(
            t in s for t in ("قدر", "انزلن", "كوثر", "اعطين", "قل", "صمد", "توحيد", "اخلاص")
        ):
            continue
        for tag, u in pattern.items():
            a = [name for name, pat in u.items() if pat.search(s)]
            if a:
                evidence[k][tag][p] = a

    def strong(ch, a):
        if "first" in a or "title" in a:
            return True
        return (
            (ch == "97" and "second" in a and "rest" in a)
            or (ch == "108" and "second" in a and "rest" in a)
            or (ch == "112" and "rest" in a)
        )

    signals = defaultdict(Counter)
    pairs = []
    works = []
    for k, d in evidence.items():
        for tag, ix in list(d.items()):
            for x in ix.values():
                signals[k[:2] + "." + tag].update(x)
        for other in ("108", "112"):
            z = [(ch, [p for p, a in d[ch].items() if strong(ch, a)]) for ch in ("97", other)]
            if all(pp for ch, pp in z):
                works.append([k, other, z[0][1], z[1][1]])
            for i, a in d["97"].items():
                for j in range(max(1, i - 2), i + 3):
                    if j not in d[other]:
                        continue
                    b = d[other][j]
                    words = " ".join(
                        paragraphs[k].get(n, "")
                        for n in range(max(1, min(i, j) - 2), max(i, j) + 3)
                    )
                    here = " ".join(
                        paragraphs[k].get(n, "") for n in range(min(i, j), max(i, j) + 1)
                    )
                    pairs.append(
                        dict(
                            k=k,
                            x=i,
                            y=j,
                            b=other,
                            refs=[a, b],
                            strong=strong("97", a) and strong(other, b),
                            indicators=[t for t, r in math.items() if r.search(here)],
                            around=[t for t, r in math.items() if r.search(words)],
                        )
                    )
    return dict(
        screen=signals,
        whole_works=works,
        pairs=pairs,
        by_title={k: dict(evidence[k]) for k in NAMED},
    )


def after_ana(q, v, first):
    inp = []
    for k, w in q.items():
        if first and not k.endswith(".1"):
            continue
        if len(w) >= 2 and w[0] == "انا":
            inp.append((k, w[1], v[k][1]))
    values = defaultdict(list)
    d = val("انا")
    for (k, t, x), (j, u, y) in permutations(inp, 2):
        values[d + x - y].append([k, j, t, u])
    shifts = [len(values.get(i, [])) for i in range(101)]
    bins = []
    for margin in range(6):

        def hits(i):
            return sum(len(values.get(i + n, [])) for n in range(-margin, margin + 1))

        target = hits(35)
        bins.append(
            dict(
                margin=margin,
                pairs=target,
                other_shifts_at_least=sum(hits(i) >= target for i in range(1, 101) if i != 35),
                zero=hits(0),
            )
        )
    return dict(
        n=len(inp),
        starts=inp if first else None,
        by_key=shifts,
        primary_near={t: values.get(t, []) for t in range(30, 41)} if first else None,
        counts=bins,
    )


def openings(v):
    vers = Counter(k.split(".")[0] for k in v)
    small = [a for a, n in vers.items() if n <= 5]
    out = {}
    for label, universe in [("short", small), ("all", list(vers))]:
        report = {}
        for gap in (1, 2):
            n = 0
            events = 0
            hitcounts = {t: Counter() for t in KEYS}
            for a, b in permutations(universe, 2):
                source = v[a + ".1"]
                answers = v[b + ".1"]
                n += 1
                events += max(len(source) - gap, 0)
                found = Counter()
                for i in range(len(source) - gap):
                    for key in KEYS:
                        val = source[i] + source[i + gap] - key
                        if val in answers:
                            found[key] += 1
                            hitcounts[key]["target_occurrences"] += answers.count(val)
                for key in KEYS:
                    hitcounts[key][found[key]] += 1
            report[gap] = dict(
                chapter_pairs=n,
                position_pairs=events,
                by_hits={t: dict(counter) for t, counter in hitcounts.items()},
            )
        out[label] = report
    detailed = []
    for a, b in permutations(("97", "108", "112"), 2):
        src = v[a + ".1"]
        for i in range(len(src)):
            for j in range(i + 1, len(src)):
                for key in KEYS:
                    ans = src[i] + src[j] - key
                    for h, m in enumerate(v[b + ".1"]):
                        if abs(m - ans) <= 5:
                            detailed.append([a, b, i + 1, j + 1, key, h + 1, ans, m - ans])
    return dict(controls=out, close=detailed)


def run(main, uth, full, cache):
    out = {"text": text_screen(cache)}
    for f, p, kind in [(main, full, "simple"), (uth, uth, "uthmani")]:
        q, r = load(f, p, kind)
        v = data(q, r, False, "written")
        out[kind] = dict(
            values={k: v[k] for k in ("97.1", "108.1", "112.1")},
            after=after_ana(q, v, True),
            all_verses=after_ana(q, v, False),
            openings=openings(v),
        )
    return out


if __name__ == "__main__":
    write(run(*sys.argv[1:5]), sys.argv[5])
