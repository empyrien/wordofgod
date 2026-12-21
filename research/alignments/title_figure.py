"""Render the locations of the ten distinct titles. No order of traversal is implied."""

from collections import Counter
from itertools import combinations
import gzip
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
FILE = ROOT / "title-figure.svg"
LABEL = {
    6: "أبهى",
    7: "أجلّ",
    8: "أعزّ",
    9: "أجمل",
    16: "أقدر",
    23: "أمنع",
    28: "أعلى",
    29: "أرفع",
    36: "أظهر",
    41: "أبدع",
}


def figure():
    source = json.loads(
        gzip.decompress((ROOT / "results/repeat-titles.json.gz").read_bytes())
    )
    long = source["versions"]["الاقدر"]["all"]["sequence"]
    labels = json.loads((ROOT.parent / "last-gate/key.json").read_text())["chart"]
    table = {(u - 1) * 19 + g: w for u, g, _, w, *_ in labels}
    names = set(long)
    assert names == set(LABEL)
    for p, lab in LABEL.items():
        assert lab.replace("أ", "ا").replace("ى", "ي").replace("ّ", "") == table[p]
    (anchor,) = [i for i, f in Counter(long).items() if f == 2]
    pos = {i: (1 + (i - 1) // 19, 1 + (i - 1) % 19) for i in sorted(names)}
    edges = [
        (a, b)
        for a, b in combinations(pos, 2)
        if sum(abs(u - v) for u, v in zip(pos[a], pos[b])) == 1
    ]
    keep = {z for pair in edges for z in pair}
    assert keep == set(source["versions"]["الاقدر"]["all"]["hits"][0]["group"])

    def x(g):
        return 127 + 72 * (g - 3)

    def y(r):
        return 126 + 68 * (r - 1)

    out = [
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 368" width="1200" height="368" role="img" aria-labelledby="t d">
<title id="t">The last eleven titles of the longer prayer at ten addresses</title>
<desc id="d">Gates six through nine of the first unit connect to gates nine and ten of the second. The word at the second unit’s ninth gate occurs at both ends of the longer series. Four titles have no side neighbor.</desc>
<rect width="1200" height="368" fill="#f8fafb" rx="12"/>
<g font-family="system-ui, sans-serif" fill="#142e42" text-anchor="middle">
<text x="33" y="39" font-size="21" font-weight="600" text-anchor="start">Eleven titles, ten places</text>
<text x="1167" y="39" font-size="17" fill="#405c72" text-anchor="end">Book of Thirty Prayers · Locations in the summary of the Book of Names</text>
<text x="49" y="83" font-size="16">Gate →</text>"""
    ]
    for g in range(3, 18):
        out.append(f'<text x="{x(g)}" y="83" font-size="17" fill="#405c72">{g}</text>')
    for r, roman in enumerate(("I", "II", "III"), 1):
        out.append(f'<text x="49" y="{y(r) + 6}" font-size="16">Unit {roman}</text>')
        for g in range(3, 18):
            if (r, g) not in pos.values():
                out.append(
                    f'<rect x="{x(g) - 31}" y="{y(r) - 28}" width="62" height="56" rx="6" fill="#e6edf2"/>'
                )
    for a, b in edges:
        r, c = pos[a]
        s, d = pos[b]
        out.append(
            f'<path d="M{x(c)} {y(r)} L{x(d)} {y(s)}" stroke="#006455" stroke-width="9"/>'
        )
    for i, (r, g) in pos.items():
        bg = "#064d49" if i == anchor else "#c1e7df" if i in keep else "#fff9ef"
        fg = "white" if i == anchor else "#003c36" if i in keep else "#704317"
        stroke = "#006455" if i in keep else "#926330"
        out.append(
            f'<rect x="{x(g) - 31}" y="{y(r) - 28}" width="62" height="56" rx="6" fill="{bg}" stroke="{stroke}" stroke-width="2"/>'
        )
        out.append(
            f'<text x="{x(g)}" y="{y(r) + 7}" font-family="Arial, sans-serif" font-size="23" direction="rtl" xml:lang="ar" fill="{fg}">{LABEL[i]}</text>'
        )
    for left, color, stroke, text in [
        (37, "#c1e7df", "#006455", "Five other titles in the same group"),
        (554, "#064d49", "#006455", "Repeated title"),
        (795, "#fff9ef", "#926330", "Four isolated titles"),
    ]:
        out.append(
            f'<rect x="{left}" y="322" width="17" height="17" rx="3" fill="{color}" stroke="{stroke}" stroke-width="2"/>'
        )
        out.append(
            f'<text x="{left + 29}" y="337" font-size="17" text-anchor="start">{text}</text>'
        )
    out.append("</g>\n</svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        assert FILE.read_text() == figure()
    else:
        FILE.write_text(figure())
