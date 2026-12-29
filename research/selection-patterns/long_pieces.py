"""Present all distinct longest excision paths to masked readers."""

from pathlib import Path
from collections import defaultdict
import sys

from blind import nums, pack, shuffled
from birdsong import decisions, represent
from sample_texts import source_map, table, vocab, write


def arms(blocks, ident):
    left = tuple(blocks[:3])
    right = tuple(blocks[3:])
    head = sum(left, ())
    tail = sum(right, ())
    pos = head + tail
    alt = {
        "main": pos,
        "minus": tuple(v - 1 for v in pos),
        "plus": tuple(v + 1 for v in pos),
        "reverse": sum(left[::-1], ()) + sum(right[::-1], ()),
        "random": shuffled(head, ident) + shuffled(tail, ident + "end"),
        "prose": tuple(range(pos[0], pos[0] + len(pos))),
    }
    return alt


def run(raw, out, private):
    groups = defaultdict(list)
    for r in table(out, "birdsong-sites"):
        if int(r["length"]) >= 5:
            groups[r["pin"], int(r["first"]), r["decisions"]].append(r)
    src = source_map(raw, {p for p, _, _ in groups})
    _, values = vocab(raw)
    sites = []
    tasks = defaultdict(list)
    for j, ((pin, first, cuts), rows) in enumerate(sorted(groups.items()), 1):
        item = f"S{j:02}"
        r = next((row for row in rows if row["rule"] == "fixed"), rows[0])
        end, w, _ = src[pin]
        seq = [values[z] for z in w[first - 1 : end[int(r["paragraph"]) - 1]]]
        ops, stop, _ = decisions(seq, int(r["divisor"]))
        assert represent(ops) == cuts and r["stop"] == stop and len(nums(cuts)) == 3 * len(ops)
        blocks = [
            tuple(range(first + 19 * k + x, first + 19 * k + y)) for k, (x, y, v) in enumerate(ops)
        ]
        for b, (x, y, v) in enumerate(ops):
            assert sum(values[w[i - 1]] for i in blocks[b]) == v
        options = arms(blocks, item)
        short = sum(map(len, blocks[:3]))
        sites.append(
            [
                item,
                pin,
                r["paragraph"],
                first,
                r["rule"],
                len(rows),
                r["divisor"],
                len(ops),
                short,
                len(options["main"]),
                cuts,
                stop,
            ]
        )
        for name, pos in options.items():
            assert min(pos) >= first and max(pos) < first + 19 * len(ops)
            tasks["piecesshort"].append((pin, item, name, pin, pos[:short]))
            tasks["pieceslong"].append((pin, item, name, pin, pos))
    write(
        out,
        "pieces-sites",
        "item pin paragraph first rule methods divisor blocks short long cuts stop",
        sites,
    )
    for name, cards in tasks.items():
        pack(raw, out, private, name, cards, 8, src)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
