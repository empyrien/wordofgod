"""Measure Fig. 4 of MacEoin, Rituals in Babism and Baha'ism.

Pass the page rendered at 220 dpi from the PDF identified in the notes.
Requires NumPy and Pillow. --montage optionally renders a private reading aid.
"""

import argparse
import csv
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ANGLES = np.arange(0, 360, 0.1)
RADII = np.linspace(0.46, 0.97, 230)
RAD_X, RAD_Y = 476, 479
CENTER = (653, 695)
BASMALA = "بسماللهالرحمنالرحيم"


def sample(scan, center, radii):
    radians = np.deg2rad(ANGLES)[:, None]
    x = np.rint(center[0] + RAD_X * np.sin(radians) * radii).astype(int)
    y = np.rint(center[1] - RAD_Y * np.cos(radians) * radii).astype(int)
    return scan[y, x]


def detect(scan, center=CENTER, cutoff=0.60):
    dark = sample(scan, center, RADII) < 130
    ink = np.logical_or.reduce([np.roll(dark, d, axis=0) for d in range(-8, 9)])
    scores = ink.mean(axis=1)
    hits = np.flatnonzero(scores > cutoff)
    if len(hits) == 0:
        return []
    # Bridge gaps up to 1 degree inside a thick divider.
    groups = np.split(hits, np.flatnonzero(np.diff(hits) > 10) + 1)
    if len(groups) > 1 and groups[0][0] + len(ANGLES) - groups[-1][-1] <= 10:
        groups = [np.r_[groups[-1], groups[0]], *groups[1:-1]]
    # The circular weighted centre is independent of a tied maximum's position.
    centers = [np.angle(np.sum(scores[g] * np.exp(1j * np.deg2rad(ANGLES[g]))),
                        deg=True) % 360 for g in groups]
    return sorted(centers)


def reading_montage(scan, edges, path):
    # Start at the topmost sector, then move counterclockwise in the direction
    # of the opening outer-ring Qur'anic text.
    strip = sample(scan, CENTER, np.linspace(0.37, 1, 310))
    rows = (len(edges) + 4) // 5
    out = Image.new("L", (5 * 260, rows * 345), 255)
    draw = ImageDraw.Draw(out)
    for i in range(len(edges)):
        a = edges[-(i + 1)]
        b = edges[-i % len(edges)]
        if b < a:
            b += 360
        indices = np.rint(np.linspace(a, b, 245) * 10).astype(int) % len(ANGLES)
        cell = Image.fromarray(strip[indices, :].T[::-1, :])
        x, y = (i % 5) * 260, (i // 5) * 345
        out.paste(cell, (x, y + 25))
        draw.text((x + 15, y + 5), str(i + 1), fill=0)
    out.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("page", type=Path)
    parser.add_argument("--montage", type=Path)
    parser.add_argument("--csv", type=Path)
    options = parser.parse_args()
    page = Image.open(options.page).convert("L")
    if page.size != (1238, 1964):
        raise ValueError("This geometry uses the specified page at 220 dpi.")
    scan = np.asarray(page)
    edges = detect(scan)
    widths = np.diff(np.r_[edges, edges[0] + 360])
    print(f"{len(edges)} radial dividers, widths {min(widths):.1f}–{max(widths):.1f} degrees")
    for cx, cy in (CENTER, (649, 691), (657, 699)):
        print(f"Centre ({cx}, {cy}), count at 60%, 65%, 70% thresholds:",
              [len(detect(scan, (cx, cy), t)) for t in (0.60, 0.65, 0.70)])
    if options.csv:
        with options.csv.open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("sector_in_reading_order", "clockwise_start_degrees",
                             "clockwise_width_degrees", "predicted_fifth_ring_form"))
            for i in range(len(edges)):
                j = len(edges) - i - 1
                prediction = BASMALA[i] if i < len(BASMALA) else ""
                writer.writerow((i + 1, round(edges[j], 2), round(widths[j], 2), prediction))
    if options.montage:
        reading_montage(scan, edges, options.montage)


if __name__ == "__main__":
    main()
