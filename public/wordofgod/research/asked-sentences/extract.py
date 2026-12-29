"""Find places where Bahá’u’lláh’s texts report a question about words. Usage: python3 extract.py COLLECTION"""
import csv, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory

K = inventory.normalize
ASK = re.compile(r"^(?:و|ف)?(?:س[وؤء]+ال|سؤل|سئوال|سئل|سالت|سالوا|سالني|استفسار|پرسش|پرسید)")
TEXT = re.compile(r"^(?:و|ف)?(?:ب|ل)?(?:ال|لل)?(?:ايه|ايات|كلمه|كلمات|كلمة|كلمتين|بيان|فقره|فقرات|عبارت|عبارات|معني|معاني|مقصود|مراد|تفسير|تاويل|قوله|حديث|لفظ|حروف|حرف)")
NEAR, BEFORE, AFTER = 10, 45, 170


def main():
    rows, seen = [], set()
    for pin, row, raw in inventory.records(Path(sys.argv[1]), "BH"):
        words = [(w, i) for i, p in enumerate(inventory.paragraphs(raw), 1) for w in K(p).split()]
        last = -99
        for k, (w, par) in enumerate(words):
            if not ASK.match(w) or k - last < 12:
                continue
            if not any(TEXT.match(x) for x, _ in words[max(0, k - NEAR):k + NEAR + 1]):
                continue
            last = k
            text = lambda a, b: " ".join(x for x, _ in words[max(0, a):b])
            key = text(k + 3, k + 12)
            if key in seen:
                continue
            seen.add(key)
            rows.append([f"A{len(rows) + 1:03}", pin, par, text(k - BEFORE, k), text(k, k + AFTER), inventory.link(pin, par)])
    with (HERE / "places.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow("id text paragraph before after link".split()); w.writerows(rows)
    print(json.dumps({"places": len(rows), "texts": len({r[1] for r in rows})}))


if __name__ == "__main__":
    main()
