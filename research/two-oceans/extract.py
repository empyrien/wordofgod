"""List every place where Bahá’u’lláh writes «مقصود از …» or «(ال)مقصود من/في …». Usage: python3 extract.py COLLECTION"""
import csv, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE.parent / "missing-days"), str(HERE.parent / "partial-inventory")]
from find import norm, inventory

MARK = re.compile(r"(?<!\S)(?:مقصود از|(?:ال)?مقصود (?:من|في))(?!\S)")
BEFORE, AFTER, SAME = 25, 60, 12


def main():
    rows, seen, total = [], set(), 0
    for pin, row, raw in inventory.records(Path(sys.argv[1]), "BH"):
        paras, words = inventory.paragraphs(raw), []
        for i, p in enumerate(paras, 1):
            words += [(w, i) for w in norm(p).split()]
        text = " ".join(w for w, _ in words)
        starts, at = {}, 0
        for k, (w, _) in enumerate(words):
            starts[at] = k
            at += len(w) + 1
        for m in MARK.finditer(text):
            total += 1
            a, n = starts[m.start()], len(m.group().split())
            after = [w for w, _ in words[a + n:a + n + AFTER]]
            key = " ".join(after[:SAME])
            if key in seen:
                continue
            seen.add(key)
            rows.append([f"E{len(rows) + 1:03}", pin, words[a][1], " ".join(w for w, _ in words[max(0, a - BEFORE):a]), m.group(), " ".join(after),
                         inventory.link(pin, words[a][1])])
    with (HERE / "places.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["id", "text", "paragraph", "before", "marker", "after", "link"]); w.writerows(rows)
    print(json.dumps({"places": total, "after dropping repeats": len(rows), "texts": len({r[1] for r in rows})}))


if __name__ == "__main__":
    main()
