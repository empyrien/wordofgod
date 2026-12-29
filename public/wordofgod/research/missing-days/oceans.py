"""List every place with the ocean of names or the ocean of creation, in both authors. Usage: python3 oceans.py COLLECTION"""
import csv, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from find import norm, inventory

NAMES = r"بحر (?:ال)?اسما(?!\S)"
CREATION = r"بحر (?:ال)?خلق(?!\S)"


def main():
    rows, total = [], {}
    for author in ("BB", "BH"):
        n = {"texts read": 0, "ocean of names": [0, 0], "ocean of creation": [0, 0], "texts with both": 0, "paragraphs with both": 0}
        for pin, row, raw in inventory.records(Path(sys.argv[1]), author):
            n["texts read"] += 1
            a = b = 0
            for i, p in enumerate(inventory.paragraphs(raw), 1):
                t = norm(p)
                x, y = [m.start() for m in re.finditer(NAMES, t)], [m.start() for m in re.finditer(CREATION, t)]
                a, b = a + len(x), b + len(y)
                n["paragraphs with both"] += bool(x and y)
                if x or y:
                    at = min(x + y)
                    rows.append([author, pin, row["Title"], i, len(x), len(y), t[max(0, at - 60):at + 110]])
            n["ocean of names"][0] += a; n["ocean of names"][1] += a > 0
            n["ocean of creation"][0] += b; n["ocean of creation"][1] += b > 0
            n["texts with both"] += a > 0 and b > 0
        total[author] = {k: (f"{v[0]} in {v[1]} texts" if isinstance(v, list) else v) for k, v in n.items()}
    (HERE / "oceans.json").write_text(json.dumps(total, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with (HERE / "oceans.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["author", "text", "title", "paragraph", "ocean of names", "ocean of creation", "words around (normalized)"]); w.writerows(rows)
    print(json.dumps(total, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
