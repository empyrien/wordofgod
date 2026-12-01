"""Count ruled lines in Fig. 4 on PDF page 18 at 460 dpi. Requires NumPy/Pillow."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def rule_centres(ink, axis):
    # Allow for small bends in hand-ruled lines after rectification.
    transverse = 1 - axis
    positions = np.arange(ink.shape[transverse])
    near = np.logical_or.reduce([
        np.take(ink, (positions + offset).clip(0, len(positions) - 1), axis=transverse)
        for offset in range(-2, 3)
    ])
    coverage = near.mean(axis=axis)
    candidates = np.flatnonzero(coverage > 0.53)
    groups = np.split(candidates, np.flatnonzero(np.diff(candidates) > 3) + 1)
    return [int(g[np.argmax(coverage[g])]) for g in groups if len(g)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("page", type=Path)
    parser.add_argument("--montage", type=Path)
    args = parser.parse_args()
    page = Image.open(args.page).convert("L")
    if page.size != (2588, 4106):
        raise ValueError("Render the chapter PDF page at 460 dpi for these coordinates.")
    # Corners manually located on the outer rule, in UL, LL, LR, UR order.
    corners = (1110, 1158, 1059, 1709, 1610, 1758, 1668, 1210)
    # Include a margin so a scan edge cannot clip an outer rule.
    points = np.array(corners).reshape(-1, 2)
    centre = points.mean(axis=0)
    padded = (centre + 1.05 * (points - centre)).ravel().tolist()
    grid = page.transform((701, 701), Image.Transform.QUAD, padded, Image.Resampling.BICUBIC)
    for threshold in (125, 130, 135):
        ink = np.asarray(grid) < threshold
        cols, rows = (rule_centres(ink, axis) for axis in (0, 1))
        print(f"Ink threshold {threshold}: {len(cols)} vertical, {len(rows)} horizontal rules")
        if threshold == 130:
            x_edges, y_edges = cols, rows
            print(f"Positions on the 701px field in x and y: {cols}, {rows}")
    if args.montage:
        if min(len(x_edges), len(y_edges)) < 8:
            raise ValueError("Sampled corners and center require an identifiable 7x7 grid.")
        samples = [(1, 1), (1, 7), (4, 4), (7, 1), (7, 7)]
        montage = Image.new("L", (850, 195), 255)
        labels = ImageDraw.Draw(montage)
        for i, (r, c) in enumerate(samples):
            cell = grid.crop((x_edges[c-1], y_edges[r-1], x_edges[c]+1, y_edges[r]+1))
            montage.paste(cell.resize((166, 166)), (i*170, 22))
            labels.text((i*170+4, 2), f"({r}, {c})", fill=0)
        montage.save(args.montage)


if __name__ == "__main__":
    main()
