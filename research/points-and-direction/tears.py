"""Check the textual context of the 260 pair without importing the text of the prayer.
Tables use normalized tokens. Boundaries are inclusive except for Python slices.
"""

from collections import Counter, defaultdict
import itertools
import json
import csv
import re
import sys
from bisect import bisect_left, bisect_right

from voice import all_works
from school import samples
from forecast import brl
from copies import reference
from newer import texts, work
from sources import HERE, save, table
from nine import author, stem, raw_weight
from ladder import HIGH, LOW
from triangle import index, MATCH
from staff import DIR

BODY = "مكر"
ARR = {"".join(x): "".join(str(BODY.index(i) + 1) for i in x) for x in itertools.permutations(BODY)}
LATIN = ["123", "132", "213", "231", "312", "321"]
BASE = index(" ".join(ARR))
P = ("دموع", "عيني")
R = ("حنين", "قلبي")
PAIRS = {P: "E", R: "H"}
EYE_LEFT = index("دموع دمع عبرات عبره عبرة اشك اشكهاي اشكها")
EYE_RIGHT = index(
    "عيني عين عينيي عيناي عينيك عينيه عينا عيناك اعين عيون عيوننا عينك عينه عينيها عيناها اعيني چشمانم چشمم چشم چشمهايم چشمان"
)
HEART_LEFT = index("انين حنين حزن احزان نحيب حسرة حسره شوق انين بكاء صياح ضجيج ناله")
HEART_RIGHT = index("قلبي قلبك قلبه قلوب قلوبنا قلبها فؤادي فوادي قلب فؤاد فواد صدري دلي دلم دل")
EXACT = set(P + R)
SIGHT = {
    "تري": "2S",
    "ترا": "2S",
    "تسمع": "2H",
    "يري": "3S",
    "يسمع": "3H",
    "اري": "1S",
    "اسمع": "1H",
    "نري": "NS",
    "نسمع": "NH",
}
for p in ("ون", "وا", "ين", "ان", "ي", "ن"):
    for v, m in (("تر", "S"), ("ير", "S"), ("تسمع", "H"), ("يسمع", "H")):
        SIGHT.setdefault(v + p, v[0] + p + m)
for p in ("م", "ي", "د", "ند", "يد", "يم", ""):
    for v, m in (
        ("بين", "S"),
        ("ببين", "S"),
        ("ديد", "S"),
        ("ميبين", "S"),
        ("مشاهده", "S"),
        ("شنو", "H"),
        ("بشنو", "H"),
        ("شنيد", "H"),
        ("ميشنو", "H"),
    ):
        SIGHT[v + p] = "F" + p + m
SIGHT = {p + t: k for t, k in SIGHT.items() for p in ("", "و", "ف")}
assert SIGHT["تري"] == "2S" and SIGHT["وتسمع"] == "2H"
assert [raw_weight(v) for v in P + R] == [120, 140, 118, 142]
ROOT_CANDIDATE = re.compile(
    r"^(?:[وف]?(?:(?:[لبك]|بال|كال|لل|ال))?)?(?:مكر(?:الله|وا|نا|ت|تم|ي|ك|ه|ها|هم|كم|كما|هن|ا|تكم|ان|تان|يا|تا|تني|ني|هايش)?|ماكر(?:ين|ون|ان|ة|ه|ات)?|[يتان]مكر(?:ون|وا|ن|ين|ان|ها|هم|نا|ه|ني|ك)?)$"
)
CUES = re.compile(
    "رحم|جود|احسان|شرور|فضل|خدعه|خدعة|كيد|اذي|فعل|اول|اخر|اخير|عكس|اقلب|عكوس|بدل|تبديل|رتب|حرف|ترتيب|قلب"
)
VOL = "typed"


def panels(path, extra, simple, early, schoolpath, volumes, typed, updated):
    for x in itertools.chain(all_works(path, extra, simple, early), samples(schoolpath), brl(volumes)):
        yield author(x), x
    for x in reference(typed):
        yield VOL, x
    with (HERE / "changed.csv").open(encoding="utf8") as f:
        keys = {r["id"] for r in csv.DictReader(f)}
    for k, _, raw in texts(updated, json.loads((HERE / "newer.json").read_bytes())):
        if k in keys:
            x = work(k, raw)
            x.key = "NV-" + k
            yield "NV", x


def near(seq, i, left=20, right=20):
    return seq[bisect_left(seq, i - left) : bisect_right(seq, i + right)]


def variants(t):
    return list(dict.fromkeys([t, stem(t)] + ([t[1:]] if t.startswith(("و", "ف")) else [])))


def overlap(x, seq, panel, rows):
    w = x.w
    for exact in (0, 1):
        r = [(i, name) for i, name, literal in seq if not exact or literal]
        for a, (p, t) in enumerate(r):
            others = [(q, n) for q, n in r if t != n]
            if exact or others:
                rows["echoes"].append(
                    [
                        panel,
                        x.key,
                        exact,
                        t,
                        x.loc(p),
                        w[p],
                        w[p + 1],
                        x.refs([q for q, n in others]),
                        min([abs(q - p) for q, n in others], default=-1),
                    ]
                )
            for q, n in r[a + 1 :]:
                if n == t:
                    continue
                num = [
                    j
                    for j in range(max(0, p - 20), min(len(w), q + 22))
                    if raw_weight(stem(w[j])) == 260
                ]
                d = [w[j] for j in range(max(0, p - 50), p) if DIR.search(w[j])]
                rows["order"].append(
                    [
                        panel,
                        x.key,
                        exact,
                        t + n,
                        x.loc(p),
                        x.loc(q),
                        q - p,
                        " ".join(w[p : p + 2] + w[q : q + 2]),
                        x.refs(num),
                        " ".join(w[j] for j in num),
                        " ".join(d),
                    ]
                )


def verbs(x, ev, panel, rows, stats):
    w = x.w
    for a, i in enumerate(ev):
        p = SIGHT[w[i]]
        for j in ev[a + 1 : a + 9]:
            if j - i > 8:
                break
            q = SIGHT[w[j]]
            if p[:-1] != q[:-1] or p[-1] == q[-1]:
                continue
            group = (
                p[:-1]
                if p[:-1] in ("2", "3", "1", "N")
                else ("persian" if p.startswith("F") else "inflected")
            )
            s = stats[panel + "/verbs/" + group]
            s["frames"] += 1
            u = w[i + 1 : i + 3] + w[j + 1 : j + 3]
            k = [raw_weight(t) for t in u]
            allowed = j - i >= 3 and len(u) == 4 and len(set(u)) == 4
            good = allowed and all(k)
            equal = good and sum(k[:2]) == sum(k[2:])
            s["complete"] += int(allowed)
            s["counted"] += int(good)
            s["equal"] += int(equal)
            if not allowed and group != "2":
                continue
            rows["verbs"].append(
                [
                    panel,
                    x.key,
                    group,
                    p[-1] + q[-1],
                    x.loc(i),
                    x.loc(j),
                    j - i,
                    w[i],
                    w[j],
                    " ".join(u),
                    " ".join(map(str, k)),
                    int(allowed),
                    int(good),
                    int(equal),
                ]
            )


def test(x, panel, stats, rows):
    w = x.w
    ev = []
    ks = []
    named = []
    q = []
    related = []
    s = stats[panel + "/words"]
    s["tokens"] += len(w)
    for i, t in enumerate(w):
        if t in SIGHT:
            ev.append(i)
        if t in BASE:
            ks.append(i)
            s[ARR[BASE[t]]] += 1
        if t in EXACT:
            s[t] += 1
        if t in EYE_LEFT or t in HEART_LEFT:
            if i + 1 < len(w):
                z = w[i + 1]
                tag = (
                    "E"
                    if (t in EYE_LEFT and z in EYE_RIGHT)
                    else "H"
                    if (t in HEART_LEFT and z in HEART_RIGHT)
                    else ""
                )
                if tag:
                    related.append((i, tag, (t, z) in PAIRS))
                    s[tag] += 1
                    s[tag + "_exact"] += int((t, z) in PAIRS)
        if ("مكر" in t or "ماكر" in t) and ROOT_CANDIDATE.fullmatch(t):
            s["narrow_root"] += 1
            q.append(i)
        if raw_weight(stem(t)) == 260:
            named.append(i)
    for i in q:
        for j in range(max(0, i - 20), min(len(w) - 1, i + 20)):
            if j <= i <= j + 1:
                continue
            a, b = [raw_weight(stem(t)) for t in w[j : j + 2]]
            if a and b and 250 <= a + b <= 270:
                s["narrow_" + str(a + b)] += 1
                if a + b == 260:
                    rows["narrow"].append(
                        [panel, x.key, x.loc(i), w[i], x.loc(j), j - i, w[j], w[j + 1], a, b]
                    )
    for i in ks:
        if BASE[w[i]] != "مكر":
            continue
        for j in near(ks, i, 250, 250):
            if j == i:
                continue
            a, b = sorted([i, j])
            z = w[max(0, a - 12) : b + 13]
            t = ARR[BASE[w[j]]]
            s[f"{t}_" + ("F" if i < j else "R") + "_250"] += 1
            rows["moves"].append(
                [
                    panel,
                    x.key,
                    t,
                    x.loc(i),
                    w[i],
                    x.loc(j),
                    w[j],
                    j - i,
                    raw_weight(w[i]),
                    raw_weight(w[j]),
                    " ".join(v for v in z if MATCH.search(v)),
                    " ".join(v for v in z if CUES.search(v) or DIR.search(v)),
                ]
            )
    for i, tag, literal in related:
        if not literal:
            continue
        nn = near(named, i, 20, 21)
        before = [v for v in w[max(0, i - 50) : i] if HIGH.search(v) or LOW.search(v)]
        rows["surround"].append(
            [
                panel,
                x.key,
                tag,
                x.loc(i),
                w[i - 1] if i else "",
                " ".join(w[i + 2 : i + 4]),
                x.refs(nn),
                " ".join(w[j] for j in nn),
                " ".join(before),
            ]
        )
    overlap(x, related, panel, rows)
    verbs(x, ev, panel, rows, stats)


def main(*argv):
    stats = defaultdict(Counter)
    rows = defaultdict(list)
    for panel, x in panels(*argv):
        test(x, panel, stats, rows)
    for name, h in {
        "moves": "panel source arrangement at start to target distance first last technical cues",
        "narrow": "panel source at center where gap first second a b",
        "echoes": "panel source exact tag at first second opposite nearest",
        "order": "panel source exact order first second gap terms at related movement",
        "surround": "panel source tag at before after nearby terms motion",
        "verbs": "panel source person order at to gap a b terms amounts distinct eligible equal",
    }.items():
        table("tears-" + name + (".csv.gz" if name == "order" else ".csv"), h, rows[name])
    save("tears.json", stats)
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
