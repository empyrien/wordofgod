"""Diagnostic after the exact test: tolerate two apparent intervening letter names."""

from itertools import chain
from pathlib import Path
import sys

from nun import c, HERE, earlier, later, LOOSE


def main(base, school, out):
    rows = []
    for k, ps in chain(earlier(school), later(base)):
        for p, t in ps:
            if "ميم" not in t or "حا" not in t or "را" not in t:
                continue
            words = t.split()
            axis = [(i + 1, LOOSE.get(w)) for i, w in enumerate(words) if w in LOOSE]
            for j, (i, ch) in enumerate(axis):
                if ch != "م":
                    continue
                for n in [0, 1]:
                    for extra in range(3):
                        first = j - 2 - extra
                        if first < 0:
                            continue
                        for final in (
                            range(j + 1, min(len(axis), j + 4 - extra)) if n else [j]
                        ):
                            if n and axis[final][1] != "ن":
                                continue
                            for mid in range(first + 1, j):
                                loc = [axis[first], axis[mid], axis[j]]
                                if n:
                                    loc.append(axis[final])
                                if "".join(a[1] for a in loc) != (
                                    "رحمن" if n else "رحم"
                                ):
                                    continue
                                if any(b[0] - a[0] > 60 for a, b in zip(loc, loc[1:])):
                                    continue
                                seq = axis[first : final + 1]
                                rows.append(
                                    dict(
                                        pin=k,
                                        p=p,
                                        positions=" ".join(str(z[0]) for z in loc),
                                        all_labels="".join(z[1] for z in seq),
                                        letters="".join(z[1] for z in loc),
                                        intervening=len(seq) - len(loc),
                                    )
                                )
    c.write(out / "nearby.csv", rows)
    print("Tolerating two intervening labels in one paragraph", len(rows))
    return rows


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), HERE)
