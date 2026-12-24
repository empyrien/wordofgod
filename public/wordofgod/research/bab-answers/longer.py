"""Second round: cut the longer answers of both authors around words for letters and numbers. Usage: python3 longer.py COLLECTION"""
import csv, json, random, re, sys
from names import Path
import score
from extract import ASK, K, inventory

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "asked-sentences"
CUE = re.compile(r"^(?:و|ف)?(?:ب|ل)?(?:ال)?(?:حرف|حرفا|حروف|حروفات|حرفين|احرف|ابجد|ابجديه|عدد|اعداد|عده|عدة|عدته|هندسه|هندسة|الف|لام|ميم|هاء|واو|باء|نون|كاف|عين|طاء|نقطه|نقطة)$")
WORDS, AROUND = 1760, 45

if __name__ == "__main__":
    rows = []
    for folder, prefix in ((HERE, "BB"), (OLD, "BH")):
        score.HERE = folder
        cases, _, places = score.load(1)
        texts = {pin: [w for p in inventory.paragraphs(raw) for w in K(p).split()] for pin, _, raw in inventory.records(Path(sys.argv[1]), prefix)}
        for c in cases:
            w, a = texts[c["text"]], places[c["id"]]["after"].split()
            k = next(i for i in range(len(w)) if w[i:i + len(a)] == a)
            e = k + len(a)
            while e < min(len(w), k + WORDS) and not ASK.match(w[e]):  # stop at the next question
                e += 1
            start = max(0, k - 45)
            keep = {j for i in range(start, e) if CUE.match(w[i]) for j in range(max(start, i - AROUND), min(e, i + AROUND + 1))}
            text = " ".join(w[j] if j - 1 in keep or j == start else "[…] " + w[j] for j in sorted(keep))
            rows.append({"case": c["id"], "words": e - k, "sentence": c["sentence"], "text": text})
    random.Random(95).shuffle(rows)
    for n, r in enumerate(rows, 1):
        r["id"] = f"P{n:02}"
    with (HERE / "longer.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, "id case words sentence text".split(), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(json.dumps({"cases": len(rows), "with cues": sum(bool(r["text"]) for r in rows), "words to read": sum(len(r["text"].split()) for r in rows),
                      "mean length": {p: round(sum(r["words"] for r in rows if r["case"][0] == p) / sum(r["case"][0] == p for r in rows)) for p in "AB"}}))
