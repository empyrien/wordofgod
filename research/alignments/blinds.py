"""Rebuild the mark assignments and their fixed-point comparisons.
With --lenses EXECUTABLE INPUT OUTPUT produce private reader views on macOS.
"""

from math import comb, factorial
import json
from hashlib import sha256
from pathlib import Path
from fractions import Fraction
import argparse
import subprocess

SECTORS = tuple(j for j in range(1, 20) if j not in (12, 13, 16, 19))
HERE = Path(__file__).resolve().parent
CASES = {"opal": "folded", "sage": "folded", "ochre": "printed"}
SOURCES = {
    "reference": ("fig4.png", 653, 695, 2.1, 239, 106, 330, 1.0),
    "folded": ("other.jpg", 475, 630, 2.6, 290, 115, 310, -2),
    "printed": ("plate3.jpg", 355, 362, 3.2, 266, 86, 257, 5),
}
HASH = {
    "folded": "d638de7ca64ef81fa82b4c9de2e33cac2047676939d4256dc5b9cc08c3c928b8",
    "printed": "8fa0fabd208ccd2651cda67733ec8b15c5fe1ce0487f3768aeff9c4d630ea1eb",
    "ch2": "523428855c2408d15f09d12431c6648f7a597ba3c13d410d7063ef423b340f32",
}


def shuffle(case, side):
    return sorted(
        SECTORS, key=lambda j: sha256(f"blind-15-{case}-{side}-{j}".encode()).digest()
    )


def lenses(viewer, src, out):
    viewer = Path(viewer).resolve()
    src = Path(src)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for k, digest in HASH.items():
        file = src / ("ch2.pdf" if k == "ch2" else SOURCES[k][0])
        assert sha256(file.read_bytes()).hexdigest() == digest
    subprocess.run(
        [
            "pdftoppm",
            "-f",
            "18",
            "-l",
            "18",
            "-singlefile",
            "-r",
            "220",
            "-png",
            src / "ch2.pdf",
            out / "fig4",
        ],
        check=True,
    )
    for case, other in CASES.items():
        for side, key in [("A", "reference"), ("B", other)]:
            img, x, y, z, w, h, dist, off = SOURCES[key]
            angles = ",".join(
                str(off + (j - 1) * 360 / 19) for j in shuffle(case, side)
            )
            loc = (out if key == "reference" else src) / img
            subprocess.run(
                [
                    viewer,
                    loc,
                    str(x),
                    str(y),
                    str(z),
                    str(w),
                    str(h),
                    out / f"{case}-{side}.png",
                    angles,
                    "5",
                    str(dist),
                ],
                check=True,
            )


def derange(n):
    a, b = 1, 0
    for j in range(2, n + 1):
        a, b = b, (j - 1) * (a + b)
    return a if n == 0 else b


def tail(k, n):
    return Fraction(
        sum(comb(n, j) * derange(n - j) for j in range(k, n + 1)), factorial(n)
    )


def score():
    grades = json.loads((HERE / "assignments.json").read_text())
    assert grades.keys() == CASES.keys()
    ans = {}
    for case, other in CASES.items():
        response = grades[case]["ranks"]
        a = shuffle(case, "A")
        b = shuffle(case, "B")
        assert sorted(response) == list(range(1, len(a) + 1))
        pairs = sorted((j, b[t - 1]) for j, t in zip(a, response))
        k = sum(i == j for i, j in pairs)
        p = tail(k, len(pairs))
        ans[case] = dict(
            pair=other,
            reference=a,
            other=b,
            response=response,
            recovered=pairs,
            correct=k,
            exact=str(p),
            tail=float(p),
        )
    maximum = 0
    for mult, case in enumerate(sorted(ans, key=lambda c: ans[c]["tail"])):
        maximum = max(maximum, min(1, ans[case]["tail"] * (len(ans) - mult)))
        ans[case]["holm"] = maximum
    return ans


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lenses", nargs=3, metavar=("VIEWER", "INPUT", "OUTPUT"))
    parser.add_argument("--out", type=Path)
    options = parser.parse_args()
    if options.lenses:
        lenses(*options.lenses)
    if options.out:
        (options.out / "marks.json").write_text(json.dumps(score(), indent=2) + "\n")
