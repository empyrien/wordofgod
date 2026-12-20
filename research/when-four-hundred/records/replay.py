"""Recreate the follow-up experiments from the six sources of the parent study."""

import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

HERE = Path(__file__).resolve().parent
KEYS = ("collection", "updated", "volumes", "school", "history", "typed")
PROGRAMS = (
    ("readings", 3, "guesses.csv bb-ranks.csv sources.json"),
    ("compare", 3, "answers.csv scores.json"),
    ("corners", 6, "corner-guesses.csv.gz corner-sources.json"),
    (
        "corner_score",
        6,
        "corner-answers.csv.gz corner-results.json gap-counts.csv.gz within-forty.csv.gz",
    ),
    ("sunset", 6, "sunset-guesses.csv.gz sunset-sources.json"),
    (
        "sunset_score",
        6,
        "sunset-answers.csv.gz sunset-chances.json sunset-lengths.csv.gz sunset-equalities.csv.gz",
    ),
    ("mirror", 6, "mirror-guesses.csv.gz mirror-sources.json"),
    (
        "mirror_score",
        6,
        "mirror-answers.csv.gz mirror-results.json mirror-centres.json mirror-intervals.csv.gz mirror-radii.csv.gz mirror-pairs.csv.gz",
    ),
    ("gates", 6, "gate-guesses.csv.gz gate-sources.json"),
    ("gate_score", 6, "gate-answers.csv.gz gate-results.json gate-flanks.csv.gz"),
    ("controls", 0, "controls.json"),
    ("between", 6, "middle-guesses.csv.gz middle-sources.json"),
    (
        "between_score",
        6,
        "middle-answers.csv.gz middle-results.json middle-pairs.csv.gz middle-heads.csv.gz",
    ),
    ("bounty", 3, "bounty-guesses.csv.gz bounty-sources.json"),
    (
        "bounty_score",
        3,
        "bounty-answers.csv.gz bounty-results.json bounty-pairs.csv.gz",
    ),
    ("reckon", 6, "reckon-guesses.csv.gz reckon-sources.json"),
    ("reckon_score", 6, "reckon-answers.csv.gz reckon-results.json"),
)


def run(opts):
    start = monotonic()
    inputs = [getattr(opts, k).resolve(strict=True) for k in KEYS]
    with TemporaryDirectory(prefix="fourhundred-") as tmp:
        dest = Path(tmp)
        files = set()
        for name, count, products in PROGRAMS:
            command = [
                sys.executable,
                "-E",
                "-B",
                HERE / (name + ".py"),
                *inputs[:count],
                "--out",
                dest,
            ]
            print("Running", name, flush=True)
            subprocess.run(command, cwd=HERE, check=True)
            # The next study can use the previous ledgers to flag exposure.
            # Check these now, before using anything saved in this checkout.
            for file in products.split():
                if (dest / file).read_bytes() != (HERE / file).read_bytes():
                    raise ValueError("Mismatch " + file)
                files.add(file)
            print(
                f"{len(files)} files identical after {monotonic() - start:.1f} s",
                flush=True,
            )
        for location in (HERE, dest):
            found = {
                p.name
                for p in location.iterdir()
                if p.suffix in {".json", ".gz", ".csv"}
            }
            if files != found:
                raise ValueError("Unexpected file set " + str(files ^ found))
        if (HERE / "audit.py").exists():
            subprocess.run(
                [sys.executable, "-E", "-B", HERE / "audit.py"], cwd=HERE, check=True
            )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser()
    for key in KEYS:
        parser.add_argument("--" + key, required=True, type=Path)
    run(parser.parse_args())
