"""Places where the text itself says whose namesake a coded person is, and letters called out alone beside a coded name.

python3 selfcheck.py COLLECTION
"""
import csv, importlib.util, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("name_code", HERE / "code.py")
X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
SAME = {"باسمي", "باسمنا", "باسمه", "بسمي", "سمي", "سميي", "همنام", "باسمك", "باسم", "اسمي", "اسمه"}
OWN = {"باسمي", "باسمنا", "همنام", "سميي"}
rows = []
for pin, row, raw in X.K.inventory.records(Path(sys.argv[1])):
    if not pin.startswith("BH"):
        continue
    w = X.tokens(raw)
    alone = []
    for i in range(1, len(w) - 1):
        if w[i - 1] in ("يا", "ايها") and (w[i] in X.LETTER) and w[i + 1] not in ("قبل", "بعد") and w[i] not in ("ا", "يا", "ها"):
            alone.append((i, X.LETTER[w[i]]))
    for i, a, b in X.codes(w):
        k = X.kind(a, b)
        if k not in ("initial", "letters", "nabil"):
            continue
        near = w[max(0, i - 14):i + 10]
        if OWN & set(near) or any(x == "سمي" and y in ("حضرت", "مقصود", "المقصود", "جمال", "الله") for x, y in zip(near, near[1:])):
            rows.append(dict(pin=pin, why="namesake words nearby", coded=f"{a[1]} {w[i]} {b[1]}", words=" ".join(near)))
        if k != "nabil" and alone and "يا" in w[max(0, i - 3):i]:
            rows.append(dict(pin=pin, why="letter called alone: " + " ".join(f"{l}({j - i:+d})" for j, l in alone), coded=f"{a[1]} {w[i]} {b[1]}", words=" ".join(w[max(0, i - 4):i + 6])))
with open(HERE / "selfcheck.csv", "w", newline="", encoding="utf-8") as f:
    c = csv.DictWriter(f, ["pin", "why", "coded", "words"], lineterminator="\n"); c.writeheader(); c.writerows(rows)
for r in rows: print(" | ".join(r.values()))
