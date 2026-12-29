"""List the frame passages that touch a match with the Báb, with the shared words (test 1, read afterwards).

python3 touching.py COLLECTION QURAN_JSON   writes touching.csv here.
"""
import csv
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("letter_objects_extract", HERE / "extract.py")
lo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lo)
mq, sq, text = lo.mq, lo.sq, lo.text


def main():
    folder, qpath = Path(sys.argv[1]), sys.argv[2]
    qt, _, _ = text.quran(qpath)
    qset = set(sq.grams([text.key(t) for t in qt], mq.RUN))
    bab, baha = sq.load(folder, "BB"), sq.load(folder, "BH")
    found = mq.matches(bab, baha, qset)
    with open(HERE / "touching.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["frame_id", "text", "paragraph", "letters", "bab_text", "bab_paragraph", "shared_words"])
        for r in lo.frame():
            p = int(r["paragraph"])
            _, at, pieces = baha[r["text"]][1][p - 1]
            a = int(r["word"])
            b = a + len(r["passage"].split()) - 1
            for m in found:
                if m["pin"] == r["text"] and m["paragraph"] == p:
                    x, y = at[m["start"]], at[m["end"] - 1]
                    if x <= b and y >= a:
                        w.writerow([r["id"], r["text"], p, r["letters"], m["source"], m["source_paragraph"],
                                    " ".join(pieces[x:y + 1])])


if __name__ == "__main__":
    main()
