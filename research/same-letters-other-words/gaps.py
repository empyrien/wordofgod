"""Which gates of the long book have text in BB00003, in Browne's two volumes and in INBA 29. Prints the comparison."""

import csv
from math import comb
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from index import fold  # noqa: E402

ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX".split()
# Openings that openings.csv spells or splits differently, and IX.16, read on typed page 201 of the Ocean of Lights edition.
READ = {(9, 14), (9, 15), (9, 16), (10, 3), (10, 13), (11, 6), (19, 17)}


def show(gates):
    return " ".join(f"{ROMAN[u - 1]}.{g}" for u, g in sorted(gates)) or "none"


def read(path):
    return list(csv.DictReader(path.open(encoding="utf8")))


def sets():
    rows = read(HERE / "witnesses.csv")
    return ({(int(r["unit"]), int(r["gate"])) for r in rows if r["long_book"]},
            {(int(r["unit"]), int(r["gate"])) for r in rows if r["status"] == "text"})


def inba():
    """Units VIII-XIX: gates whose name opens a section of INBA 29, from names-order/openings.csv."""
    places = {}
    for r in read(HERE / "index.csv"):
        if int(r["unit"]) >= 8:
            places.setdefault(fold(r["opening"]), []).append((int(r["unit"]), int(r["gate"])))
    seen, other = set(READ), set()
    for r in read(HERE.parent / "names-order/openings.csv"):
        name = re.sub("^ال", "", fold(r["epithet_1"]))
        found = places.get(name, [])
        (seen.add(found[0]) if len(found) == 1 else other.add(name))
    return seen, other


if __name__ == "__main__":
    a, b = sets()
    c, other = inba()
    print("gates with text: BB00003", len(a), "| Browne", len(b), "| both", len(a & b), "| only BB00003:", show(a - b), "| only Browne:", show(b - a))
    for name, start, end, books in (("II.10-VI.19", (2, 10), (6, 19), {"BB00003": a, "BBF. 10": b}),
                                    ("VIII.1-XI.19", (8, 1), (11, 19), {"BB00003": a, "BBF. 9": b, "INBA 29": c}),
                                    ("XII.1-XIX.19", (12, 1), (19, 19), {"BB00003": a, "BBF. 9": b, "INBA 29": c})):
        span = {(u, g) for u in range(1, 20) for g in range(1, 20) if start <= (u, g) <= end}
        print(f"\n{name}, {len(span)} gates")
        for book, gates in books.items():
            print(f"  {book:8} " + ("without text: " + show(span - gates) if start[0] < 12 else "with text: " + show(span & gates)))
        x, y = span - a, span - b
        if start[0] < 12:
            n, m, k, same = len(span), len(x), len(y), len(x & y)
            p = sum(comb(m, i) * comb(n - m, k - i) for i in range(same, min(m, k) + 1)) / comb(n, k)
            print(f"  shared by BB00003 and Browne {same} of {m} and {k}. By random draw {p:.2g}")
    print("\nINBA 29 openings left unplaced by the script:", " ".join(sorted(other)))
