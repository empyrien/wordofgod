"""Show independent, shuffled, enlarged cells from the Ankara reproduction."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import subprocess

ANK = "2f6602e8b14e48013cee56dc5b4efa5ae85a2d3504651bd64ce60715562bf101"
KON = "4480aff946a633bbd55e10950eac11f3e8343e1b0715f99be53cd5b61e2da29f"
XY = [
    (182, 144),
    (215, 142),
    (251, 141),
    (288, 142),
    (182, 174),
    (218, 174),
    (254, 173),
    (291, 173),
    (184, 204),
    (220, 204),
    (256, 204),
    (294, 204),
    (187, 233),
    (221, 234),
    (257, 234),
    (293, 234),
]
READERS = ("maple", "acorn", "hickory")


def order(k):
    return sorted(range(16), key=lambda i: sha256(f"dotted-{k}-{i}".encode()).digest())


def views(viewer, src, out):
    assert sha256(src.read_bytes()).hexdigest() == ANK
    out.mkdir(parents=True, exist_ok=True)
    for k in READERS:
        positions = [XY[i] for i in order(k)]
        for t in (0, 34):
            lists = [",".join(map(str, v)) for v in [[t] * 16, *zip(*positions)]]
            subprocess.run(
                [
                    viewer.resolve(),
                    src,
                    "0",
                    "0",
                    "6.5",
                    "245",
                    "217",
                    out / f"{k}{t}.png",
                    lists[0],
                    "4",
                    "0",
                    *lists[1:],
                ],
                check=True,
            )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for key in ("viewer", "src", "out"):
        p.add_argument(key, type=Path)
    a = p.parse_args()
    views(a.viewer, a.src, a.out)
