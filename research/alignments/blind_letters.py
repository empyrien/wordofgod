"""Make shuffled cell views from the embedded jpg in the Tehran figure."""

import argparse
from hashlib import sha256
from pathlib import Path
import subprocess

from savuj import DIGEST

READERS = ["pine", "birch"]
# Inner rulings can bend. Measured against radii 73-129 of the 980 x 1279 image.
CENTRES = [
    112.65,
    132.725,
    154.75,
    175.4,
    195.125,
    213.775,
    229.1,
    246.575,
    264.1,
    280.55,
    298.7,
    315.575,
    333.05,
    349.5,
    366.775,
    384.5,
    401.975,
    420.875,
    439.725,
    456.475,
]


def shuffle(label):
    return sorted(
        range(1, 21), key=lambda i: sha256(f"inner-{label}-{i}".encode()).digest()
    )


def write(viewer, source, out):
    assert sha256(source.read_bytes()).hexdigest() == DIGEST
    out.mkdir(parents=True, exist_ok=True)
    for k in READERS:
        angles = ",".join(str(CENTRES[i - 1]) for i in shuffle(k))
        subprocess.run(
            [
                viewer.resolve(),
                source,
                "544",
                "675",
                "4.1",
                "135",
                "238",
                out / (k + ".png"),
                angles,
                "5",
                "102",
            ],
            check=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("viewer", "source", "out"):
        parser.add_argument(field, type=Path)
    opts = parser.parse_args()
    write(opts.viewer, opts.source, opts.out)
