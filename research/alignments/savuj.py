"""Reassemble the sign assignments for another illustrated tradition."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import subprocess

from blinds import HERE, SOURCES, shuffle, tail, HASH


CASES = {"oak": "reference", "ash": "reference", "elm": "folded"}
IMAGE = ("savuj.jpg", 544, 675, 2.35, 249, 181, 333, 116.0)
DIGEST = "f9161f8f4b9dcb1d627f5630b344e46709f5835c64ee679b5eb5c453244ba137"


# Angle of each observed spoke, beginning at the left edge of the vacant division.
# Maximum fraction of ink at integer radii 230..359. See measure().
DIVIDERS = [
    89.8,
    105.7,
    124.5,
    144.7,
    163.1,
    182.4,
    205.0,
    223.3,
    237.3,
    253.7,
    270.9,
    288.9,
    308.5,
    327.6,
    343.6,
    359.0,
    375.6,
    393.3,
    412.3,
    431.0,
    449.8,
]


def measure(src):
    from PIL import Image
    import numpy as np

    im = np.asarray(Image.open(src / "savuj.jpg").convert("L")) < 130
    d = np.arange(0, 3600) / 10
    a = np.deg2rad(d[:, None])
    r = np.arange(230, 360)[None, :]
    x = np.rint(544 - np.sin(a) * r).astype(int)
    y = np.rint(675 - np.cos(a) * r).astype(int)
    ink = im[y, x].mean(1)
    boundaries = []
    for pole in range(90, 451, 18):
        diff = (d - pole + 180) % 360 - 180
        j = np.argmax(np.where(abs(diff) < 8, ink, 0))
        boundaries.append(round(float(pole + diff[j]), 1))
    assert boundaries == DIVIDERS, boundaries
    return boundaries


def mid(j):
    return (DIVIDERS[j] + DIVIDERS[j + 1]) / 2


def views(viewer, src, out):
    viewer = Path(viewer).resolve()
    src = Path(src)
    out = Path(out)
    measure(src)
    out.mkdir(parents=True, exist_ok=True)
    for f, d in [
        ("ch2.pdf", HASH["ch2"]),
        ("other.jpg", HASH["folded"]),
        (IMAGE[0], DIGEST),
    ]:
        assert sha256((src / f).read_bytes()).hexdigest() == d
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
    for case, key in CASES.items():
        for side, source in [("A", SOURCES[key]), ("B", IMAGE)]:
            img, x, y, z, w, h, dist, off = source
            step = 360 / 19 if side == "A" else 18
            angles = ",".join(
                str(mid(j) if side == "B" else off + (j - 1) * step)
                for j in shuffle(case, side)
            )
            pic = (out if img == "fig4.png" else src) / img
            subprocess.run(
                [
                    viewer,
                    pic,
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


def correspondence(pairs):
    return [
        [
            sum(((i - 1) * direction + offset) % 19 == j - 1 for i, j in pairs)
            for offset in range(19)
        ]
        for direction in (1, -1)
    ]


def score():
    raw = json.loads((HERE / "savuj-assignments.json").read_text())
    assert raw.keys() == CASES.keys()
    stats = {}
    fixed = []
    for case, source in CASES.items():
        a, b = shuffle(case, "A"), shuffle(case, "B")
        r = raw[case]["ranks"]
        assert sorted(r) == list(range(1, 16))
        pairs = sorted((x, b[j - 1]) for x, j in zip(a, r))
        agree = {x for x, y in pairs if x == y}
        fixed.append(agree)
        k = len(agree)
        p = tail(k, 15)
        stats[case] = dict(
            source=source,
            A=a,
            B=b,
            response=r,
            pairs=pairs,
            correct=k,
            agree=sorted(agree),
            orientations=correspondence(pairs),
            exact=str(p),
            p=float(p),
        )
    top = 0
    for j, t in enumerate(sorted(stats.values(), key=lambda item: item["p"])):
        top = max(top, min(1.0, (len(CASES) - j) * t["p"]))
        t["holm"] = top
    confirmed = sorted(set.intersection(*fixed))
    common = sorted(set.union(*fixed))
    # The article's extra unoccupied sector has no assigned glyph.
    # Full-height peaks alone define triangle calls. Secondary adds the short arches.
    earlier = {12, 13, 16}
    alternatives = {}
    for group in [{12}, {11, 12, 18}]:
        key = "strict" if len(group) == 1 else "including_small"
        alternatives[key] = dict(
            triangles=sorted(group),
            three_hooks=[19],
            rotations=correspondence(
                [(x, y) for x in earlier for y in group] + [(19, 19)]
            ),
        )
    return dict(
        readers=stats, unanimous=confirmed, any_reader=common, landmarks=alternatives
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--views", nargs=3)
    parser.add_argument("--out", type=Path)
    a = parser.parse_args()
    if a.views:
        views(*a.views)
    if a.out:
        (a.out / "savuj.json").write_text(json.dumps(score(), indent=2) + "\n")
