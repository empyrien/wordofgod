"""Generate anonymous eight-word readings. Publish coordinates, not continuous extracts."""

from collections import defaultdict
from pathlib import Path
from random import Random
import sys
from scan import HERE, c

sys.path.insert(0, str(HERE.parent / "points-and-direction"))
from historical import pages  # noqa: E402

ARMS = ["Last", "Earlier", "Order", "Prose"]


def source_spans(k, items, book):
    count = 8 if len(items) >= 8 else 4
    marks = items[:count]
    parts = defaultdict(list)
    for m in marks:
        p = m["section"]
        j = int(m["second"])
        assert 4 <= j <= len(book[p])
        parts["Last"].append((p, j - 2, j - 1))
        parts["Earlier"].append((p, j - 3, j - 2))
    for i in range(0, count, 4):
        parts["Order"].extend(parts["Last"][i + j] for j in (2, 0, 3, 1))
    first = marks[0]["section"]
    for p in [first] + [other for other in book if other != first]:
        if len(book[p]) < count * 2:
            continue
        s = (len(book[p]) - count * 2) // 2 + 1
        t = s + count * 2 - 1
        if any(
            r["section"] == p and int(r["first"]) <= t and s <= int(r["second"])
            for r in marks
        ):
            continue
        parts["Prose"].extend((p, j, j + 1) for j in range(s, t + 1, 2))
        return parts
    raise ValueError(k)


def main(history, output, coords=HERE / "positions.csv"):
    output.mkdir(exist_ok=True, parents=True)
    positions = defaultdict(list)
    for r in c.read(coords):
        if r["author"] == "ET":
            positions[r["pin"]].append(r)
    keys = sorted(k for k in positions if len(positions[k]) >= 4)
    assert len(keys) == 12
    books = defaultdict(dict)
    for k, p, v in pages(history):
        if k in keys:
            assert p not in books[k]
            books[k][p] = v.split()
    units = {k: source_spans(k, positions[k], books[k]) for k in keys}
    rng = Random(110225)
    bags = defaultdict(list)
    for half in range(2):
        for group in range(3):
            permutation = rng.sample(ARMS, 4)
            shifts = rng.sample(range(4), 4)
            for a in range(4):
                k = keys[4 * group + a]
                for b in range(4):
                    n = 4 * half + b + 1
                    bags[n].append((k, permutation[(a + shifts[b]) % 4]))
    rows = []
    for n in sorted(bags):
        bag = bags[n]
        rng.shuffle(bag)
        assert len({k for k, arm in bag}) == 12
        assert all(sum(t == arm for k, t in bag) == 3 for arm in ARMS)
        folder = output / f"reader{n}"
        folder.mkdir(exist_ok=True)
        for block in (1, 2):
            data = []
            for i, (k, arm) in enumerate(bag, 1):
                label = f"R{n}-{i:02d}"
                parts = units[k][arm][4 * (block - 1) : 4 * block]
                if parts:
                    words = []
                    for p, s, t in parts:
                        words.extend(books[k][p][s - 1 : t])
                    assert len(words) == 8
                    data.append(label + "  " + " ".join(words))
                    rows.append(
                        dict(
                            label=label,
                            block=block,
                            pin=k,
                            arm=arm,
                            ranges=" ".join(f"{p}.{s}-{t}" for p, s, t in parts),
                        )
                    )
            (folder / f"block{block}.txt").write_text(
                "\n".join(data) + "\n", encoding="utf8"
            )
    c.write(output / "reading-key.csv", rows)
    print(len(rows), "masked samples including held continuations")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
