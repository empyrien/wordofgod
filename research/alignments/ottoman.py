"""Produce the two independently shuffled letter panels. Uses inspect.swift."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import subprocess

from tiles import ANK, KON

READERS = ("dove", "linnet", "merle")
ANGLE = {
    "Ankara": [
        11.5,
        26.8,
        39.4,
        52.8,
        68.55,
        84.25,
        101.75,
        121.65,
        146,
        172.45,
        192.25,
        208.3,
        224.6,
        242.25,
        260.85,
        278.4,
        297.1,
        317.2,
        335.7,
        353.6,
    ],
    "Konya": [
        7.15,
        25.4,
        43.4,
        62,
        81,
        100.2,
        119.2,
        137.65,
        156.65,
        176.35,
        195.85,
        214.85,
        234.25,
        253.45,
        272.8,
        292.2,
        311.15,
        329.95,
        348.5,
    ],
}
VIEWS = {
    "Ankara": ("cak19-0.jpg", ANK, 234, 187, 7.9, 199, 158, 89.9),
    "Konya": ("cak19-1.jpg", KON, 201, 181, 10.3, 177, 227, 44),
}


def mix(k, name):
    return sorted(
        range(1, len(ANGLE[name]) + 1),
        key=lambda j: sha256(f"q-inside-{k}-{name}-{j}".encode()).digest(),
    )


def views(viewer, src, out):
    out.mkdir(parents=True, exist_ok=True)
    for k in READERS:
        for name, t in VIEWS.items():
            img, digest, x, y, z, w, h, d = t
            assert sha256((src / img).read_bytes()).hexdigest() == digest
            idx = mix(k, name)
            ang = ",".join(str(ANGLE[name][j - 1]) for j in idx)
            subprocess.run(
                [
                    viewer.resolve(),
                    src / img,
                    str(x),
                    str(y),
                    str(z),
                    str(w),
                    str(h),
                    out / f"{k}-{name[0]}.png",
                    ang,
                    "5",
                    str(d),
                ],
                check=True,
            )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("viewer", "src", "out"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    views(a.viewer, a.src, a.out)
