"""Obtain the three original embedded figures locally from two identified PDFs.
No OCR, recompression or redrawing. Supply the directory containing the two PDFs.
"""

from hashlib import sha256
from pathlib import Path
import csv
import sys

from pypdf import PdfReader
from savuj import DIGEST
from tiles import ANK, KON


def extract(source, out):
    with Path(__file__).with_name("witnesses.tsv").open(encoding="utf-8") as fh:
        catalog = {
            r["local_name"]: r["sha256"] for r in csv.DictReader(fh, delimiter="\t")
        }
    figures = [
        ("savuj.pdf", 11, 0, "savuj.jpg", DIGEST),
        ("cakin.pdf", 19, 0, "cak19-0.jpg", ANK),
        ("cakin.pdf", 19, 1, "cak19-1.jpg", KON),
    ]
    out.mkdir(exist_ok=True, parents=True)
    for name, n, i, dest, expected in figures:
        pdf = source / name
        if sha256(pdf.read_bytes()).hexdigest() != catalog[name]:
            raise ValueError(f"Edition mismatch in {name}")
        data = PdfReader(pdf).pages[n - 1].images[i].data
        if sha256(data).hexdigest() != expected:
            raise ValueError(f"Check extraction of {dest}")
        target = out / dest
        if target.exists():
            if target.read_bytes() != data:
                raise FileExistsError(target)
        else:
            with target.open("xb") as f:
                f.write(data)
        print(name, n, i, dest, len(data))


if __name__ == "__main__":
    extract(*map(Path, sys.argv[1:]))
