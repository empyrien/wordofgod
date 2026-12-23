"""Closed searches in ordinal-plan.md. Positions are one-based.

python3 -B research/opus-pentacle/ordinal.py .work/collection .work/ordinal
Only with --contexts print snippets to standard output, not a committed file.
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from center import FORMS, HERE
from mim import inclusion, normalize, txt


def endings():
    out = {}
    for i, stem in enumerate("اول ثاني ثالث رابع خامس سادس سابع ثامن تاسع عاشر".split(), 1):
        forms = [stem, stem+"ة", stem+"ه"]
        if i == 1:
            forms.append("اولي")
        if i == 2:
            forms.append("ثان")
        for w in forms:
            out["ال"+w] = i
    return out


RANK = endings()
LETTER = {"حرف", "حروف", "حروفات"}
NAME = {a+"اسم"+b for a in ("", "ال")
        for b in ("", "ه", "ها", "ي", "ك", "نا", "كم", "هم", "هن", "كما", "هما", "كن")}


def rows(pin, family, words, offsets, tally):
    for i, w in enumerate(words):
        if w not in RANK:
            continue
        tally["ordinals"] += 1
        prev = words[i-1] if i else "-"
        min_before = prev == "من"
        j = i - 1 - min_before
        before = words[j] if j >= 0 else "-"
        letter = FORMS.get(before, "-")
        cue = words[i+2] if i+2 < len(words) and words[i+1] == "من" and words[i+2] in LETTER else "-"
        named = next((u for u in words[i+3:i+6] if u in NAME), "-") if cue != "-" else "-"
        a, b = (int(letter != "-" and x) for x in (min_before, not min_before))
        c = int(min_before and cue != "-")
        d = int(named != "-")
        near = [k+1 for k in range(max(0, i-29), min(len(words), i+30))
                if "محمد" in words[k]]
        # Additional BB00002 audit irrespective of grammar. No effect on the four sets.
        extra = int(bool(near) and pin == "BB00002")
        if not (a or b or c or d or extra):
            continue
        tally.update(dict(A=a, B=b, C=c, D=d, near_extra=extra,
                          A_letter=a*int(cue != "-"), B_letter=b*int(cue != "-")))
        yield [pin, family, i+1, *offsets[i], w, RANK[w], prev, before, letter, cue,
               named, a, b, c, d, " ".join(map(str, near))]


def selftest():
    assert "اولئك" not in RANK and "الاولئك" not in RANK
    assert RANK["الثاني"] == RANK["الثان"] == RANK["الثانية"] == 2
    words = "الميم من الثاني من حروف اسم محمد والكاف الثالث من حرف زيد من الاول من حروفات هذا الاسم".split()
    x = list(rows("mock", "x", words, [(1, i+1) for i in range(len(words))], Counter()))
    assert len(x) == 3 and [r[12:16] for r in x] == [[1,0,1,1], [0,1,0,0], [0,0,1,1]]
    assert x[0][2:5] == [3,1,3] and x[0][-1] == "7"
    assert not list(rows("mock","x",["الاول","من","ثاني","ميم"], [(1, i+1) for i in range(4)], Counter()))


def run(base, out, contexts):
    nearby = {}
    with (HERE/"center-pairs.csv").open(encoding="utf8") as f:
        for x in csv.DictReader(f):
            distance = int(x["center"]) - int(x["letter_index"])
            if x["method"] == "name" and distance in (-1, 1, 2):
                nearby.setdefault(x["pin"], []).append(x)
    totals = dict(BB=Counter(), BH=Counter())
    data = []
    for pin, label, paras in inclusion.readings(base):
        tally = totals[pin[:2]]
        tally["records"] += 1
        words, offsets = [], []
        for p, s in paras:
            line = normalize(s).split()
            words.extend(line)
            offsets.extend((p, i+1) for i in range(len(line)))
        tally["words"] += len(words)
        if contexts:
            for x in nearby.get(pin, []):
                k = int(x["center"])-1
                print("CENTER", pin, x["paragraph"], x["spelling"], k+1,
                      " ".join(words[max(0,k-11):k+13]))
        for row in rows(pin, label, words, offsets, tally):
            data.append(row)
            if contexts:
                k = row[2]-1
                print("".join(s for s,t in zip("ABCD",row[12:16]) if t) or "extra", pin,
                      row[3], row[2], " ".join(words[max(0,k-9):k+17]))
    assert sum(x["records"] for x in totals.values()) == 12312
    out.mkdir(exist_ok=True, parents=True)
    txt(sorted(data), out, "ordinal.csv",
        "pin family position paragraph offset ordinal number preceding before_min letter cue name A B C D muhammad")
    (out/"ordinal.json").write_text(json.dumps(totals, indent=2, sort_keys=True)+"\n", encoding="utf8")
    print(len(data), totals)


if __name__ == "__main__":
    selftest()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--contexts", action="store_true")
    args = parser.parse_args()
    run(args.base, args.out, args.contexts)
