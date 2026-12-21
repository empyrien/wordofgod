"""Exploratory alternate connector and a known-gap illustration."""

from collections import Counter
from three import Path, sys, c, data, LIGHTS, words, take, measure, vote, GAP


def run(folder, out):
    rows = c.read(out / "development.csv")
    a = "".join(row["first"][1] for row in rows)
    b = "".join(row["last"][1] for row in rows)
    m = "".join(row["middle"][0] for row in rows)
    dev = dict(
        first=a,
        last=b,
        middle=m,
        strict="".join(x if x == y else GAP for x, y in zip(a, b)),
        majority="".join(map(vote, a, m, b)),
        expanded="".join(x if x == y else x + y for x, y in zip(a, b)),
        disagreements=[i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y],
    )
    raw = data(folder)
    lights = {}
    detail = []
    for k, start in LIGHTS.items():
        rows = []
        qual = Counter()
        for n in range(start, start + 28):
            row = take(words(raw[k][n - 1]), ("و", "اذ"))
            rows.append(row)
            a, b = row["A"][:1], row["B"][:1]
            kind = "missing" if not (a and b) else ("same" if a == b else "different")
            qual[kind] += 1
            detail.append(
                dict(
                    pin=k,
                    paragraph=n,
                    first=a or GAP,
                    middle=row["M"][:1] or GAP,
                    last=b or GAP,
                    vote=vote(a or GAP, row["M"][:1] or GAP, b or GAP),
                    kind=kind,
                )
            )
        summary = measure(rows, False)
        print(k, qual, summary["scores"]["vote"], summary["rescue"])
        lights[k] = dict(outer=qual, **summary)
    print(dev)
    c.save(out / "sensitivity.json", dict(lights=lights, development=dev))
    c.write(out / "sensitivity.csv", detail)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
