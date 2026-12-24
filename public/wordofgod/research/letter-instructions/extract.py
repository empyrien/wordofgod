"""Find places where a reader may be told to do something with letters or numbers. Usage: python3 extract.py COLLECTION [--count]"""
import csv, random, re, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory

K = inventory.normalize
# Commands, and the conditional forms that can stand for one. "Other" (آخر) and "ride" (ركب) share letters with two of them and are left out.
ARABIC = re.compile(r"^(?:و|ف|ثم)?(?:"
                    r"خذ|خذوا|خذي|احسب|احسبوا|احص|احصوا|عد|عدوا|اعدد|اعددوا|اجمع|اجمعوا|اضرب|اضربوا|اسقط|اسقطوا|اطرح|اطرحوا|احذف|احذفوا|"
                    r"انقص|انقصوا|زد|زيدوا|اضف|اضيفوا|استخرج|استخرجوا|استنطق|استنطقوا|ركبوا|قدم|قدموا|اخروا|اقلب|اقلبوا|بدل|بدلوا|ضع|ضعوا|"
                    r"اخرج|اخرجوا|اكتب|اكتبوا|اقرا|اقراوا|اقرووا|انظر|انظروا|اعرف|اعرفوا|"
                    r"اخذت|حسبت|عددت|جمعت|ضربت|اسقطت|استخرجت|استنطقت|حذفت|نقصت|زدت|تاخذ|تحسب|تجمع|تضرب|تسقط|تستخرج|تستنطق|تعد|تحصي|تحذف|"
                    r"اخذتم|حسبتم|جمعتم|تاخذون|تحسبون|تجمعون)$")
PERSIAN = re.compile(r"^(?:و)?(?:بگير|بگيريد|بگيري|گيري|گيريد|بشمار|بشماري|بشماريد|بشمر|بردار|برداري|برداريد|بيفزا|بيفزاي|بيفزايي|بينداز|بيندازي|بنويس|بنويسيد|بخوان|بخوانيد)$")
SOFT = re.compile(r"^(?:و)?(?:جمع|حساب|اخذ|حذف|ضرب|ضم|استخراج|استنطاق|محسوب|عدد|شماره|ملاحظه|نظر)$")
WILL = re.compile(r"^(?:كن|كنيد|كني|نما|نماييد|نمايي|نمائيد|نمائي)$")
LETTER = (r"حرف|حروف|حروفات|احرف|حرفين|حرفا|عدد|عددا|اعداد|هندسه|ابجد|جمل|نقطه|نقط|نقاط|زبر|بينات|"
          r"الف|باء|تاء|ثاء|جيم|حاء|خاء|دال|ذال|راء|زاء|سين|شين|صاد|ضاد|طاء|ظاء|عين|غين|فاء|قاف|كاف|لام|ميم|نون|واو|هاء|ياء")
OBJ = re.compile(rf"^(?:و|ف)?(?:ب|ل|ك)?(?:ال|لل)?(?:{LETTER})$|^(?:ب|ل)?(?:حروف|حروفات|احرف|عدد|اعداد|هندست)(?:ه|ها|هم|هما)$")
# Splendour, behind, loyalty, an eye and speech look like a letter with a prefix.
NOT = re.compile(r"^(?:و|ف)?(?:بهاء|بعين|لعين|وراء|وفاء|كلام|لبهاء|كباء)$")
# The place of a letter in a word, or of a word in a line, named as such.
PLACE = re.compile(r"^(?:و|ف|ب|من)?(?:ال)?(?:اول|اولي|اوائل|اوايل|اخر|اواخر|راس|رووس|روس|رئوس|اوسط|وسط)$")
UNIT = re.compile(r"^(?:و|ف|ب|ل)?(?:ال)?(?:حرف|حروف|حروفات|احرف|حرفا)(?:ه|ها|هم)?$")
PARTS = re.compile(r"^(?:و|ف|ب)?(?:ال)?(?:اوائل|اوايل|اواخر|رووس|روس|رئوس)$")
SPAN = re.compile(r"^(?:و|ف|ب|ل)?(?:ال)?(?:كلمه|كلمات|كلم|ايه|ايات|سطر|سطور|اسطر|اسماء|بيت|ابيات|فقرات|سور|سوره|حروف|حروفات)(?:ه|ها|هم)?$")
NEAR, GAP, BEFORE, AFTER = 4, 40, 60, 90


def main():
    rows, seen = [], set()
    for author in ("BB", "BH"):
        for pin, _, raw in inventory.records(Path(sys.argv[1]), author):
            words = [(w, i) for i, p in enumerate(inventory.paragraphs(raw), 1) for w in K(p).split()]
            plain = [w for w, _ in words]
            last = -99
            for k, (w, par) in enumerate(words):
                if k - last < GAP:
                    continue
                after, before = plain[k + 1:k + 1 + NEAR], plain[max(0, k - NEAR):k]
                letter = lambda near: any(OBJ.match(z) and not NOT.match(z) for z in near)
                soft = SOFT.match(w) and any(WILL.match(z) for z in plain[k + 1:k + 3])
                if ARABIC.match(w) and letter(after):
                    kind = "command"
                elif (PERSIAN.match(w) or soft) and letter(before + [w] * (w.lstrip("و") == "عدد") + after):
                    kind = "command"
                elif PLACE.match(w) and any(UNIT.match(z) for z in plain[max(0, k - 1):k] + plain[k + 1:k + 2]):
                    kind = "place"
                elif PARTS.match(w) and any(SPAN.match(z) for z in plain[k + 1:k + 3]):
                    kind = "place"
                else:
                    continue
                last = k
                key = " ".join(plain[max(0, k - 3):k + 6])
                if key in seen:
                    continue
                seen.add(key)
                rows.append([pin, par, kind, " ".join(plain[max(0, k - BEFORE):k]), w, " ".join(plain[k + 1:k + 1 + AFTER]), inventory.link(pin, par)])
    print(len(rows), Counter(r[0][:2] for r in rows), {a: len({r[0] for r in rows if r[0][:2] == a}) for a in ("BB", "BH")})
    if "--count" in sys.argv:
        for a in ("BB", "BH"):
            print(a, Counter(r[4] for r in rows if r[0][:2] == a).most_common())
            print(a, Counter(z for r in rows if r[0][:2] == a and r[2] == "command" for z in r[5].split()[:NEAR] if OBJ.match(z) and not NOT.match(z)).most_common())
            print(a, Counter(r[2] for r in rows if r[0][:2] == a), len({r[0] for r in rows}))
        return
    random.Random(20261213).shuffle(rows)
    with (HERE / "places.csv").open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["id", "pin", "paragraph", "kind", "before", "word", "after", "link"])
        for i, r in enumerate(rows, 1):
            out.writerow([f"P{i:03d}", *r])


if __name__ == "__main__":
    main()
