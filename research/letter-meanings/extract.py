"""Collect every passage where letters of the alphabet are named close to a sign that they are being explained.

python3 extract.py COLLECTION   writes passages.csv and prints counts only.
"""
import collections
import csv
import random
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
from inventory import paragraphs, records

MARKS = re.compile("[ؐ-ًؚ-ٰٟـ‌-‏]")
NAMES = {
    "ا": "الف", "ب": "باء با", "ت": "تاء", "ث": "ثاء", "ج": "جيم", "ح": "حاء حا", "خ": "خاء", "د": "دال",
    "ذ": "ذال", "ر": "راء را", "ز": "زاء زاي", "س": "سين", "ش": "شين", "ص": "صاد", "ض": "ضاد", "ط": "طاء طا",
    "ظ": "ظاء", "ع": "عين", "غ": "غين", "ف": "فاء", "ق": "قاف", "ك": "كاف", "ل": "لام", "م": "ميم", "ن": "نون",
    "ه": "هاء ها", "و": "واو", "ي": "ياء يا",
}
# Short Persian-style names that are also common words count only with the article.
WEAK = {"با", "حا", "را", "طا", "ها", "يا", "الف", "عين", "دال"}
NAME = {n: k for k, v in NAMES.items() for n in v.split()}
PLACE = {"ارض", "الارض", "مدينه", "بلد", "مدينة", "بلاد", "جناب", "حضرت", "اسم"}
CUES = {"اشاره", "اشارة", "الاشاره", "الاشارة", "يعني", "اي", "مقصود", "المقصود", "مراد", "المراد", "رمز", "دلاله",
        "دلالة", "تدل", "يدل", "تفسير", "معني", "اشار", "تشير", "يشير", "مقام"}
LETTER = {"حرف", "الحرف", "حروف", "الحروف", "احرف", "بحرف", "حرفي", "حروفات", "الحروفات"}
NEAR, BEFORE, AFTER = 8, 12, 25


def plain(word):
    word = MARKS.sub("", word)
    word = re.sub("[إأآٱ]", "ا", word).replace("ی", "ي").replace("ى", "ي").replace("ک", "ك").replace("ۀ", "ه")
    return re.sub(r"[^ء-ي]", "", word)


def letter(word):
    """The letter that a word names, or None."""
    for pre in ("", "و", "ف", "ب", "ل", "وب", "فب", "وك", "ك"):
        if pre and not word.startswith(pre):
            continue
        rest = word[len(pre):]
        if rest.startswith("ال") and rest[2:] in NAME:
            return NAME[rest[2:]]
        if rest.startswith("ل") and pre.endswith("ل") and rest[1:] in NAME:
            return NAME[rest[1:]]
        if pre in ("", "و") and rest in NAME and rest not in WEAK:
            return NAME[rest]
    return None


def passages(text):
    words = text.split()
    p = [plain(w) for w in words]
    at = [(i, letter(w)) for i, w in enumerate(p)]
    at = [(i, l) for i, l in at if l and (i == 0 or p[i - 1] not in PLACE)]
    keep = []
    for i, l in at:
        near = p[max(0, i - NEAR):i + NEAR + 1]
        if any(j != i and abs(j - i) <= NEAR and m != l for j, m in at) or LETTER & set(near) or CUES & set(near):
            keep.append((i, l))
    runs = []
    for i, l in keep:
        if runs and i - runs[-1][-1][0] <= BEFORE + AFTER:
            runs[-1].append((i, l))
        else:
            runs.append([(i, l)])
    for run in runs:
        a, b = max(0, run[0][0] - BEFORE), min(len(words), run[-1][0] + AFTER + 1)
        yield a, " ".join(words[a:b]), "".join(l for _, l in run)


def main():
    rows, seen = [], set()
    folder = Path(sys.argv[1])
    for prefix in ("BB", "BH"):
        for pin, _, raw in records(folder, prefix):
            for n, para in enumerate(paragraphs(raw), 1):
                for a, text, letters in passages(para):
                    key = " ".join(plain(w) for w in text.split()[BEFORE:BEFORE + 12])
                    if key in seen:
                        continue
                    seen.add(key)
                    rows.append([prefix, pin, n, a, letters, text])
    random.Random(20261213).shuffle(rows)
    with open(HERE / "passages.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "author", "text", "paragraph", "word", "letters", "passage"])
        for k, r in enumerate(rows, 1):
            w.writerow([f"L{k:04d}", *r])
    for prefix in ("BB", "BH"):
        s = [r for r in rows if r[0] == prefix]
        print(prefix, "passages", len(s), "texts", len({r[1] for r in s}), "letters", sum(len(r[4]) for r in s),
              "words", sum(len(r[5].split()) for r in s))


if __name__ == "__main__":
    main()
