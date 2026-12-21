"""List the other photographed copies of the silent tablets of this batch.

python3 elsewhere.py COLLECTION

Reads the catalogue and results.csv. Writes elsewhere.csv: place, catalogue number, volume, page, shelfmark and link. Prints counts only.
"""
import csv, sys
sys.dont_write_bytecode = True
from collections import Counter
from pathlib import Path
from places import HERE, PAGE, C


def main(folder):
    catalog = C.K.inventory.catalog(Path(folder))
    links = lambda pin: [(p[1], int(p[2]), m[2].strip(), m[1].strip()) for m in C.LINK.finditer(catalog[pin]["Manuscripts"]) if (p := PAGE.search(m[1]))]
    with open(HERE / "results.csv", encoding="utf-8") as f:
        silent = [r for r in csv.DictReader(f) if r["kind"] == "silent"]
    rows = [dict(place=r["place"], pin=r["pin"], volume=v, page=n, shelfmark=mark, viewer=url)
            for r in silent for v, n, mark, url in links(r["pin"]) if v != r["volume"]]
    with open(HERE / "elsewhere.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    print(len(silent), "silent tablets here,", len({r["pin"] for r in rows}), "also linked in another volume:",
          Counter(v for v, _ in {(r["volume"], r["pin"]) for r in rows}).most_common(5))
    every = [{v for v, *_ in links(pin)} for pin, row in catalog.items() if pin.startswith("BH") and not row["Recipient"].strip()]
    print(sum(len(v) > 0 for v in every), "silent tablets linked in all,", sum(len(v) > 1 for v in every), "of them in more than one volume")


if __name__ == "__main__":
    main(sys.argv[1])
