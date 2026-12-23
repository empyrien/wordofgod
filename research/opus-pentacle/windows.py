"""Regenerate 24 masked viewing windows using macOS sips and the public JPEGs."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from random import Random
import subprocess

HERE = Path(__file__).resolve().parent
SCANS = {
    "as35": "ba02a4f441160336ba7aae27913f8ee9f07258868479c2a660c71333ab56a3ec",
    "protection": "836ff3a99c0a3c70864d73750d12d43ac027892e89170efc720cee318923c7e0",
}


def assignments():
    with (HERE / "frames.csv").open(encoding="utf8", newline="") as f:
        areas = list(csv.DictReader(f))
    rng = Random(81311420)
    for label, scan in (("A", "as35"), ("B", "as35"), ("C", "protection"), ("D", "protection")):
        batch = [q for q in areas if q["plate"] == scan]
        if len(batch) != 6 or len({q["region"] for q in batch}) != 6:
            raise ValueError(scan)
        rng.shuffle(batch)
        for i, q in enumerate(batch, 1):
            yield dict(session=label, order=i, id=f"{rng.getrandbits(36):09x}", **q)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scans", type=Path)
    p.add_argument("output", type=Path, help="new directory for four packets")
    args = p.parse_args()
    for scan, digest in SCANS.items():
        if sha256((args.scans / (scan + ".jpg")).read_bytes()).hexdigest() != digest:
            raise SystemExit("Wrong scan " + scan)
    rows = list(assignments())
    if len({q["id"] for q in rows}) != len(rows):
        raise ValueError("duplicate ID")
    args.output.mkdir(parents=True, exist_ok=False)
    for session in "ABCD":
        batch = args.output / session
        batch.mkdir()
        names = []
        for q in rows:
            if q["session"] != session:
                continue
            source = args.scans / (q["plate"] + ".jpg")
            detail = batch / (q["id"] + ".png")
            subprocess.run(["sips", "--cropToHeightWidth", q["h"], q["w"],
                            "--cropOffset", q["y"], q["x"], source,
                            "--out", detail, "-s", "format", "png"],
                           check=True, stdout=subprocess.DEVNULL)
            if q["plate"] == "as35":
                width = 2 * int(q["w"])
                subprocess.run(["sips", "--resampleWidth", str(width), detail],
                               check=True, stdout=subprocess.DEVNULL)
            q["sha256"] = sha256(detail.read_bytes()).hexdigest()
            names.append(detail.name)
        prompt = (HERE / "instruction.txt").read_text(encoding="utf8").rstrip()
        (args.output / (session + ".txt")).write_text(
            "\n".join([prompt, *names, ""]), encoding="utf8"
        )
    with (args.output / "views.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
