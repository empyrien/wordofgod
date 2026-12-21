"""Regenerate the tables in a temporary directory and compare exact bytes."""

from pathlib import Path
from tempfile import TemporaryDirectory

from scan import FIELDS, HERE, arguments, compute


if __name__ == "__main__":
    args = arguments()
    with TemporaryDirectory() as scratch:
        out = Path(scratch)
        compute(args.inventory, args.school, args.quran, out)
        failures = [
            name
            for name in [*(f"{table}.tsv" for table in FIELDS), "panel-counts.tsv"]
            if (HERE / name).read_bytes() != (out / name).read_bytes()
        ]
        if failures:
            raise SystemExit("Byte mismatch in " + ", ".join(failures))
    print("Verified every generated table.")
