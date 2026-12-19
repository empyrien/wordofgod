"""Widths with real point forms, and a deliberately excessive clitic split."""

from collections import Counter
from pathlib import Path
import re
import sys

from directions import ALIASES, DOT
from echo import events, titles, shortest
from sources import works, inv, save, table

DIGIT = re.compile(r"(?<!\d)\d+(?!\d)")
RANK = (1, 10, 100, 1000)


def figures(path):
    amounts, rows, singles = Counter(), [], []
    for k, _, raw in inv.records(Path(path)):
        all_values = []
        for n, p in enumerate(inv.paragraphs(raw), 1):
            for match in DIGIT.finditer(p):
                word = match.group()
                value = int(word) if len(word) <= 6 else -1
                idx = len(inv.normalize(p[: match.start()]).split())
                all_values.append((value, n, idx))
                amounts[k[:2]] += 1
                if value in (20, 50, 70, 1000):
                    singles.append((k, n, idx, value))
        for j in range(3, len(all_values)):
            block = all_values[j - 3 : j + 1]
            if {r[0] for r in block} == set(RANK):
                rows.append(
                    (
                        k,
                        "".join(str(RANK.index(r[0]) + 1) for r in block),
                        " ".join(f"{p}.{w}" for _, p, w in block),
                    )
                )
    table("written.csv", "id order after", rows)
    table("digits.csv", "id paragraph after number", singles)
    return amounts


def rigid(w):
    return [(i, k) for i, k in events(w) if k != "P" or DOT.fullmatch(w[i])]


def wider(x):
    # Upper bound on token width, not a morphological analysis.
    # Even initial lexical w/f is split. Retain matches from the
    # unsplit representation, insert extra tokens before originals.
    n = 0
    for w in x.w:
        n += 1 + (len(w) > 1 and w[0] in "وف")
        yield n


def study(x):
    tags = rigid(x.w)
    if not set("PGRHS").issubset(k for _, k in tags):
        return
    bounds = list(wider(x))
    shifted = [(bounds[i], k) for i, k in tags]
    for order, pos in [("-", None)] + list(titles(x.w)):
        core = (pos[0], pos[-1]) if pos else None
        split = tuple(bounds[i] for i in core) if core else None
        for mode in ("PGRHS", "PGR@HS"):
            fit = shortest(tags, mode, core)
            if not fit:
                continue
            extended = shortest(shifted, mode, split)
            width, a, b, places = fit
            yield [
                x.key,
                order,
                x.loc(pos[0]) if pos else "-",
                mode,
                width,
                extended[0] if extended else ">1000",
                x.loc(a),
                x.loc(b),
                " ".join(k + "=" + x.w[i] for k, i in sorted(places.items())),
            ]


def main(path, reference):
    rows = []
    signs = []
    for x in works(path, reference):
        rows.extend(study(x))
        if x.key == "BH00020":
            first = set()
            for i, t in enumerate(x.w):
                if x.at[i][0] != 46 or t not in ALIASES["letters"]:
                    continue
                letter = ALIASES["letters"][t]
                signs.append([x.loc(i), t, letter, x.w[i - 1], int(letter not in first)])
                first.add(letter)
    table("strict.csv", "id order title rule words over_split start end terms", rows)
    table("signs.csv", "position word rank previous first", signs)
    save("figures.json", figures(path))
    print(len(rows), len(signs))


if __name__ == "__main__":
    main(*sys.argv[1:])
