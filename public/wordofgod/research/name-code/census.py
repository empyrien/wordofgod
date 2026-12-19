"""Every text in which at least three letters are called, one after another, in at least three places. Both authors. Descriptive.

python3 census.py COLLECTION
"""
import csv, importlib.util, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("name_code", HERE / "code.py")
X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
FULL = {"الف", "باء", "تاء", "ثاء", "جيم", "حاء", "خاء", "دال", "ذال", "راء", "زاء", "سين", "شين", "صاد", "ضاد", "طاء", "ظاء", "عين", "غين", "فاء", "قاف", "كاف", "لام", "ميم", "نون", "هاء", "واو", "ياء"}
CALL = {"يا", "ايها", "ايتها"}


def letter(w, before):
    x = w.removeprefix("ال") if w != "الف" else w
    if w == "را" or (w in ("ايها",)):
        return None
    if w in ("يا", "ا") and before != "يا":
        return None
    return X.LETTER.get(w) or (X.LETTER.get(x) if x in FULL else None)


rows = []
for pin, row, raw in X.K.inventory.records(Path(sys.argv[1])):
    found = []
    for n, p in enumerate(X.K.inventory.paragraphs(raw), 1):
        w = X.K.normalize(p).split()
        i = 1
        while i < len(w):
            before = w[i - 1]
            if before in CALL or (before in ("حرف", "الحرف") and i > 1 and w[i - 2] in CALL):
                l = letter(w[i], "يا" if before in CALL else before)
                if l and not (w[i] == "يا" and i + 1 < len(w) and (w[i + 1] in CALL or letter(w[i + 1], "يا") and w[i + 1] not in ("قبل",))):
                    j, block = i + 1, [l]
                    while j + 1 < len(w) and w[j] in ("قبل", "بعد") and letter(w[j + 1], "يا") and w[j + 1] != "را":
                        block = [letter(w[j + 1], "يا")] + block if w[j] == "بعد" else block + [letter(w[j + 1], "يا")]
                        j += 2
                    found.append((n, "".join(block), " ".join(w[max(0, i - 2):i + 5])))
                    i = j
            i += 1
    if len(found) >= 3 and len({(n, c) for n, _, c in found}) >= 3 and len({b for _, b, _ in found}) >= 2:
        rows.append(dict(pin=pin, recipient=row["Recipient"], letters=" ".join(b for _, b, _ in found), paragraphs=" ".join(str(n) for n, _, _ in found), words=" / ".join(c for _, _, c in found)))
with open(HERE / "census.csv", "w", newline="", encoding="utf-8") as f:
    c = csv.DictWriter(f, rows[0], lineterminator="\n"); c.writeheader(); c.writerows(rows)
for r in rows:
    print(r["pin"], "|", r["recipient"][:45], "|", r["letters"][:60], "| ¶", r["paragraphs"][:40], "|", r["words"][:330])
