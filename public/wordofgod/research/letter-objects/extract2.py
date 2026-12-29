"""Second part of the reading, after protocol-2.md: the 446 passages not in the first sample.

Usage: python3 extract2.py COLLECTION QURAN_JSON FOLDER
Writes places-2.csv here and four reading sheets, sheet-1.txt to sheet-4.txt, to FOLDER.
"""
import csv
import importlib.util
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("letter_objects_extract", HERE / "extract.py")
ex = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)
SEED2 = 20261216
SHEETS = 4


def main():
    folder, qpath, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    qt, _, _ = ex.text.quran(qpath)
    qset = set(ex.sq.grams([ex.text.key(t) for t in qt], ex.mq.RUN))
    bab, baha = ex.sq.load(folder, "BB"), ex.sq.load(folder, "BH")
    cov = ex.covered(baha, ex.mq.matches(bab, baha, qset))
    rows = ex.frame()
    for r in rows:
        pieces = baha[r["text"]][1][int(r["paragraph"]) - 1][2]
        a, n = int(r["word"]), len(r["passage"].split())
        if pieces[a:a + n] != r["passage"].split():
            raise ValueError(f"passage {r['id']} does not match the collection")
        r["a"], r["b"] = a, a + n - 1
        r["touch"] = int(ex.touches(cov[r["text"], int(r["paragraph"])], a, a + n - 1))
    first = {r["id"] for r in random.Random(ex.SEED).sample(rows, ex.SAMPLE)}
    with open(HERE / "places.csv", encoding="utf-8") as f:
        if {p["frame_id"] for p in csv.DictReader(f)} != first:
            raise ValueError("the first sample does not rebuild")
    rest = [r for r in rows if r["id"] not in first]
    random.Random(SEED2).shuffle(rest)
    for i, r in enumerate(rest, 101):
        r["place_id"] = f"P{i:03}"
    bounds = [round(len(rest) * k / SHEETS) for k in range(SHEETS + 1)]
    with open(HERE / "places-2.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["place_id", "frame_id", "text", "paragraph", "first", "last", "touch", "sheet"])
        for s in range(SHEETS):
            for r in rest[bounds[s]:bounds[s + 1]]:
                w.writerow([r["place_id"], r["id"], r["text"], r["paragraph"], r["a"], r["b"], r["touch"], s + 1])
    for s in range(SHEETS):
        part = rest[bounds[s]:bounds[s + 1]]
        with open(out / f"sheet-{s + 1}.txt", "w", encoding="utf-8") as f:
            for r in part:
                paras = baha[r["text"]][1]
                p = int(r["paragraph"])
                pieces = paras[p - 1][2]
                left = [w for _, _, q in paras[max(0, p - 3):p - 1] for w in q + ["¶"]] + pieces[:r["a"]]
                right = pieces[r["b"] + 1:] + [w for _, _, q in paras[p:p + 3] for w in ["¶"] + q]
                body = " ".join(pieces[r["a"]:r["b"] + 1])
                f.write(f"{r['place_id']}\n{' '.join(left[-ex.CONTEXT:])} ⟦{body}⟧ {' '.join(right[:ex.CONTEXT])}\n\n")
        print(f"sheet-{s + 1}: {part[0]['place_id']}-{part[-1]['place_id']}, {len(part)} items")


if __name__ == "__main__":
    main()
