"""After the tests: does an answer turn to letters or numbers after the extract ends? Usage: python3 longer.py COLLECTION"""
import csv, re, sys
from extract import AFTER, ASK, HERE, K, Path, inventory
from score import load

CUE = re.compile(r"^(?:و|ف)?(?:ب|ل)?(?:ال)?(?:حرف|حروف|حروفات|حرفين|ابجد|ابجديه|عدد|اعداد|بعدد|الف|لام|ميم|هاء|واو|باء|نون|طاء|نقطه)$")
NEXT = 1500
cases, _, places = load(1)
texts = {pin: [w for p in inventory.paragraphs(raw) for w in K(p).split()] for pin, _, raw in inventory.records(Path(sys.argv[1]), "BH")}
with (HERE / "longer.csv").open("w", encoding="utf-8", newline="") as fh:
    out = csv.writer(fh, lineterminator="\n"); out.writerow("id text words_read cues first".split())
    for c in cases:
        w, a = texts[c["text"]], places[c["id"]]["after"].split()
        k = next(i for i in range(len(w)) if w[i:i + len(a)] == a) + len(a)
        e = k
        while e < min(len(w), k + NEXT) and not ASK.match(w[e]):  # stop at the next question
            e += 1
        hits = [i for i in range(k, e) if CUE.match(w[i])]
        out.writerow([c["id"], c["text"], e - k, len(hits), " ".join(w[hits[0] - 8:hits[0] + 12]) if hits else ""])
        if hits:
            print(c["id"], c["text"], e - k, len(hits)); [print("    ", " ".join(w[i - 7:i + 8])) for i in hits[:7]]
