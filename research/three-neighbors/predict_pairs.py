"""Pass 1. Record positions and predicted names without looking up any name pair."""

import json
from collections import Counter
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "seven-signs"))
from roster import c, normalized  # noqa: E402
from passages import raw_rows  # noqa: E402

G3 = re.compile(r"مثلث|تثلي[ثت]|سهگوش|سهضلعي")
G4 = re.compile(r"مربع|تربيع|چهارگوش|چهارضلعي")
PLAIN = r"[وف]?(?:[بكل]|لل)?(?:ال)?"
THREE = re.compile(PLAIN + r"(?:ثلا?ث(?:[ةهت]|ا|ي|ين|ي[ةهت])?|سه|سهگانه|3)")
FOUR = re.compile(PLAIN + r"(?:اربع(?:[ةهت]|ا|ي|ي[ةهت])?|چهار|چار|چهارگانه|4)")
SEVEN = re.compile(PLAIN + r"(?:سبع(?:[هةت]|ا|ي|ي[ةهت]|ي?ن)?|هفت(?:گانه)?|7)")
AC = re.compile(r"اسم|نام|اسما|حرف|حروف")
FORM = re.compile(r"هيكل|شكل|طلعت|طلع[ةه]|صورت|ذات|صور[هة]")
DIR = re.compile(PLAIN + r"(قبل|بعد|پيش|پس|سابق|لاحق|متقدم|متاخر)(?:ه|ها|هم|از)?")
LINK = re.compile(
    r"(?:ثم|ف?اول[اي]?|ثاني[اي]?|سپس|دوم|نخست|اخير|ابتدا|انتها|يعني|عبارت|مركب|مؤلف|مولف|لابد|قدم|مقدم|مؤخر|موخر)"
)
PREDICT = {"34": "علي محمد", "43": "محمد علي"}
REVERSE = {"بعد", "پس", "لاحق", "متاخر"}
# Base inventory texts in the earlier explicit shape search, plus a known passage
# in the numbered letters and the other previously read shape controls.
OLD = {
    (r["pin"], r["paragraph"])
    for r in json.loads((HERE.parent / "order-clues" / "masked.json").read_text())[
        "pairs"
    ]
}
OLD.update(
    {
        ("BB00003", 1764),
        ("BB00032", 8),
        ("AB00046", 7),
        ("BB00442", 8),
        ("BB00392", 4),
        ("BH00335", 11),
        ("BH00076", 1),
    }
)


# Additional coordinates cited by earlier project notes. A zero flag only means
# the coordinate passed this finite exposure screen.
OLD.update(
    {
        ("BB00067", 18),
        ("BB00032", 26),
        ("BB00047", 44),
        ("BB00016", 13),
        ("BB00225", 4),
        ("BB00047", 14),
        ("BB00067", 28),
        ("BB00373", 2),
        ("BH01964", 3),
        ("BB00012", 250),
        ("BB00657", 20),
        ("BB00061", 14),
        ("BB00175", 14),
        ("BB00105", 13),
        ("BB00023", 62),
        ("BB00001", 1431),
        ("BB00014", 189),
        ("BB00001", 1432),
        ("BB00020", 152),
        ("BB00035", 147),
        ("BB00067", 26),
        ("BB00075", 38),
    }
)


def signals(w):
    for j, u in enumerate(w):
        if G3.search(u):
            yield j, j, 3, "shape"
        elif G4.search(u):
            yield j, j, 4, "shape"
        elif THREE.fullmatch(u) or FOUR.fullmatch(u):
            val = 3 if THREE.fullmatch(u) else 4
            if j + 1 < len(w) and w[j + 1].startswith(("گوش", "ضلعي")):
                yield j, j + 1, val, "shape"
            else:
                yield j, j, val, "digit" if u[-1].isdigit() else "word"


def pairs(k, p, w):
    spots = list(signals(w))
    for n, (a, b, x, xf) in enumerate(spots):
        for i, j, y, yf in spots[n + 1 :]:
            gap = i - b - 1
            if gap > 48:
                break
            if x == y or gap < 0:
                continue
            middle = w[b + 1 : i]
            near = w[max(0, a - 24) : j + 25]
            seven = any(SEVEN.fullmatch(v) for v in near)
            ac = any(AC.search(v) for v in near)
            form = any(FORM.search(v) for v in near)
            if gap > 8 and not (ac and seven):
                continue
            cues = [m[1] for v in middle if (m := DIR.fullmatch(v))]
            comp = any(LINK.fullmatch(v) for v in middle)
            # A mixed/ambiguous literal direction is not an order forecast.
            cat = (
                "explicit"
                if len(cues) == 1
                else "ambiguous"
                if cues
                else "sequence"
                if comp
                else "printed"
            )
            way = f"{x}{y}"
            if len(cues) == 1 and cues[0] in REVERSE:
                way = way[::-1]
            guess = PREDICT[way] if cat != "ambiguous" else ""
            yield dict(
                pin=k,
                p=p,
                first=a + 1,
                last=j + 1,
                form1=xf,
                form2=yf,
                gap=gap,
                order=way,
                category=cat,
                direction=" ".join(cues),
                seven=int(seven),
                name_or_letter=int(ac),
                figure=int(form),
                old=int((k, p) in OLD),
                prediction=guess,
            )


def mask(base, folder, out):
    h = []
    ticks = Counter()
    for k, rows in raw_rows(base, folder):
        for p, s in rows:
            txt = normalized(s)
            if not any(f in txt for f in ("ربع", "چار", "چهار", "4", "تربيع")):
                continue
            for r in pairs(k, p, txt.split()):
                ticks[k[:2], r["category"], r["gap"] <= 8] += 1
                h.append(r)
    c.write(out / "blind.csv", h)
    print(len(h), "pairs", dict(sorted(ticks.items())))
    return h


if __name__ == "__main__":
    mask(*map(Path, sys.argv[1:]), HERE)
