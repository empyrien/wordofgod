"""Find places where the Báb’s texts report a question about words. Usage: python3 extract.py COLLECTION"""
import csv, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory

K = inventory.normalize
# The first two patterns are those of ../asked-sentences/extract.py. MORE and the rule for سال are new.
ASK = re.compile(r"^(?:و|ف)?(?:س[وؤء]+ال|سؤل|سئوال|سئل|سالت|سالوا|سالني|استفسار|پرسش|پرسید)")
TEXT = re.compile(r"^(?:و|ف)?(?:ب|ل)?(?:ال|لل)?(?:ايه|ايات|كلمه|كلمات|كلمة|كلمتين|بيان|فقره|فقرات|عبارت|عبارات|معني|معاني|مقصود|مراد|تفسير|تاويل|قوله|حديث|لفظ|حروف|حرف)")
MORE = re.compile(r"^(?:و|ف)?ب?ال(?:س[وؤءئ]+ال|سؤل)")
PAST = re.compile(r"^(?:و|ف)?سال(?:ه|ك|تم)?$")  # also Persian “year”, so a following عن or من is required
NEAR, GAP, BEFORE, AFTER = 10, 40, 45, 260


def main():
    rows, seen = [], set()
    for pin, row, raw in inventory.records(Path(sys.argv[1]), "BB"):
        words = [(w, i) for i, p in enumerate(inventory.paragraphs(raw), 1) for w in K(p).split()]
        plain = [w for w, _ in words]
        last = -99
        for k, (w, par) in enumerate(words):
            asks = ASK.match(w) or MORE.match(w) or PAST.match(w) and {"عن", "من"} & set(plain[k + 1:k + 5])
            if not asks or k - last < GAP or not any(TEXT.match(x) for x in plain[max(0, k - NEAR):k + NEAR + 1]):
                continue
            last = k
            key = " ".join(plain[k + 3:k + 12])
            if key in seen:
                continue
            seen.add(key)
            rows.append([f"B{len(rows) + 1:03}", pin, par, " ".join(plain[max(0, k - BEFORE):k]), " ".join(plain[k:k + AFTER]), inventory.link(pin, par)])
    with (HERE / "places.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow("id text paragraph before after link".split()); w.writerows(rows)
    print(json.dumps({"places": len(rows), "texts": len({r[1] for r in rows}), "words": sum(len(r[3].split()) + len(r[4].split()) for r in rows)}))


if __name__ == "__main__":
    main()
