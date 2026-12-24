"""Find places where a text may say that something is hidden in words. Usage: python3 extract.py COLLECTION"""
import csv, json, random, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory

K = inventory.normalize
HIDE = re.compile(r"^(?:و|ف)?(?:ال)?(?:مستور|مستوره|مستورا|مكنون|مكنونه|مكنونا|مخزون|مخزونه|مخزونا|مخفي|مخفيه|مكنوز|مكنوزه|مرموز|مرموزه|مقنوع|مقنع|مستسر|مستسره|مضمر|مضمره|"
                  r"كنز|كنزنا|كنزت|كنزناه|سترنا|سترت|سترناه|سترناها|اخفينا|اخفيت|اخفيناه|اخفيناها|خزنا|خزنت|رمز|رموز|رمزنا|رمزا|اضمرنا|پنهان|نهفته|نهان)$")
TEXT = re.compile(r"^(?:و|ف)?(?:ب|ل)?(?:ال|لل)?(?:كلمه|كلمات|كلمتين|حرف|حروف|حروفات|احرف|ايه|ايات|لوح|الواح|بيان|بيانات|عبارت|عبارات|سوره|فقره|فقرات|لفظ|الفاظ|نقطه|اسم|كتاب|صحيفه|خطبه|دعا|مناجات|رقم|عدد)(?:ه|ها|نا|ي|هم)?$")
IN = re.compile(r"^(?:و|ف)?(?:في|در|فيه|فيها|فيهن|تحت|خلف|اندر)$")
NEAR, GAP, BEFORE, AFTER = 5, 40, 45, 90


def main():
    rows, seen = [], set()
    for author in ("BB", "BH"):
        for pin, _, raw in inventory.records(Path(sys.argv[1]), author):
            words = [(w, i) for i, p in enumerate(inventory.paragraphs(raw), 1) for w in K(p).split()]
            plain = [w for w, _ in words]
            last = -99
            for k, (w, par) in enumerate(words):
                if k - last < GAP or not HIDE.match(w):
                    continue
                near = plain[max(0, k - NEAR):k + NEAR + 1]
                if not any(IN.match(y) and any(TEXT.match(z) for z in near[j + 1:j + 4]) for j, y in enumerate(near)):
                    continue
                last = k
                key = " ".join(plain[max(0, k - 4):k + 5])
                if key in seen:
                    continue
                seen.add(key)
                rows.append([pin, par, " ".join(plain[max(0, k - BEFORE):k]), w, " ".join(plain[k + 1:k + 1 + AFTER]), inventory.link(pin, par)])
    random.Random(20261213).shuffle(rows)  # so that a reader cannot tell the authors apart by order
    rows = [[f"H{i:03}"] + r for i, r in enumerate(rows, 1)]
    with (HERE / "places.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow("id text paragraph before word after link".split()); w.writerows(rows)
    print(json.dumps({a: {"places": sum(r[1][:2] == a for r in rows), "texts": len({r[1] for r in rows if r[1][:2] == a})} for a in ("BB", "BH")}))


if __name__ == "__main__":
    main()
