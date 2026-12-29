"""All exact and one-unit paths, reported individually after no common start."""

import sys
from pathlib import Path

from across import vocab, write
from links import TYPES, paths, readpart, units
from scales import pack


def run(raw, out, priv):
    forms, values = vocab(raw)
    pool, sizes = units(raw, forms, values)
    options = []
    for n in TYPES:
        for author in ("BB", "BH"):
            for index, start, choices in paths(n, pool[n, author]):
                for kind in ("rule", "match"):
                    if kind not in choices:
                        continue
                    assert "order" in choices
                    options.append((n, start[0], start[1], kind, index + 1, choices))
    assert len(options) == 32
    groups = [{} for _ in range(4)]
    details = []
    for j, (n, p, a, kind, i, ch) in enumerate(sorted(options)):
        key = f"{n}-{p}-{a}-{kind}"
        d = j % 4
        rows = {}
        for label in (kind, "order"):
            seq = ch[label]
            refs = sum((readpart(t) for t in seq), [])
            length = sum(len(readpart(t)) for t in seq[:2])
            rows[label] = (refs, length)
            for pos, part in enumerate(seq):
                delta = (part[3] - seq[pos - 1][-1]) % 19 if pos else ""
                if pos and label == kind:
                    assert delta == int(kind == "match")
                details.append([key, d + 1, i, label, pos + 1, *part, delta])
        size = min(sizes[p], len(rows[kind][0]))
        first = min(a, sizes[p] - size + 1)
        rows["prose"] = ([(p, z) for z in range(first, first + size)], min(size, rows[kind][1]))
        # Use a common label for blinding and shuffling. Origin is in the group.
        if kind == "match":
            rows["rule"] = rows.pop(kind)
        groups[d][key] = rows
    write(out, "available", "group batch unit kind slot work start end entry exit delta", details)
    for j, cards in enumerate(groups, 1):
        pack(cards, "part" + str(j), priv, out, raw)
    print(len(options), len(details))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
