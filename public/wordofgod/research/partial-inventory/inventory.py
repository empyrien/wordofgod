"""Read the public, pinned Partial Inventory original texts without unpacking the archives."""

import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path, PurePosixPath
import re
import sys
import tarfile

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "blind"))
from predict import normalize

SNAPSHOT = json.loads((HERE / "snapshot.json").read_text(encoding="utf-8"))
PIN = re.compile(r"B[BH][0-9]{5}")
BROWSER = "https://portlandiator.github.io/PI_browser/"


def link(pin, paragraph=1):
    return f"{BROWSER}?id={pin}&paragraph={paragraph}&lang=original"


def contents(folder, name):
    raw = (folder / name).read_bytes()
    if sha256(raw).hexdigest() != SNAPSHOT["sha256"][name]:
        raise ValueError(f"{name} differs from the pinned PI Browser collection")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for item in archive:
            if item.isfile():
                yield PurePosixPath(item.name).name, archive.extractfile(item).read()


def catalog(folder):
    files = dict(contents(folder, "metadata.tar"))
    excluded = set(json.loads(files["withheld-original-ids.json"]))
    csv_data = next(v for k, v in files.items() if k.endswith(".csv"))
    rows = {}
    for row in csv.DictReader(io.StringIO(csv_data.decode("utf-8-sig"), newline="")):
        pin = row["PIN"].strip()
        if not PIN.fullmatch(pin) or pin in excluded:
            continue
        if not any(row[key].replace(",", "").strip() for key in ("Manuscripts", "Publications")):
            continue
        if pin in rows:
            raise ValueError(f"Duplicate inventory ID {pin}")
        rows[pin] = row
    return rows


def paragraphs(raw):
    text = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    return [p.strip() for p in re.split(r"\n[\t ]*\n+", text.strip()) if p.strip()]


def records(folder, prefix=""):
    rows = catalog(folder)
    seen = set()
    for name in SNAPSHOT["sha256"]:
        if not name.startswith("original-"):
            continue
        for filename, raw in contents(folder, name):
            pin = filename.removesuffix(".txt")
            if not pin.startswith(prefix) or pin not in rows:
                continue
            if pin in seen:
                raise ValueError(f"Duplicate original file for {pin}")
            seen.add(pin)
            yield pin, rows[pin], raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path, help="PI_browser/data/collection at the pinned commit")
    parser.add_argument("phrase", help="Contiguous original-language words within a paragraph")
    parser.add_argument("--author", choices=("BB", "BH"), default="")
    args = parser.parse_args()
    query = normalize(args.phrase)
    if not query:
        parser.error("Enter Arabic or Persian words")
    output = csv.writer(sys.stdout)
    output.writerow(["pin", "paragraph", "original_link"])
    for pin, _, raw in records(args.collection, args.author):
        for number, paragraph in enumerate(paragraphs(raw), 1):
            if f" {query} " in f" {normalize(paragraph)} ":
                output.writerow([pin, number, link(pin, number)])


if __name__ == "__main__":
    main()
