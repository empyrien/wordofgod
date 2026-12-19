"""Do opposite gestures predict a change in the order of four spoken acts?"""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import chain
import re
import sys
from voice import all_works
from forecast import brl
from school import samples
from sources import table, save
from nine import author

SET = {"devotions": "1234", "walk": "3456"}
PART = re.compile(
    r"^[وف]?[بكل]?(?:ال)?(?:يد|يدي|يدا|ايدي|يدين|يدان|كف|كفا|كفي|كفين|راس|وجه|وجوه|جبين|جبه[هة]|قامت|رجل|ركبتين|فخذي|فخذ|ذراع|ذراعي|اصبع|اصابع|دست|دستها|دستان|سر|پيشاني|پا|زانو)(?:ك|نا|ه|هم|ها|كم|هما|ي|كما|كن|م|ت|ش|تان|هايتان|هايش|هايت|هايم)?$"
)
DOWN = re.compile(
    r"^(?:[وف]?)(?:[ايتن]?)(?:نزل|خفض|حط|وضع|ضع|طاطي|هوي|رخا|ارخ|القي|نك[س]|پايين|فرود|فرواورد|بيفكن|بگذار|فرونه|پائين|فروبرد)"
)
UP = re.compile(r"^(?:[وف]?)(?:[ايتن]?)(?:رفع|علا|ارفع|بسط|مدد|بالا|بردار|برافراز|بلند|برار|بلندكن)")
BOW = re.compile("^(?:[وف]?)(?:[ايتن]?)(?:سجد|سجود|ركع|ركوع|سجده|سجدة|بنشين|نشست)")
STAND = re.compile(
    "^(?:[وف]?)(?:[ايتن]?)(?:قام|قوم|قائما|انهض|نهض|استقم|قياما|برخيز|بايست|ايستاد|برخاست)"
)
NINE = set("تسع تسعة تسعه تسعا نه".split())
SPEAK = re.compile(
    "^(?:[وف]?)((?:[يت]?قول|قل|تقول|يدعو|ادع|دعاء|الدعاء|صلاه|صلاة|صلي|يصلي|تصل|بگو|نماز|بخوان|اقرا|تلاوة))"
)
FOCUS = ("BH00058", "BH00071", "BH01536", "BB00247")
ACTIONS = {}
for k, roots in enumerate(("سبح حمد هلل كبر قدس مجد".split()), 1):
    for j in ("", "و", "ف"):
        for p in ("", "ن", "ي", "ت", "ا"):
            for end in (
                "",
                "وا",
                "ون",
                "ن",
                "نا",
                "ت",
                "تم",
                "تني",
                "ين",
                "ا",
                "ك",
                "ه",
                "ني",
                "وه",
                "وني",
                "ها",
                "ناه",
                "نني",
            ):
                ACTIONS[j + p + roots + end] = str(k)
NOUN = {
    p + c + a + t + b: str(i)
    for i, g in enumerate(("تسبيح", "تحميد", "تهليل", "تكبير", "تقديس", "تمجيد"), 1)
    for t in g.split()
    for p in ("", "و", "ف")
    for c in ("", "ب", "ل")
    for a in ("", "ال")
    for b in ("", "ا", "ه", "ات", "ك", "نا", "هم", "ي")
}


def formulas(w, i):
    t = w[i]
    if t.startswith(("و", "ف")):
        t = t[1:]
    if t in ("سبحان", "سبحانك"):
        return "1"
    if t in ("الحمد", "حمدا") and w[i + 1 : i + 2] in (["لله"], ["لك"]):
        return "2"
    if t == "لا" and w[i + 1 : i + 3] == ["اله", "الا"]:
        return "3"
    if t == "الله" and w[i + 1 : i + 2] == ["اكبر"]:
        return "4"
    return ""


def scan(x, rows, stats):
    k = author(x)
    w = x.w
    s = stats[k]
    body = []
    direct = []
    acts = []
    nos = []
    prayer = []
    for i, t in enumerate(w):
        a = ACT_TAG.get(t)
        if a:
            acts.append((i, *a))
        elif t.endswith(("سبحان", "سبحانك", "الحمد", "حمدا", "لا", "الله")):
            if d := formulas(w, i):
                acts.append((i, d, "formula"))
        if t in NINE:
            nos.append(i)
        if t.startswith(("س", "ا", "ب", "ت", "ي", "ن", "ق", "ص", "د", "ف", "و")) and SPEAK.search(t):
            prayer.append(i)
        if PART.fullmatch(t):
            body.append(i)
        if BOW.search(t):
            direct.append((i, "D", 1))
        elif STAND.search(t):
            direct.append((i, "U", 1))
        elif UP.search(t):
            direct.append((i, "U", 0))
        elif DOWN.search(t):
            direct.append((i, "D", 0))
    cues = []
    for i, d, indep in direct:
        b = body[bisect_left(body, i - 6) : bisect_right(body, i + 6)]
        if not b and not indep:
            continue
        cues.append((i, d))
        s["motions"] += 1
        if x.key in FOCUS:
            rows["focus"].append([x.key, x.loc(i), d, w[i], x.refs(b), " ".join(w[j] for j in b)])
    changes = []
    for (i, d), (j, e) in zip(cues, cues[1:]):
        if d == e or j - i > 500:
            continue
        s["turns_500"] += 1
        s["turns_250"] += int(j - i <= 250)
        ps = prayer[bisect_left(prayer, i) : bisect_right(prayer, j)]
        nine = nos[bisect_left(nos, i) : bisect_right(nos, j)]
        if nine or x.key in FOCUS:
            then = prayer[bisect_right(prayer, j) : bisect_right(prayer, j + 40)]
            rows["turn"].append(
                [
                    x.key,
                    d + e,
                    x.loc(i),
                    w[i],
                    x.loc(j),
                    w[j],
                    j - i,
                    x.refs(nine),
                    x.refs(ps),
                    x.refs(then),
                ]
            )
        changes.append((i, j, d + e, ps))
    for start, item in enumerate(acts):
        if start + 1 == len(acts):
            break
        pair = acts[start : start + 2]
        token = "".join(e[1] for e in pair)
        i = item[0]
        if token in ("34", "43") and pair[-1][0] - i <= 40:
            s[token] += 1
            if x.key in FOCUS or k == "BH":
                p = [a for a, _, _ in pair]
                rows["pair"].append([x.key, token, x.refs(p), " ".join(w[h] for h in p), p[1] - i])
    for kind in ("all", "noun", "verb", "formula"):
        basis = [(i, v) for i, v, f in acts if kind in ("all", f)]
        for name, ranks in SET.items():
            group = [(i, v) for i, v in basis if v in ranks]
            for j in range(len(group) - 3):
                g = group[j : j + 4]
                a = g[0][0]
                b = g[-1][0]
                order = "".join(k for i, k in g)
                if b - a > 40 or len(set(order)) != 4:
                    continue
                places = [v[0] for v in g]
                before = [(i, d) for i, d in cues if a - 250 <= i < a]
                prior = [(i, h, t) for i, h, t, z in changes if a - 250 <= i < h < a]
                longer = [(i, h, t) for i, h, t, z in changes if a - 500 <= i < h < a and z]
                s[kind + "_" + name + "_" + order] += 1
                if prior:
                    s[kind + "_" + name + "_turned"] += 1
                rows["sets"].append(
                    [
                        x.key,
                        kind,
                        name,
                        order,
                        x.refs(places),
                        " ".join(w[v] for v in places),
                        b - a,
                        " ".join(x.loc(i) + d for i, d in before),
                        " ".join(x.loc(i) + "-" + x.loc(h) + d for i, h, d in prior),
                        " ".join(x.loc(i) + "-" + x.loc(h) + d for i, h, d in longer),
                    ]
                )


ACT_TAG = {**{t: (k, "verb") for t, k in ACTIONS.items()}, **{t: (k, "noun") for t, k in NOUN.items()}}


def main(path, extra, simple, early, schoolpath, volumes):
    rows = defaultdict(list)
    stats = defaultdict(Counter)
    for x in chain(all_works(path, extra, simple, early), samples(schoolpath), brl(volumes)):
        scan(x, rows, stats)
    for key, h in {
        "sets": "source kind group order positions terms gap prior turns_250 prayer_500",
        "focus": "source at direction verb positions following",
        "turn": "source direction at a to b distance nine prayer then",
        "pair": "source direction positions terms gap",
    }.items():
        table("hands-" + key + ".csv", h, rows[key])
    save("hands.json", stats)
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
