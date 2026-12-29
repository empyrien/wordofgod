"""Compare the two lists of index.csv with Browne's table by root. Writes witnesses.csv and prints the counts."""

import csv
from collections import defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from index import fold  # noqa: E402

WEAK = str.maketrans("ويى", "ااا")
# Labels of BB00003 that stand on another gate's text: III.13 on III.12, and by last-gate/nine.md XIX.18 on XV.12 and XVIII.17 on XIX.18.
LABELS = [((3, 13), (3, 12)), ((19, 18), (15, 12)), ((18, 17), (19, 18))]


def flat(root):
    """Hamza and the weak letters alternate between the forms of one root, so they count as one sign."""
    return root.translate(WEAK)


def active(word):
    """The root of a فاعل form."""
    word = fold(word)
    if len(word) == 4 and word[1] == "ا":
        return word[0] + word[2:]
    return word


def roots(word):
    """Every root that one of Browne's forms could have."""
    w = fold(word)
    out = {w}
    if len(w) == 4 and w[1] == "ا":
        out.add(w[0] + w[2:])                        # فاعل
    if len(w) == 4 and w[2] in "اي":
        out.add(w[:2] + w[3])                        # فعال فعيل
    if len(w) == 3 and w[2] == "ا":
        out.add(w[:2] + "ي")                         # فعاء, hamza unwritten
    if w[0] == "م" and len(w) == 4:
        out.add(w[1:])                               # مفعل
        if w[2] in "اي":
            out.add(w[1] + "و" + w[3])               # hollow
    if w[0] == "م" and len(w) == 3:
        out.add(w[1:] + "ي")
        out.add(w[1:] + w[2])                        # ممد
    if len(w) == 4 and w[2] == "و":
        out.add(w[:2] + w[3])                        # فعول
    if len(w) == 5 and w.endswith("ان"):
        out.add(w[:3])                               # فعلان
    if w[0] == "م" and len(w) == 5:
        if w[3] == "و" or w[3] == "ا":
            out.add(w[1:3] + w[4])                   # مفعول مفتاح
        if w[2] in "ات":
            out.add(w[1] + w[3:])                    # مفاعل مفتعل
        if w[1] in "نت":
            out.add(w[2:])                           # منفعل متفعل
    return {flat(r) for r in out}


def place(unit, gate):
    """In unit IX the scribe puts the missing name راتق seventh. The lists have it seventeenth, after the same ten names."""
    if unit == 9 and gate == 7:
        return 9, 17
    if unit == 9 and 8 <= gate <= 17:
        return 9, gate - 1
    return unit, gate


def main():
    rows = list(csv.DictReader((HERE / "index.csv").open(encoding="utf8")))
    printed = {place(int(r["unit"]), int(r["gate"])): r
               for r in csv.DictReader((HERE / "browne.csv").open(encoding="utf8"))}
    long_book = {(int(r["unit"]), int(r["gate"])): r["heading"] or ("heading" if r["heading_paragraph"] else "") for r in rows}
    for wrong, right in LABELS:
        long_book[right], long_book[wrong] = long_book[wrong], long_book[right]
    out = []
    for r in rows:
        at = int(r["unit"]), int(r["gate"])
        b = printed[at]
        candidates = roots(b["name"]) | (roots(b["other"]) if b["other"] else set()) if b["name"] else set()
        a, c = flat(active(r["middle"])), flat(active(r["second"]))
        hit = "no name" if not candidates else {(1, 1): "both", (1, 0): "BB00016", (0, 1): "BB00352", (0, 0): "neither"}[
            int(a in candidates), int(c in candidates)]
        out.append(dict(unit=at[0], gate=at[1], bb00016=r["middle"], bb00352=r["second"], browne=b["name"],
                        other=b["other"], status=b["status"], long_book=long_book[at], lists="agree" if a == c else "differ", browne_agrees=hit))
    return out


if __name__ == "__main__":
    rows = main()
    with (HERE / "witnesses.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    count = defaultdict(int)
    for r in rows:
        count[r["lists"], r["browne_agrees"]] += 1
    print(dict(count))
    for r in rows:
        if r["lists"] == "differ" or r["browne_agrees"] not in ("both", "no name"):
            print(f"{r['unit']}.{r['gate']}", r["bb00016"], "|", r["bb00352"], "|", r["browne"], r["other"], "|", r["long_book"], "|", r["lists"],
                  r["browne_agrees"], r["status"])
    for name in ("bb00016", "bb00352"):
        seen = defaultdict(list)
        for r in rows:
            seen[flat(active(r[name]))].append(f"{r['unit']}.{r['gate']}")
        print(name, "repeated roots", [v for v in seen.values() if len(v) > 1])
