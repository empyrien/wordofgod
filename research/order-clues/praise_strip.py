"""Horizontal cuts across a vertical strip in the Qismatí facsimile. No OCR."""

from collections import Counter
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import sys
from PIL import Image
from intact_spans import save
from number_lookup import write

DIGEST = "51206a0b0b3442c8d881e764539fbf12475be1caf7c4f184084719babd397068"
STEMS = [
    125,
    157,
    189,
    221,
    253,
    285,
    318,
    349,
    375,
    406,
    438,
    469,
    494,
    531,
    561,
    593,
    625,
    657,
    689,
    726,
    753,
]
NEAR = [64, 449, 779]


def intervals(values, start, threshold):
    for yes, items in groupby(enumerate(values, start), key=lambda q: q[1] < threshold):
        if yes:
            pixels = [i for i, t in items]
            yield pixels[0], pixels[-1]


def pack(z):
    return [[a, b] for a, b in z]


def between(c, runs):
    return [min(abs(c - p), abs(c - q)) if not p <= c <= q else 0 for p, q in runs]


def plateaus(a):
    spans = []
    for n, g in groupby(a, key=lambda item: item[1]):
        r = [j for j, v in g]
        spans.append(dict(count=n, ys=[r[0], r[-1]], lines=len(r)))
    return spans


def read(path, ledger):
    assert sha256(Path(path).read_bytes()).hexdigest() == DIGEST
    page = Image.open(path).convert("L")
    w, h = page.size
    assert (w, h) == (832, 2328)
    x, z = round(w * 0.03), round(w * 0.98)
    top, end = round(h * 0.88), round(h * 0.933)
    record = dict(
        bounds=[x, top, z, end],
        reference=STEMS,
        uncertain=NEAR,
        differences=[q - p for p, q in zip(STEMS, STEMS[1:])],
        rows={},
    )
    details = {}
    for threshold in [96, 128, 160, 192]:
        rows = []
        for j in range(top, end):
            runs = list(intervals((page.getpixel((v, j)) for v in range(x, z)), x, threshold))
            rows.append(
                dict(
                    y=j,
                    marks=len(runs),
                    intervals=pack(runs),
                    white_runs=[q[0] - p[1] - 1 for p, q in zip(runs, runs[1:])],
                )
            )
        details[threshold] = rows
        # Exploratory, after seeing that the beginnings extend into the band y=2058..2070.
        band = [q for q in rows if 2058 <= q["y"] <= 2070]
        near = {s: sum(min(between(s, q["intervals"])) <= 5 for q in band) for s in STEMS + NEAR}
        plateau = plateaus([(t["y"], t["marks"]) for t in rows])
        record["rows"][threshold] = dict(
            min=min(t["marks"] for t in rows),
            max=max(t["marks"] for t in rows),
            plateau=sorted(plateau, key=lambda t: -t["lines"])[:5],
            near=near,
            band=[t["marks"] for t in band],
            counts=Counter(t["marks"] for t in rows),
            levels_14_21_24={m: [t["y"] for t in rows if t["marks"] == m] for m in (14, 21, 24)},
        )
    save(details, ledger)
    return record


if __name__ == "__main__":
    write(read(sys.argv[1], sys.argv[2]), sys.argv[3])
