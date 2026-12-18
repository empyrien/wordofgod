"""Sample A: numbers already collected by earlier studies, where a word has a doubled consonant.

Usage: python3 census.py   (writes census.csv and census.json)
Each row gives the expression as the author states it, with the doubled letter marked by a shadda,
and the number it must equal. The shadda is put on the lexically doubled consonant in the standard
vocalisation; the typed texts are not used for this. Words in braces are valued whole, as written
(no article is dropped; the words are given without it), once with each doubled letter counted once and
once with it counted twice.
"""
import csv, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from doubled import letters_with_marks
sys.path.insert(0, str(HERE.parent / "counted-words"))
from figures import value

L = "https://portlandiator.github.io/PI_browser/?id={}&paragraph={}&lang=original"

# author, place, source study, expression, stated number (or expression), note
ROWS = [
    ("BB", "BB00005 ¶1436", "counted-words", "{حقّ}", 108, "total of a line in a table"),
    ("BB", "BB00005 ¶1437", "counted-words", "{متكبّر}", 662, "total of the table, without the article"),
    ("BB", "BB00005 ¶1421", "letter-instructions", "{متكبّر}+31", 693, "with the article, the sum of the opening letters"),
    ("BB", "BB00012 ¶92", "counted-words", "{عليّ}", 110, ""),
    ("BB", "BB00067 ¶16", "counted-words", "{ربّ}", 202, "without the article"),
    ("BB", "BB00067 ¶19", "counted-words", "{محمّد}", 92, "typed 921; another typed text has 92"),
    ("BB", "BB00007 ¶852", "letter-instructions", "{محمّد}", 92, "“the number of the name Muḥammad, ninety-two”"),
    ("BB", "BB00032 ¶45", "counted-words", "{محمّد}+{رسول}+{اللّه}", 328, "does not agree either way; studied before"),
    ("BB", "BB00001 ¶1277", "letter-instructions", "19*{اللّهمّ}-2001", 13, "against احد; the same paragraph gives حي below"),
    ("BB", "BB00001 ¶1277", "letter-instructions", "2032-19*{اللّهمّ}", "{حيّ}", "al-Mustagháth with the article, 2032; two sides each with a doubled letter"),
    ("BB", "BB00047 ¶44", "letter-instructions, article-rule", "1+7+3+1+6-1", "{بهيّ}", "digits of 33164 against al-Bahí; the stated 17"),
    ("BB", "BB00289 ¶7", "letter-instructions", "{بسور}", "{اللّه}+{ربّ}", "268"),
    ("BB", "BB00079 ¶17", "number-riddles", "{عليّ}+{محمّد}", "{ربّ}", "“my name matches the name al-Rabb”"),
    ("BB", "BB00001 ¶1038", "persian-bayan-vi-7", "{للّه}", 95, "the Persian Bayán VI.7, the known case; the doubling is not named"),
    ("BB", "BB00043 ¶4", "number-riddles", "{للّه}", 65, "“if the doubled Lám is not counted”: the doubling is named"),
    ("BB", "BB00043 ¶4", "number-riddles", "{ديّان}", 65, "65 is stated as لله “if the doubled Lám is not counted”"),
    ("BB", "BB00003 ¶5173", "number-riddles", "{شيخ}+{عليّ}", "{عظيم}", "the answer is probable, not stated"),
    ("BB", "BB00014 ¶93", "number-riddles", "{آمنة}", "{اللّه}+{اكبر}-14", "does not agree either way"),
    ("BB", "BB00090 ¶18", "noticed afterwards", "{جوّاد}", "{وجه}", "“the number of al-wajh is the number of the names al-Jawwád, al-Wahháb and al-Yad”; found while reading N142"),
    ("BB", "BB00090 ¶18", "noticed afterwards", "{وهّاب}", "{وجه}", "the same sentence"),
    ("BH", "BH01285 ¶5", "number-riddles", "{محمّد}", "{نبيل}", "a Muḥammad is the one whose name equals Nabíl"),
    ("BH", "BH06472 ¶15", "number-riddles", "{محمّد}", "{نبيل}", "the same"),
]


def evaluate(expr, form):
    if isinstance(expr, int):
        return expr
    def sub(m):
        marks = letters_with_marks(m.group(1))
        once = value("".join(c for c, _ in marks))
        return str(once if form == "once" else once + sum(value(c) for c, f in marks if f))
    return eval(re.sub(r"\{([^}]+)\}", sub, expr))


def main():
    out = []
    for author, place, source, left, right, note in ROWS:
        res = {}
        for form in ("once", "twice"):
            res[form] = (evaluate(left, form), evaluate(right, form))
        fits = [f for f in ("once", "twice") if res[f][0] == res[f][1]]
        verdict = "both" if len(fits) == 2 else fits[0] if fits else "neither"
        pin, k = place.split(" ¶")
        out.append(dict(author=author, place=place, source=source, expression=left, stated=str(right),
                        once=f"{res['once'][0]} = {res['once'][1]}", twice=f"{res['twice'][0]} = {res['twice'][1]}",
                        fits=verdict, note=note, link=L.format(pin, k)))
    with open(HERE / "census.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    tally = {}
    for r in out:
        tally.setdefault(r["author"], {}).setdefault(r["fits"], 0)
        tally[r["author"]][r["fits"]] += 1
    (HERE / "census.json").write_text(json.dumps(dict(tally=tally, rows=out), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for r in out:
        print(r["place"], r["expression"], r["stated"], "|", r["once"], "|", r["twice"], "|", r["fits"])
    print(tally)


if __name__ == "__main__":
    main()
