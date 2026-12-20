"""Close duals, explicit ordinals and verse division. Counts include spelling and syntax false positives."""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from names import panel, write, dump
from sources import works
from point_name import LETTER

PREFIX = r"^[وف]?(?:(?:بال|كال|لل|ال|ب|ك|ل))?"


def words(expr):
    return re.compile(PREFIX + "(?:" + expr + ")$").fullmatch


FIRST = words(
    r"اول(?:ي|[يى]ين|تين|ان|تان|ان|ين|يان|يين|يتين|يتان|ون|[ىيهة])?|اثن(?:ان|ين)|اثنت(?:ان|ين)|دو|نخست(?:ين)?"
)
END = words(
    r"اخ(?:ر|ير|ري)(?:[يى]|[ةه]|ين|تين|ان|تان|ون|يين|يان|يتين|يتان)?|پايان|واحد[ةه]?|واحدا|يك|ختم"
)
THIRD = words(r"ثالث[هةا]?|سوم(?:ين)?")
FIVE = words(r"خمس[ةها]?|پنج|خامس[هة]?|هاء")
DUAL = words(
    r"(?:ايت|حرف|اسم|كلمت|لفظ|باب|سطر|شطر|كلم|عدد|نقطت|قسم|شعر|بيت|ركع(?:ت)?|رسم|وجه|جنب|شين|نوع|صورت|طرف|نور|جزء|كلمت|مقام)(?:ين|ان)"
)
AY = words(r"اي[ةه]|ايات|ايت(?:ين|ان)|ايتي|ايتيهما")
DUALFIRST = words(r"اول(?:ين|ان|تين|تان|يتين|يتان|يين|يان)|اثن(?:ين|ان)|اثنت(?:ين|ان)")
DUALLAST = words(r"اخ(?:ر|ير)(?:ين|ان|تين|تان|يتين|يتان|يين|يان)")
FLAGS = words(r"عدد|اعداد|رقم|مراتب|يستمد|يستمدن|نقط[هة]|حساب|هندس[هة]|ابجد|خمسه|خمس|اول|اخر")


def scan(x, rows):
    w = x.w
    if not any(t in LETTER or "ثالث" in t or "خمس" in t or "پنج" in t or "سوم" in t for t in w):
        return
    letters = [(i, LETTER[t]) for i, t in enumerate(w) if t in LETTER]
    for a, (i, v) in enumerate(letters):
        if v not in ("ه", "ب", "ا"):
            continue
        for n in (3, 4):
            sub = letters[a : a + n]
            seq = "".join(q for p, q in sub)
            if len(seq) != n or seq not in ("باب", "هباب", "بها", "اهب"):
                continue
            if any(b[0] - a[0] > 24 for a, b in zip(sub, sub[1:])):
                continue
            j = sub[-1][0]
            ext = w[max(0, i - 24) : j + 25]
            rows["names"].append(
                (
                    x.key,
                    seq,
                    x.refs([k for k, m in sub]),
                    int(x.at[i][0] == x.at[j][0]),
                    sum(bool(AY(t)) for t in ext),
                    " ".join(t for t in ext if FLAGS(t) or DUAL(t) or THIRD(t) or AY(t)),
                )
            )
    for b, t in enumerate(w):
        if not ("ثالث" in t or "سوم" in t or "خمس" in t or "پنج" in t or "خامس" in t or "هاء" in t):
            continue
        family = 212 if THIRD(t) else 251 if FIVE(t) else 0
        if not family:
            continue
        a = max(0, b - 24)
        c = min(len(w), b + 25)
        left = [i for i in range(a, b) if FIRST(w[i]) or DUAL(w[i])]
        right = [i for i in range(b + 1, c) if END(w[i]) or family == 212 and DUAL(w[i])]
        if not left or not right:
            continue
        dual1 = [i for i in left if DUALFIRST(w[i]) or DUAL(w[i])]
        dual2 = [i for i in right if DUALLAST(w[i]) or DUAL(w[i])]
        pure = int(bool(dual1) and (family == 251 or bool(dual2)))
        if not pure and not any(AY(v) for v in w[a:c]) and not any(i in LETTER for i in w[a:c]):
            continue
        i = (dual1 or left)[-1]
        j = (dual2 or right)[0] if family == 212 else right[0]
        local = w[a:c]
        rows["words"].append(
            (
                panel(x),
                family,
                x.key,
                x.refs([i, b, j]),
                w[i],
                w[b],
                w[j],
                pure,
                int(x.at[i][0] == x.at[j][0]),
                sum(bool(AY(z)) for z in local),
                "".join(LETTER.get(z, "") for z in local),
                " ".join(
                    z
                    for z in local
                    if FLAGS(z) or DUAL(z) or AY(z) or DUALFIRST(z) or DUALLAST(z) or THIRD(z)
                ),
            )
        )


def main(collection):
    rows = defaultdict(list)
    for x in works(Path(collection)):
        scan(x, rows)
    write("groups-of-five.csv", "work labels refs same_p verses markers", rows["names"])
    write(
        "duals.csv",
        "author family work refs first middle last dual same_p verses letters nouns",
        rows["words"],
    )
    dump(
        "group-counts.json",
        {
            a: dict(
                names=Counter(r[1] for r in rows["names"] if r[0].startswith(a)),
                candidates=Counter(r[1] for r in rows["words"] if r[0] == a),
                dual=Counter(r[1] for r in rows["words"] if r[0] == a and r[7]),
                dual_verse=Counter(r[1] for r in rows["words"] if r[0] == a and r[7] and r[9] >= 2),
            )
            for a in ("BB", "BH")
        },
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
