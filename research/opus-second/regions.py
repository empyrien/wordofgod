"""Reproduce the coordinates for the separate point check. See facsimiles.md.

The verification used the local macOS sips viewer on already obtained public
JPEG files. This script does not download, alter or publish originals.
"""
import argparse
from csv import DictReader
from hashlib import sha256
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scans", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    with (HERE / "readings/leaves.csv").open(encoding="utf-8", newline="") as src:
        table = {r["scan"]: r for r in DictReader(src)}
    with (HERE / "readings/regions.csv").open(encoding="utf-8", newline="") as src:
        regions = list(DictReader(src))
    assert len({r["id"] for r in regions}) == len(regions) == 9
    a.output.mkdir(exist_ok=False, parents=True)
    for r in sorted(regions, key=lambda q: q["id"]):
        file = a.scans / (r["scan"] + ".jpg")
        if sha256(file.read_bytes()).hexdigest() != table[r["scan"]]["sha256"]:
            raise SystemExit("Different source file " + file.name)
        extract = a.output / (r["id"] + ".png")
        subprocess.run(["sips", "--cropToHeightWidth", r["h"], r["w"], "--cropOffset",
                        r["y"], r["x"], file, "--out", extract, "-s", "format", "png"],
                       check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["sips", "--resampleWidth", "320", extract], check=True, stdout=subprocess.DEVNULL)
        print(r["id"], sha256(extract.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
