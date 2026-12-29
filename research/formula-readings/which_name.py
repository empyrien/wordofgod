"""Fresh test of three image and phrase associations.
python3 -B which_name.py RAW OLDER OUT PRIVATE
"""

import re
import sys
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from pathlib import Path

from four_given import PANELS, books
from numeral_advice import write
from qa.qapairs import key

MATERIALS = {
    "ruby": r"ياقوت[هتي]?",
    "pearl": r"لال[يئء]|لال[يئ]ي|ل[ؤو]ل[ؤويئء][اهيت]?|دره|درت|درر|مرواريد[ي]?",
    "diamond": r"الماس[اهي]?|ماس[هي]?",
    "gold": r"ذهب[اي]?|زر[ي]?|طلا[ي]?",
}
NAMES = {
    "high": ("العلي", "الاعلي"),
    "great": ("الاكبر", "الابهي"),
    "full": ("الاتم", "الاقدم", "الاوفي"),
}
BLOCK = {"BH00064", "BH00367", "BH01310"}
PRE = "[وف]?[بلك]?(?:ال|ل)?"
PAT = {k: re.compile(PRE + "(?:" + v + ")$") for k, v in MATERIALS.items()}
CODA = "(?:ه|ك|ها|نا|كم|هم|هن|هما|ي)?"
CUES = {
    k: re.compile(PRE + "(?:" + v + ")" + CODA + "$")
    for k, v in {
        "name": "اسم|اسما[ءيئ]|نام",
        "mention": "ذكر|ياد",
        "praise": "حمد|ثناء|ثنا|مدح|تسبيح|تمجيد|ستايش",
    }.items()
}


@cache
def tag(x):
    s = key(x)
    a = [k for k, p in PAT.items() if p.fullmatch(s)]
    b = [k for k, p in CUES.items() if p.fullmatch(s)]
    return s, a, b


def digest(t):
    return sha256(" ".join(t).encode()).hexdigest()


def run(raw, older, o, d):
    for q in o, d:
        q.mkdir(parents=True, exist_ok=True)
    cases = []
    read = []
    signals = []
    pairs = []
    counts = Counter()
    separate = Counter()
    for p, f, l, w, ref in books(raw, older):
        g = p[:2]
        panel = "observed" if p in BLOCK else "rest"
        info = list(map(tag, w))
        ss = [x[0] for x in info]
        mats = defaultdict(list)
        haz = defaultdict(list)
        for j, (x, a, c) in enumerate(info):
            for k in a:
                mats[ref(j), k].append(j)
            for k, pat in NAMES.items():
                if x not in (pat[0], "و" + pat[0], "ف" + pat[0]):
                    continue
                h = j + len(pat) - 1
                if h >= len(w) or ref(j) != ref(h) or tuple(ss[j + 1 : h + 1]) != pat[1:]:
                    continue
                cue = set(
                    z for i in range(max(j - 4, 0), j) if ref(i) == ref(j) for z in info[i][2]
                )
                yes = int(bool(cue & {"name", "mention"}))
                haz[ref(j), k].append((j, h, yes))
                signals.append([p, ref(j), j + 1, k, yes, panel])
        for (b, m), ix in sorted(mats.items()):
            near = {
                n for i in ix for n in range(max(0, i - 24), min(len(w), i + 25)) if ref(n) == b
            }
            flags = set(k for i in near for k in info[i][2])
            single = int(any(z in {"الاعلي", "الابهي", "الاوفي"} for z in (ss[i] for i in near)))
            group = (g, panel, m)
            counts[group, "total"] += 1
            for z in CUES:
                counts[group, z] += int(z in flags)
            counts[group, "any"] += int(bool(flags))
            counts[group, "one"] += single
            for k in NAMES:
                hits = [
                    (min(abs(i - j), abs(i - h)), j, h, i, yes)
                    for j, h, yes in haz[b, k]
                    for i in ix
                    if i != j and min(abs(i - j), abs(i - h)) <= 24
                ]
                exact = [t for t in hits if t[-1]]
                if hits:
                    counts[group, k] += 1
                if exact:
                    separate[group, k] += 1
                for dist, j, h, i, q in sorted(hits):
                    neartext = w[max(0, min(i, j) - 9) : max(i, h) + 10]
                    cases.append(
                        [p, f, b, panel, m, k, i + 1, j + 1, h + 1, q, dist, w[i], digest(neartext)]
                    )
                    read.append([p, b, panel, m, k, q, dist, " ".join(neartext)])
            for i in ix:
                lo = max(0, i - 24)
                hi = i + 25
                pairs.append([p, b, panel, m, i + 1, w[i], digest(w[lo:hi])])
    head = list(CUES) + ["any", "one"] + list(NAMES)
    totals = []
    for g in PANELS:
        for panel in ("rest", "observed"):
            for m in MATERIALS:
                grp = g, panel, m
                if not counts[grp, "total"]:
                    continue
                totals.append(
                    [
                        *grp,
                        counts[grp, "total"],
                        *[counts[grp, t] for t in head],
                        *[separate[grp, k] for k in NAMES],
                    ]
                )
    write(
        o,
        "gem-counts",
        "panel split material paragraphs name mention praise any single high great complete high_named great_named complete_named",
        totals,
    )
    write(o, "gem-words", "work paragraph split material position form sha256", pairs)
    write(o, "gem-names", "work paragraph position label named split", signals)
    write(
        o,
        "gem-links",
        "work family paragraph split material label at first last named distance word sha256",
        cases,
    )
    write(d, "gem-review", "work para split material label named distance phrase", read)
    for p, kind, t in [
        ("BH00367", "ruby", "high"),
        ("BH00064", "ruby", "high"),
        ("BH00064", "pearl", "great"),
        ("BH00064", "diamond", "full"),
    ]:
        assert any(q[0] == p and q[4:6] == [kind, t] for q in cases), (p, kind, t)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
