"""Paragraphs where Joseph and Ḥusayn both stand, for the reading in test 3. Usage: python3 names.py COLLECTION"""
import csv
import sys
from pathlib import Path

from extract import FORMS, HERE, PREFIX, inventory, letters
import re

HUSAYN = re.compile(PREFIX + "حسين")
NEAR = 30


def main():
    rows = []
    for author in ("BH", "BB"):
        for pin, _, raw in inventory.records(Path(sys.argv[1]), author):
            for n, para in enumerate(inventory.paragraphs(raw), 1):
                pieces = para.split()
                words = [letters(p) for p in pieces]
                a = [i for i, w in enumerate(words) if FORMS["joseph"].fullmatch(w)]
                b = [i for i, w in enumerate(words) if HUSAYN.fullmatch(w)]
                if a and b:
                    gap, i, j = min((abs(i - j), i, j) for i in a for j in b)
                    lo, hi = min(i, j), max(i, j)
                    rows.append((pin, n, gap))
                    if "--show" in sys.argv and gap <= 80:
                        print(pin, n, "gap", gap, "\n ", " ".join(pieces[max(0, lo - NEAR):hi + NEAR]), "\n")
    with open(HERE / "both-names.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pin", "paragraph", "words_apart"])
        w.writerows(rows)
    print(len(rows), "paragraphs")


if __name__ == "__main__":
    main()
