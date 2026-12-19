"""Afterwards: every place in either author with an arc of descent or ascent, and every "letter of ‘Alí / Muḥammad".

python3 arcs.py COLLECTION   writes arcs.csv
"""
import csv
import re
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "partial-inventory"), str(HERE.parent / "letter-meanings")]
from extract import letter, plain
from inventory import paragraphs, records
ARC = re.compile(r"(?:ال)?قوس(?:ي|ين)?(?: \S+)? \S*(?:نزول|صعود)")
NAME = re.compile(r"\bحرف (?:اسم )?(?:علي|محمد)\b")
rows = []
for prefix in ("BB", "BH"):
    texts = set()
    for pin, _, raw in records(Path(sys.argv[1]), prefix):
        for n, para in enumerate(paragraphs(raw), 1):
            words = para.split()
            p = [plain(w) for w in words]
            s = " ".join(w or "-" for w in p)
            for kind, rx in (("arc", ARC), ("letter of", NAME)):
                for m in rx.finditer(s):
                    i = s[:m.start()].count(" ")
                    a, b = max(0, i - 25), i + 30
                    near = sum(1 for w in p[a:b] if letter(w))
                    rows.append([prefix, pin, n, kind, near, " ".join(words[a:b])])
with open(HERE / "arcs.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["author", "text", "paragraph", "kind", "letters named near", "passage"])
    w.writerows(rows)
for prefix in ("BB", "BH"):
    for kind in ("arc", "letter of"):
        r = [x for x in rows if x[0] == prefix and x[3] == kind]
        print(prefix, kind, len(r), "places", len({x[1] for x in r}), "texts", sum(x[4] > 0 for x in r), "with letters")
