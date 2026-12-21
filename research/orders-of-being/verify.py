"""Recompute the machine inventory and compare each output byte for byte."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from being_inventory import FILES, HERE, compute


def verify(base, school):
    with TemporaryDirectory() as tmp:
        target = Path(tmp)
        compute(base, school, target)
        different = [
            name
            for name in FILES
            if (HERE / name).read_bytes() != (target / name).read_bytes()
        ]
        if different:
            raise SystemExit("Inventory differs: " + ", ".join(different))
    print(f"Verified {len(FILES)} inventory outputs.")


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
