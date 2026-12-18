"""Collect passages where several letters and several ranked persons (or the place of a letter) are named together.

python3 screen.py COLLECTION   writes passages.csv and prints counts only.
"""
import csv
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
sys.path.insert(0, str(HERE.parent / "letter-meanings"))
from extract import PLACE, letter, plain
from inventory import paragraphs, records

# Ranks, highest first. علي cannot be told from the preposition in these spellings, and God is named everywhere,
# so neither counts alone or with the other.
RANK = {
    1: "توحيد وحدانيه احديه الوهيه ربوبيه",
    2: "محمد نبوه رسول نبي رساله",
    3: "ولايه ولي امير وصايه وصي",
    4: "فاطمه بتول زهراء",
    5: "حسن",
    6: "حسين",
    7: "ائمه امامه جعفر موسي قايم قائم",
    8: "شيعه ابواب اركان",
}
TERM = {w: r for r, ws in RANK.items() for w in ws.split()}
PLACEWORDS = set("تقدم قدم مقدم المقدم تقديم مقدما مقدمه تاخر اخر اخرت موخر الموخر تاخير سبق سبقت سابق قبل بعد "
                 "اول الاول اولها اوله اولا اخرها اخره الاخر ابتدا ابتداء بدء بدا ختم ختمت خاتم ترتيب".split())
SPAN, BEFORE, AFTER, NEAR = 45, 15, 30, 6


def rank(word):
    word = word.replace("ة", "ه")
    for pre in ("وبال", "وال", "بال", "فال", "لل", "ال", "و", "ب", "ل", ""):
        if word.startswith(pre) and word[len(pre):] in TERM:
            return TERM[word[len(pre):]]
    return None


def hits(text):
    words = text.split()
    p = [plain(w) for w in words]
    at = [(i, letter(w)) for i, w in enumerate(p)]
    at = [(i, l) for i, l in at if l and (i == 0 or p[i - 1] not in PLACE)]
    ranks = [(i, rank(w)) for i, w in enumerate(p)]
    ranks = [(i, r) for i, r in ranks if r]
    weak = [i for i, w in enumerate(p) if w in ("علي", "الله", "لله")]
    runs = []
    for i, l in at:
        a, b = i, i + SPAN
        ls = {m for j, m in at if a <= j < b}
        rs = {r for j, r in ranks if a <= j < b}
        order = bool(PLACEWORDS & set(p[max(0, i - NEAR):i + NEAR + 1]))
        kind = ""
        if len(ls) > 1 and (len(rs) > 1 or rs and any(a <= j < b for j in weak)):
            kind = "R"
        elif len(ls) > 1 and order:
            kind = "O"
        if kind:
            if runs and i - runs[-1][1] <= BEFORE + AFTER:
                runs[-1][1] = i
                runs[-1][2] |= {kind}
            else:
                runs.append([i, i, {kind}])
    for i, j, kind in runs:
        a, b = max(0, i - BEFORE), min(len(words), j + AFTER + SPAN // 3)
        yield a, " ".join(words[a:b]), "".join(sorted(kind)), " ".join(p[i:i + 12])


def main():
    rows, seen = [], set()
    for prefix in ("BB", "BH"):
        for pin, _, raw in records(Path(sys.argv[1]), prefix):
            for n, para in enumerate(paragraphs(raw), 1):
                for a, text, kind, key in hits(para):
                    if key in seen:
                        continue
                    seen.add(key)
                    rows.append([prefix, pin, n, a, kind, text])
    random.Random(1213).shuffle(rows)
    with open(HERE / "passages.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "author", "text", "paragraph", "word", "kind", "passage"])
        for k, r in enumerate(rows, 1):
            w.writerow([f"R{k:03d}", *r])
    for prefix in ("BB", "BH"):
        for kind in ("R", "O", "OR"):
            s = [r for r in rows if r[0] == prefix and r[4] == kind]
            print(prefix, kind, len(s), "texts", len({r[1] for r in s}), "words", sum(len(r[5].split()) for r in s))


if __name__ == "__main__":
    main()
