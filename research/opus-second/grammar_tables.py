"""Compact the diagnostic tables for review without distributing generated passages."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from shutil import copyfile


def compact(run, destination):
    destination.mkdir(exist_ok=False, parents=True)
    for small in ("counts.csv", "rank.csv"):
        copyfile(run / small, destination / small)
    path = run / "paths.csv"
    check = sha256(path.read_bytes()).hexdigest()
    (destination / "paths.sha256").write_text(f"{check}  paths.csv\n", encoding="utf-8")
    with path.open(encoding="utf-8", newline="") as src, (destination / "positions.csv").open(
            "x", encoding="utf-8", newline="") as out:
        rows = csv.reader(src)
        write = csv.writer(out, lineterminator="\n")
        heading = next(rows)
        assert heading[-1] == "words"
        write.writerow(heading[:-1])
        for row in rows:
            assert len(row) == len(heading) and len(row[-1].split()) == len(row[-2])
            write.writerow(row[:-1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    compact(args.run, args.destination)
