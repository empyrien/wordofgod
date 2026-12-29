"""Carry out the steps of the instructions whose result is stated. Usage: python3 sums.py QURAN_JSON COLLECTION"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory

V = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ", [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)]))
V.update({"ة": 5, "ى": 10, "آ": 1, "أ": 1, "إ": 1, "ؤ": 6, "ئ": 10, "ی": 10, "ک": 20, "ء": 0})
val = lambda s: sum(V.get(c, 0) for c in s)
digits = lambda n: sum(map(int, str(n)))
NAMES = {"ا": "الف", "ل": "لام", "م": "ميم", "ص": "صاد", "ر": "را", "ك": "كاف", "ه": "ها", "ي": "يا", "ع": "عين", "ط": "طا", "س": "سين", "ح": "حا", "ق": "قاف", "ن": "نون"}
OPEN = "الم المص الر المر كهيعص طه طسم طس يس ص حم حمعسق ق ن".split()


def main():
    quran = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    sura = lambda n: next(" ".join(v["text"] if isinstance(v, dict) else v for v in (s.get("verses") or s.get("ayahs"))) for s in (quran if isinstance(quran, list) else quran.get("data", {}).get("surahs") or quran["surahs"]) if int(s.get("id") or s.get("number")) == n)
    unity = inventory.normalize(sura(112)).split()
    if unity[:4] == "بسم الله الرحمن الرحيم".split():
        unity = unity[4:]
    once = "".join(dict.fromkeys("".join(OPEN)))
    rows = [
        # id, text, paragraph, steps, obtained, stated
        ("P060", "BB00001", 1277, "19 × اللهم − مستغاث, against احد", 19 * val("اللهم") - val("مستغاث"), val("احد")),
        ("P060", "BB00001", 1277, "المستغاث − 19 × اللهم, against حي", val("المستغاث") - 19 * val("اللهم"), val("حي")),
        ("P036", "BB00001", 1526, "all 28 letters and ten, against 6005", sum(V[c] for c in "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ") + 10, 6005),
        ("P128", "BB00003", 230, "الاكسير − باء, against شهيد", val("الاكسير") - val("باء"), val("شهيد")),
        ("P235 P181", "BB00005", 1421, "the opening letters of the suras, each once, against المتكبر", val(once), val("المتكبر")),
        ("P115", "BB00007", 197, "letters in شانئك هو الابتر, against 13", len("شانئكهوالابتر"), 13),
        ("P182", "BB00007", 852, "محمد, against 92", val("محمد"), 92),
        ("P050", "BB00014", 56, "م without its tens, doubled, against ح", 2 * digits(val("م")), val("ح")),
        ("P225", "BB00014", 56, "ح and four, against هوا", val("ح") + 4, val("هوا")),
        ("P118", "BB00014", 110, "فاطمه − 10 × 13, against ه", val("فاطمه") - 130, val("ه")),
        ("P004", "BB00045", 23, "letters in the spoken names of the fourteen openings, against 103", sum(len(NAMES[c]) for o in OPEN for c in o), 103),
        ("P180", "BB00047", 42, "باب, against ه", val("باب"), val("ه")),
        ("P057", "BB00047", 44, "digits of 33164, against بهي", digits(33164), val("بهي")),
        ("P103 P165", "BB00061", 13, "7 × 4 × 8, against 228", 7 * 4 * 8, 228),
        ("P045", "BB00067", 19, "digits of محمد, against هو", digits(val("محمد")), val("هو")),
        ("P045", "BB00067", 19, "digits of الحسن, against ten", digits(val("حسن")), 10),
        ("P045", "BB00067", 19, "digits of الحسين, against eleven", digits(val("حسين")), 11),
        ("P038", "BB00289", 7, "بسور, against الله رب", val("بسور"), val("الله") + val("رب")),
        ("P038", "BB00289", 7, "طرب as typed, against the sura of Unity", val("طرب"), val("".join(unity))),
        ("P038", "BB00289", 7, "ضرب, the word of Qur’an 57:13, against the sura of Unity", val("ضرب"), val("".join(unity))),
        ("P261", "BB00506", 11, "letters of the question, against those of the answer", sorted("متييكونموتاقاسي"), sorted("يموتيومكانيقاست")),
        ("P159", "BB00657", 12, "4 × 5, against ك", 20, val("ك")),
        ("P218", "BB00657", 22, "ب and ه, against seven", val("ب") + val("ه"), 7),
    ]
    out = [{"id": a, "text": b, "paragraph": c, "steps": d, "obtained": e if isinstance(e, int) else "".join(e), "stated": f if isinstance(f, int) else "".join(f), "agrees": e == f, "link": inventory.link(b, c)} for a, b, c, d, e, f in rows]
    res = {"sums": out}
    if len(sys.argv) > 2:  # Afterwards: figures that the reading text of the collection drops
        fig = {}
        for pin, _, raw in inventory.records(Path(sys.argv[2]), "BB"):
            for n, p in enumerate(inventory.paragraphs(raw), 1):
                if re.search(r"1002|١٠٠٢|۱۰۰۲", p):
                    fig.setdefault(pin, []).append(n)
        res["paragraphs_with_the_figure_1002"] = fig
    (HERE / "sums.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for r in out:
        print(r["agrees"], r["text"], r["steps"], r["obtained"], r["stated"])
    print(res.get("paragraphs_with_the_figure_1002"))


if __name__ == "__main__":
    main()
