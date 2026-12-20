"""Locate possible explicit discussions of the sun and tāʾ, plus background use."""

import argparse
from collections import Counter, defaultdict
from itertools import chain
from pathlib import Path
import json

from sun import HERE, paragraphs, records, emit, W
from school import samples
from historical import pages

PR = ("", "و", "ف", "ب", "ك", "ل", "وب", "فب")
SOLAR = {p + t for p in PR for t in ("شمس", "الشمس", "لشمس")}
TA = {p + t for p in PR for t in ("تاء", "التاء", "لتاء", "التا", "ت")}
META = {
    "حرف",
    "بحرف",
    "الحرف",
    "عدد",
    "بعدد",
    "العدد",
    "اعداد",
    "عددها",
    "عدده",
    "در",
    "معني",
    "حروف",
    "حروفات",
    "حروفش",
    "هندسه",
    "هندسة",
    "اسم",
    "الاسم",
    "حرفي",
}
AR = {p + t for p in PR for t in ("اربع", "اربعة", "اربعه")}
HUN = {"مائة", "مئة", "ماة", "مائه", "مئه", "مءة", "صد", "مئات", "ماية", "مايه"}
PERS = {p + "چهار" for p in PR}
FOUR = {f + h for f in AR | PERS for h in HUN}
SUM = {
    p + t
    for p in PR
    for t in (
        "حساب",
        "الحساب",
        "عدد",
        "العدد",
        "بعدد",
        "ابجد",
        "الابجد",
        "هندسة",
        "هندسه",
        "الهندسة",
        "الهندسه",
        "بحساب",
        "مجموع",
        "حسابش",
        "عدده",
        "عددها",
        "عددش",
        "عددي",
        "مساوي",
        "جمل",
        "الجمل",
    )
}
BAY = {p + t for p in PR for t in ("بيان", "البيان")}
TIB = {p + t for p in PR for t in ("تبيان", "التبيان")}


def texts(volumes, collection, school, history):
    for item in chain(records(volumes, collection), samples(school)):
        group = item.key[:2] if item.key[0].isupper() else "BRL"
        for n, w in paragraphs(item):
            yield group, item.key, n, w
    for k, n, s in pages(history):
        yield "ET", k, n, s.split()


def inspect(volumes, collection, school, history, out):
    totals = defaultdict(Counter)
    rows = []
    for p, k, n, w in texts(volumes, collection, school, history):
        ct = totals[p]
        ct["words"] += len(w)
        ct["sections"] += 1
        if len(w) < 2:
            continue
        lex = set(w)
        if lex.isdisjoint(SOLAR | TIB):
            continue
        for i, m in enumerate(w):
            if m in TIB:
                ct["tibyan"] += 1
                if (
                    i >= 2
                    and w[i - 2 : i] == [W, "و"]
                    or i
                    and m == "والتبيان"
                    and w[i - 1] == W
                ):
                    ct["wisdom_tibyan"] += 1
                if not lex.isdisjoint(BAY):
                    for j in range(max(i - 10, 0), min(i + 11, len(w))):
                        if w[j] not in BAY:
                            continue
                        ct["ten_pair"] += 1
                        a, b = sorted((i, j))
                        if any(x in SOLAR for x in w[a + 1 : b]):
                            code = "sun_inside"
                        elif p in ("BH", "BB", "AB", "BRL") or W in w[a:b]:
                            code = "words"
                        else:
                            continue
                        ct[code] += 1
                        rows.append(
                            dict(
                                panel=p,
                                id=k,
                                paragraph=n,
                                start=i + 1,
                                anchor=m,
                                kind=code,
                                distance=j - i,
                                marker=w[j],
                                through=" ".join(w[a + 1 : b])
                                if code == "sun_inside"
                                else "",
                            )
                        )
            if m not in SOLAR:
                continue
            ct["solar"] += 1
            lo, hi = max(i - 12, 0), min(i + 13, len(w))
            for j in range(lo, hi):
                x = w[j]
                if (
                    x in TA
                    or x in ("تا", "وتا")
                    and j > 0
                    and w[j - 1] in META - {"در"}
                ):
                    label = "letter"
                elif (
                    x in FOUR or x in (AR | PERS) and j + 1 < len(w) and w[j + 1] in HUN
                ):
                    label = "400"
                elif x in SUM:
                    label = "count"
                else:
                    continue
                ct[label] += 1
                rows.append(
                    dict(
                        panel=p,
                        id=k,
                        paragraph=n,
                        start=i + 1,
                        anchor=m,
                        kind=label,
                        distance=j - i,
                        marker=x,
                        through="",
                    )
                )
    out.mkdir(exist_ok=True, parents=True)
    emit(out, "references", rows)
    (out / "references.json").write_text(
        json.dumps(totals, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    for p, ct in totals.items():
        print(p, dict(ct))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser()
    for name in ("volumes", "collection", "school", "history"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    inspect(args.volumes, args.collection, args.school, args.history, args.out)
