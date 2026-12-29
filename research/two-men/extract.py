"""Every place that names the letter Wáw. Usage: python3 extract.py COLLECTION"""
import csv, random, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory

SIDE = 45
WAW = re.compile(r"(?:[وف]?[بكل]?(?:ال)?واو(?:ين|ات)?|[وف]?للواو(?:ين|ات)?)")
norm = lambda w: re.sub(r"[^\w]", "", inventory.normalize(w).replace(" ", ""))


def places(text):
    words = text.split()
    at = [i for i, w in enumerate(words) if WAW.fullmatch(norm(w))]
    runs = []
    for i in at:
        if runs and i - runs[-1][-1] <= SIDE:
            runs[-1].append(i)
        else:
            runs.append([i])
    for r in runs:
        a, b = max(0, r[0] - SIDE), r[-1] + SIDE + 1
        yield a, len(r), " ".join(f"⟦{w}⟧" if i in r else w for i, w in enumerate(words[a:b], a))


def main():
    rows, seen = [], set()
    for prefix in ("BB", "BH"):
        for pin, _, raw in inventory.records(Path(sys.argv[1]), prefix):
            for n, p in enumerate(inventory.paragraphs(raw), 1):
                for a, k, text in places(p):
                    w = text.split()
                    j = next(i for i, x in enumerate(w) if x.startswith("⟦"))
                    key = " ".join(map(norm, w[max(0, j - 4):j + 5]))
                    if key in seen:
                        continue
                    seen.add(key)
                    rows.append([prefix, pin, n, a, k, text])
    random.Random(20261214).shuffle(rows)
    with open(HERE / "places.csv", "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["id", "sheet", "author", "text", "paragraph", "word", "mentions", "passage"])
        for i, r in enumerate(rows, 1):
            out.writerow([f"W{i:03d}", 1 + (i > len(rows) / 2), *r])
    for a in ("BB", "BH"):
        s = [r for r in rows if r[0] == a]
        print(a, "places", len(s), "texts", len({r[1] for r in s}), "words", sum(len(r[5].split()) for r in s))


if __name__ == "__main__":
    main()
