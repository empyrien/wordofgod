"""Read intensities in the original embedded illustrations. Emit numerical similarities only."""

from hashlib import sha256
from pathlib import Path
import sys
from PIL import Image
import numpy as np
from tiles import ANK, KON
from ottoman import ANGLE
from blind_letters import CENTRES
from savuj import DIGEST, mid, DIVIDERS
from sentences import save

# Angular origin and end according to visible boundaries of the 19 occupied sectors.
RAYS = {
    "Ankara": [
        2.9,
        20.1,
        33.5,
        45.3,
        60.3,
        76.8,
        91.7,
        111.8,
        131.5,
        160.5,
        184.4,
        200.1,
        216.5,
        232.7,
        251.8,
        269.9,
        286.9,
        307.3,
        327.1,
        344.3,
    ],
    "Konya": [
        -2.1,
        16.4,
        34.4,
        52.4,
        71.6,
        90.4,
        110.0,
        128.4,
        146.9,
        166.4,
        186.3,
        205.4,
        224.3,
        244.2,
        262.7,
        282.9,
        301.5,
        320.8,
        339.1,
        357.9,
    ],
    "Tehran": [
        102.2,
        122.5,
        143.7,
        166.1,
        184.4,
        206.2,
        221.5,
        236.2,
        256.7,
        272,
        289.7,
        307.3,
        323.2,
        342.4,
        356.5,
        376.7,
        392.3,
        412.6,
        429.6,
        449.5,
    ],
}
OFFSET = (
    np.array(
        [80, 80, 80, 80, 80, 81, 81, 81, 83, 84, 84, 85, 85, 84, 83, 83, 82, 81, 81]
    )
    - 82
)
IMAGES = {
    "Ankara": ("cak19-0.jpg", ANK, 234, 187, [82, 97, 113, 135]),
    "Konya": ("cak19-1.jpg", KON, 201, 181, [34, 58, 87, 115]),
    "Tehran": ("savuj.jpg", DIGEST, 544, 675, [70, 132, 212, 286]),
}


def interpolate(im, x, y):
    left = np.floor(x).astype(int)
    h = np.floor(y).astype(int)
    dx = x - left
    dy = y - h
    return (im[h, left] * (1 - dx) + im[h, left + 1] * dx) * (1 - dy) + (
        im[h + 1, left] * (1 - dx) + im[h + 1, left + 1] * dx
    ) * dy


def feature(patch):
    y, x = np.indices((31, 31))
    total = patch.sum()
    if not total:
        return np.zeros(81)
    z = patch / total
    xp = (x - (x * z).sum()) * (8 / 30) + 4
    yp = (y - (y * z).sum()) * (8 / 30) + 4
    histogram = np.zeros((9, 9))
    for ix in [0, 1]:
        for iy in [0, 1]:
            a = np.floor(xp).astype(int) + ix
            b = np.floor(yp).astype(int) + iy
            good = (a >= 0) & (b >= 0) & (a <= 8) & (b <= 8)
            w = z * (1 - np.abs(b - yp)) * (1 - np.abs(a - xp))
            np.add.at(histogram, (b[good], a[good]), w[good])
    m = np.linalg.norm(histogram)
    return (histogram / m if m else histogram).reshape(-1)


def extract(name, source):
    f, digest, x0, y0, bounds = IMAGES[name]
    assert sha256((source / f).read_bytes()).hexdigest() == digest
    im = np.asarray(Image.open(source / f).convert("L"), float)
    bands = []
    for j, (r, s) in enumerate(zip(bounds, bounds[1:])):
        if name == "Tehran":
            a = CENTRES[:19] if j == 0 else [mid(i) for i in range(1, 20)]
            w = np.diff(RAYS[name] if j == 0 else DIVIDERS[1:])
        else:
            a = ANGLE[name][:19]
            w = np.diff(RAYS[name])
        theta = np.deg2rad(
            (np.array(a)[:, None] + np.linspace(-0.35, 0.35, 31) * w[:, None])[
                :, None, :
            ]
        )
        rho = (r + s) / 2 + np.linspace(0.36, -0.36, 31)[None, :, None] * (s - r)
        if name == "Ankara":
            rho = rho + OFFSET[:, None, None]
        patch = interpolate(im, x0 - np.sin(theta) * rho, y0 - np.cos(theta) * rho)
        assert patch.shape == (19, 31, 31)
        dark, bright = np.percentile(patch, [10, 90])
        ink = np.maximum(0, np.clip((bright - patch) / (bright - dark), 0, 1) - 0.4)
        bands.extend(feature(p) for p in ink)
    q = np.array(bands)
    return np.rint((q @ q.T) * 1000000).astype(int).tolist()


if __name__ == "__main__":
    save(
        Path(sys.argv[2]) / "ink.json.gz",
        {k: extract(k, Path(sys.argv[1])) for k in IMAGES},
    )
