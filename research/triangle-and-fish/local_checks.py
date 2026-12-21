"""Score the prescribed passages without widening the named paragraph ranges."""

from pathlib import Path
import csv
from itertools import product
from tempfile import TemporaryDirectory
from scan import HERE, arguments, raw_rows, tokenize


TESTS = {
    ("BB00019", 39, 51): (
        "النيرين",
        "النيران",
        "نقطة النار",
        "باب الجحيم",
        "سبعة احرف",
        "البحر",
        "الحوت",
        "السادس",
        "حر",
        "حرارة",
        "نور",
        "الحروف",
        "حرف",
        "بيوت الطلسمات",
        "ترتيب هبوط الايات",
        "التثليث",
        "التربيع",
    ),
    ("BB00007", 163, 180): (
        "النيرين",
        "النورين",
        "نقطة النار",
        "قطب ذلك البحر",
        "لجة البحر",
        "حر النيران",
        "المربع",
        "التربيع",
        "صاحب الحوت",
        "بحر عميق",
        "طلسم",
        "حر",
        "شكل المثلث",
        "هيكل المربع",
        "الحوت",
        "النار",
        "البحر",
    ),
}
DOMES = {
    2: (993, 993, "Intellect", "inverted waw", ""),
    3: (994, 994, "Spirit", "ha", ""),
    4: (995, 995, "Soul", "four fingers or upright alifs", "star or seal"),
    5: (996, 996, "Red ruby", "ladder", "three strokes and line"),
    6: (997, 997, "Great sea", "known blind mim", "known blind mim"),
    7: (998, 998, "Green island", "three strokes and line", "ladder"),
    8: (999, 999, "Green emerald", "star or seal", "four fingers or upright alifs"),
    9: (1000, 1000, "Smoke", "", "ha"),
    10: (1001, 1001, "Generated things", "", "inverted waw"),
}


def allowed(form):
    stem = form if form in {"الف", "الفات"} else form.removeprefix("ال")
    return {
        a + b + c + stem
        for a, b, c in product(["", "و", "ف"], ["", "ل", "ب", "ك"], ["", "ال"])
        if not (b == "ل" and c == "ال")
    } | {a + "لل" + stem for a in ("", "و", "ف")}


def positions(words, at, phrase, expanded):
    sets = [allowed(t) if expanded else {t} for t in phrase.split()]
    res = []
    for i in range(len(words) - len(sets) + 1):
        if all(words[i + j] in choices for j, choices in enumerate(sets)):
            res.append(f"{at[i][0]}.{at[i][1]} " + " ".join(words[i : i + len(sets)]))
    return " | ".join(res)


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run(base, school, out):
    all_rows, domes = [], []
    for pin, source in raw_rows(base, school):
        if pin not in {"BB00019", "BB00007", "SK006"}:
            continue
        pars = dict(source)
        for (k, start, end), tests in TESTS.items():
            if pin != k:
                continue
            _, w, at = tokenize((p, pars[p]) for p in range(start, end + 1))
            for q in tests:
                all_rows.append(
                    dict(
                        record=k,
                        first=start,
                        last=end,
                        phrase=q,
                        exact=positions(w, at, q, False),
                        with_grammar=positions(w, at, q, True),
                    )
                )
        if pin == "SK006":
            for n, (a, b, name, back, front) in DOMES.items():
                _, w, at = tokenize((p, pars[p]) for p in range(a, b + 1))
                check = "ميم مطموس الفات الف اعمدة اعمده قائمات القوائم الرمح اصابع سلم هاء واو خاتم نجمة نجم المنكوس".split()
                tokens = {
                    p
                    for c in check
                    for p in positions(w, at, c, True).split(" | ")
                    if p
                }
                domes.append(
                    dict(
                        dome=n,
                        paragraph=a,
                        name=name,
                        backward=back,
                        forward=front,
                        lexical_checks=" | ".join(sorted(tokens)),
                        ruling_symbol_hit="known" if n == 6 else "no",
                    )
                )
    assert len(all_rows) == sum(map(len, TESTS.values())) and len(domes) == 9
    assert {
        r["phrase"] for r in all_rows if r["record"] == "BB00007" and r["with_grammar"]
    } == {"المربع", "شكل المثلث", "هيكل المربع", "الحوت", "النار", "البحر"}
    assert all(not r["lexical_checks"] for r in domes if r["dome"] != 6)
    write(out / "continuations.csv", all_rows)
    write(out / "dome-positions.csv", domes)


if __name__ == "__main__":
    args = arguments()
    with TemporaryDirectory() as tmp:
        run(args.collection, args.school_docx, Path(tmp))
        for f in Path(tmp).iterdir():
            assert f.read_bytes() == (HERE / f.name).read_bytes(), f
    print(
        "Local test positions reproduced. Dome designations require direct human reading."
    )
