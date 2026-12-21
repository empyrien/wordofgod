"""List every tablet of Bahá'u'lláh without a recipient that has a photographed page, with its volumes and where it was read.

python3 rest.py COLLECTION

Reads the catalogue, the places of both batches and the sample of ../recipient-clues. Writes rest.csv: catalogue number, linked volumes,
and read in (earlier study, batch one, batch two, or empty). Prints counts only.
"""
import csv, json, sys
sys.dont_write_bytecode = True
from collections import Counter
from pathlib import Path
from places import C, HERE, PAGE


def main(folder):
    catalog = C.K.inventory.catalog(Path(folder))
    rows = lambda path: list(csv.DictReader(open(path, encoding="utf-8")))
    read = {r["pin"]: "earlier study" for r in rows(HERE.parent / "recipient-clues" / "manuscript-results.csv")}
    read.update({r["pin"]: "batch one" for r in rows(HERE / "places.csv")})
    opened = {r["place"] for r in json.loads((HERE / "readings-2.json").read_text(encoding="utf-8"))["readings"]}
    read.update({r["pin"]: "batch two" for name in ("pilot-2.csv", "places-2.csv") for r in rows(HERE / name) if r["place"] in opened})
    out = []
    for pin, row in catalog.items():
        volumes = sorted({p[1] for m in C.LINK.finditer(row["Manuscripts"]) if (p := PAGE.search(m[1]))})
        if pin.startswith("BH") and volumes and not row["Recipient"].strip():
            out.append(dict(pin=pin, volumes=" ".join(volumes), read_in=read.get(pin, "")))
    with open(HERE / "rest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader(); w.writerows(out)
    print(len(out), "silent tablets with a linked page:", dict(Counter(r["read_in"] or "not read" for r in out)))


if __name__ == "__main__":
    main(*sys.argv[1:])
