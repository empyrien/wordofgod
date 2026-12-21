"""Mask the name evidence until each prediction has been made."""

import sys, json, re
from collections import Counter
from pathlib import Path
from itertools import product
from stage import read
from positions import val, screen, COMPONENTS

TRI = re.compile(r"مثلث|تثلي[ثت]|سه ?گوش")
SQR = re.compile(r"مربع|تربيع|چهار ?گوش")
DIR = re.compile(r"^(?:[وفبلك])?(?:ال)?(قبل|بعد|پيش|پس)(?:ه|ها)?$")
MARKERS = dict(
    name="اسم|نام",
    letter="حرف|حروف",
    form="هيكل|شكل|صور[تهة]|صورت",
    day="الاسبوع|الايام|السبت|الاحد|الاثنين|الثلثاء|الاربعاء|الخميس|الجمع[هة]|شنبه",
    question="سائل|سؤال|سئل|سوال|پرس",
    seven="سبع|هفت",
)
PRED = {"34": "علي محمد", "43": "محمد علي"}


def shapes(w):
    out = []
    for j, u in enumerate(w):
        if TRI.search(u):
            out.append((j, j, 3))
        if SQR.search(u):
            out.append((j, j, 4))
        if j and u.startswith("گوش") and w[j - 1] in ("سه", "چهار"):
            out.append((j - 1, j, 3 if w[j - 1] == "سه" else 4))
    return out


def count_options():
    groups = {}
    for k in ["34", "43"]:
        seq = [
            x + " " + y
            for x, y in product(COMPONENTS, repeat=2)
            if str(len(x)) + str(len(y)) == k
        ]
        groups[k] = dict(
            n=len(seq),
            n202=[s for s in seq if val(s.replace(" ", "")) == 202],
            exact_reverse=[" ".join(PRED[k[::-1]].split()[::-1])],
        )
    q = [" ".join(t) for t in product(COMPONENTS, repeat=2) if len("".join(t)) == 7]
    groups["coupled"] = [
        [a, b]
        for a in q
        for b in q
        if screen(a) == "عدم" and screen(b) == "حين" and a.split()[0] == b.split()[1]
    ]
    return groups


def detect(cache):
    pairs = []
    for k, i, t in read(cache):
        if not TRI.search(t) or not SQR.search(t):
            continue
        w = t.split()
        s = shapes(w)
        for n, (a, b, p) in enumerate(s):
            for x, y, q in s[n + 1 :]:
                if p == q:
                    continue
                gap = x - b - 1
                mid = w[b + 1 : x]
                sep = [m.group(1) for u in mid if (m := DIR.fullmatch(u))]
                z = str(p) + str(q)
                if gap > 8:
                    kind = "far"
                elif len(sep) > 1:
                    kind = "ambiguous"
                elif len(sep) == 1:
                    kind = "explicit"
                    if sep[0] in ("بعد", "پس"):
                        z = z[::-1]
                else:
                    kind = "close"
                context = " ".join(w[max(0, a - 20) : y + 21])
                cues = [name for name, phrase in MARKERS.items() if re.search(phrase, context)]
                pairs.append(
                    dict(
                        pin=k,
                        paragraph=i,
                        slot1=a + 1,
                        slot2=x + 1,
                        word1=" ".join(w[a : b + 1]),
                        word2=" ".join(w[x : y + 1]),
                        gap=gap,
                        direction=sep,
                        kind=kind,
                        cues=cues,
                        prediction=PRED[z] if kind in ("explicit", "close") else None,
                    )
                )
    return dict(
        options=count_options(),
        counts=Counter(t["pin"][:2] + "_" + t["kind"] for t in pairs),
        paragraphs=len(set((t["pin"], t["paragraph"]) for t in pairs)),
        pairs=pairs,
    )


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(
        json.dumps(detect(sys.argv[1]), ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
