"""Find where the texts speak of the article «ال» as letters, near a word of counting.
Written after run.py, when BB00005 ¶1151 was read. Usage: python3 statements.py COLLECTION"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory
K = inventory.normalize

ARTICLE = re.compile(r"(?:ال)?الف ?و ?(?:ال)?لام(?! ميم| ر\b| مر\b| ص\b)|لام التعريف|حرف التعريف|ادات التعريف|اداة التعريف")
COUNT = re.compile(r"عدد|تحسب|يحسب|حساب|احتساب|عد |تعد|يعد|بحساب|حسبت|حسب ")


def main(folder):
    rows = []
    for pin, _, raw in inventory.records(folder):
        for k, text in enumerate(inventory.paragraphs(raw), 1):
            norm = K(text)
            for m in ARTICLE.finditer(norm):
                around = norm[max(0, m.start() - 160):m.end() + 160]
                if COUNT.search(around):
                    rows.append(dict(author=pin[:2], pin=pin, paragraph=k, link=inventory.link(pin, k),
                                     phrase=m.group(), context=around))
    (HERE / "statements.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(rows), "places;", sum(r["author"] == "BB" for r in rows), "of the Báb")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
