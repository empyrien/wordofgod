"""Reproduce the inventory and INBA 29 context counts for spelling-plan.md.

Reads one public catalogue entry. Does not run a search or evaluate photographs.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import importlib.util
from pathlib import Path
import re
import tarfile

from corpus import inventory, ROOT

PIN = "BB00003"
UNIT = re.compile(r"^\[واحد\s+(\d+)\s+باب\s+(\d+)")
TYPING = "4b66895c7ad2398447f46a7b99255b798ff3dc0b430d50fd559dceb993862bcc"


def read_record(folder):
    rows = inventory.catalog(folder)
    assert PIN in rows
    for name, checksum in inventory.SNAPSHOT["sha256"].items():
        if not name.startswith("original-"):
            continue
        path = folder / name
        if sha256(path.read_bytes()).hexdigest() != checksum:
            raise ValueError(f"Unexpected archive {name}")
        with tarfile.open(path, "r:") as archive:
            for item in archive:
                if item.isfile() and Path(item.name).name == PIN + ".txt":
                    return inventory.paragraphs(archive.extractfile(item).read())
    raise ValueError("No Book of Names in the collection")


def anchors(words):
    # Require both frame boundaries and the next two tokens, leaving X, Y, Z free.
    for i in range(2, len(words) - 4):
        if tuple(words[i - 2:i]) == ("سلطان", "لا") and tuple(words[i + 1:i + 3]) == ("و", "فرد"):
            yield i, words[i], words[i + 3], words[i + 4]


def reference(folder):
    heading = number = unit = gate = ""
    for p, paragraph in enumerate(read_record(folder), 1):
        if paragraph.startswith("[واحد"):
            m = UNIT.match(paragraph)
            number, heading = p, paragraph
            unit, gate = map(int, m.groups()) if m else ("", "")
        words = inventory.normalize(paragraph).split()
        for i, x, y, z in anchors(words):
            yield [p, i + 1, number, unit, gate, x, y, z, heading]


def inba(path):
    data = path.read_bytes()
    if sha256(data).hexdigest() != TYPING:
        raise ValueError("Use the textutil export specified in names-photographs/README.md")
    spec = importlib.util.spec_from_file_location("openings_check", ROOT / "names-order/check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    words, places, _ = module.tokens_by_location(data.decode("utf-8"))
    for i, x, y, z in anchors(words):
        line, page = places[i]
        yield [line, page, i + 1, x, y, z]


def save(path, header, values):
    with path.open("x", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(values)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--inba29", type=Path)
    a = p.parse_args()
    a.out.mkdir(exist_ok=False, parents=True)
    rows = list(reference(a.collection))
    save(a.out / "frames.csv", "paragraph position label_paragraph unit gate X Y Z label", rows)
    counts = Counter((row[3], *row[5:8]) for row in rows)
    save(a.out / "units.csv", "unit X Y Z count", ([*k, n] for k, n in sorted(counts.items(), key=str)))
    print(len(rows), "inventory frames,", sum(not r[3] for r in rows), "unallocated.")
    if a.inba29:
        comparison = list(inba(a.inba29))
        save(a.out / "inba29.csv", "line page token X Y Z", comparison)
        print(len(comparison), "INBA 29 frames.")


if __name__ == "__main__":
    main()
