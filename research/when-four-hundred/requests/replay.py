"""Recreate the request and pronoun checks from the six sources of the parent study."""

import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

HERE = Path(__file__).resolve().parent
KEYS = ("collection", "updated", "volumes", "school", "history", "typed")
PROGRAMS = (
    ("ask", 3, "asking-guesses.csv.gz asking-sources.json"),
    ("score", 3, "asking-answers.csv.gz asking-scores.json"),
    ("pairs", 3, "pair-guesses.csv.gz key-guesses.csv.gz pair-sources.json"),
    ("pair_score", 3, "pair-answers.csv.gz key-answers.csv.gz pair-scores.json"),
    ("controls", 6, "controls.json"),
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
            # Verify new guesses bytewise before opening them.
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
