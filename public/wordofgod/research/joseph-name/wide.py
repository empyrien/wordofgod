"""Ḥusayn within 300 words of each figure of Joseph, across paragraph borders. Made after the result was known.

Usage: python3 wide.py COLLECTION [--show]
"""
import csv
import sys
from pathlib import Path

import score
from extract import FORMS, HERE, inventory, letters
from names import HUSAYN

REACH = 300


def main():
    want = {}
    for p in score.load().values():
        if p["author"] == "BH" and p["name"] == "joseph" and "F" in (p["a"]["who"], p["b"]["who"]):
            want.setdefault(p["pin"], set()).add(int(p["paragraph"]))
    rows = []
    for pin, _, raw in inventory.records(Path(sys.argv[1]), "BH"):
        if pin not in want:
            continue
        pieces = [(n, w) for n, para in enumerate(inventory.paragraphs(raw), 1) for w in para.split()]
        words = [letters(w) for _, w in pieces]
        other = [i for i, w in enumerate(words) if HUSAYN.fullmatch(w)]
        for n in sorted(want[pin]):
            at = [i for i, w in enumerate(words) if pieces[i][0] == n and FORMS["joseph"].fullmatch(w)]
            near = [(abs(i - j), j) for i in at for j in other if abs(i - j) <= REACH]
            if near:
                gap, j = min(near)
                rows.append((pin, n, pieces[j][0], gap))
                if "--show" in sys.argv:
                    for j in sorted({j for _, j in near}):
                        print(pin, f"Joseph ¶{n}, Ḥusayn ¶{pieces[j][0]}", "|", " ".join(w for _, w in pieces[max(0, j - 18):j + 14]), "\n")
    with open(HERE / "wide.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pin", "joseph_paragraph", "husayn_paragraph", "words_apart"])
        w.writerows(rows)
    print(len(rows), "of", sum(map(len, want.values())), "places")


if __name__ == "__main__":
    main()
