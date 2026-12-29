"""From submitted indices to frozen reader packets. This stage never reads BB values."""

import sys
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from blind import pack, shuffled, string
from sample_texts import source_map, table, tag, write


def expand(steps):
    pos = []
    end = 0
    for gap, width in steps:
        end += gap
        pos.extend(range(end + 1, end + 1 + width))
        end += width
    return tuple(pos)


def measure(indices, five=False):
    lower, upper, minimum = (46, 60, 20) if five else (28, 38, 12)
    if len(indices) != (10 if five else 6):
        return "missing", ()
    steps = []
    end = 0
    for lo, hi in zip(indices[::2], indices[1::2]):
        steps.append((lo - end - 1, hi - lo + 1))
        end = hi
    if not all(1 <= g <= 9 for g, n in steps):
        return "gap", ()
    if not all(2 <= n <= 7 for g, n in steps):
        return "width", ()
    if not lower <= end <= upper:
        return "end", ()
    if sum(w for g, w in steps) < minimum:
        return "short", ()
    return "ok", tuple(steps)


def key(steps):
    return string(v for step in steps for v in step)


def pairs(s):
    items = tuple(int(v) for v in s.split())
    assert len(items) % 2 == 0
    return tuple(zip(items[::2], items[1::2]))


def orbit(steps):
    a, b = zip(*steps)
    return sorted({tuple(zip(g, q)) for g in permutations(a) for q in permutations(b)})


def departure(steps, lengths):
    at = 0
    last = 0
    delta = 0
    for k, (gap, width) in enumerate(steps):
        if k:
            delta += abs(gap - last)
        at += gap
        last = sum(lengths[at : at + width])
        at += width
    return delta


def run(raw, out, private, group):
    assert group in ("A", "B", "F")
    five = group == "F"
    label = "five" if five else "opening" + group.lower()
    target_table = "five-targets" if five else "targets"
    editor = "fiveedit-" if five else "editor-"
    targets = {r["id"]: r for r in table(out, target_table) if r["set"] == group}
    src = source_map(raw, {r["pin"] for r in targets.values()})
    sizes = {}
    with (raw / "forms-index.tsv").open(encoding="utf-8") as f:
        for line in f:
            i, _, s = line.split()
            sizes[int(i)] = len(s)
    presented = defaultdict(set)
    inputs = table(out, label + "-proposals")
    by = defaultdict(list)
    names = Counter()
    rows = []
    status = []
    trials = []
    submitted = set()
    for r in inputs:
        t = r["target"]
        info = targets[t]
        assert r["packet"] == editor + info["lang"] + info["packet"]
        item = r["proposal"]
        assert item not in submitted
        submitted.add(item)
        pin = info["pin"]
        base = int(info["offset"])
        words = src[pin][2]
        indices = tuple(int(i) for i in r["bounds"].split())
        verdict, primary = measure(indices, five)
        if r["flag"] != "ranges":
            verdict = r["flag"]
        if verdict == "ok":
            original = tuple(i + base for i in expand(primary))
            text = tuple(words[i - 1] for i in original)
            if text in presented[t]:
                verdict = "duplicate"
            elif names[t] >= (4 if five else 6):
                verdict = "excess"
        status.append([t, item, verdict])
        if verdict != "ok":
            continue
        presented[t].add(text)
        names[t] += 1
        candidates = orbit(primary)
        extras = [z for z in candidates if z != primary]
        other = min(extras, key=lambda z: tag(f"alternative/{item}/{key(z)}"), default=())
        trials.append((t, item, "edit", pin, original))
        if other:
            trials.append((t, item, "comparison", pin, tuple(i + base for i in expand(other))))
        by[t].append((item, pin, original))
        lengths = [sizes[w] for w in src[pin][1][base : base + (60 if five else 38)]]
        losses = [departure(c, lengths) for c in candidates]
        diff = departure(primary, lengths)
        rows.append(
            [
                t,
                item,
                key(primary),
                key(other),
                len(candidates),
                len(original),
                original[-1] - base,
                diff,
                sum(losses),
                sum(x <= diff for x in losses),
            ]
        )
    for t, pool in sorted(by.items()):
        item, pin, pos = min(pool, key=lambda v: tag("check/" + v[0]))
        trials.extend(
            [
                (t, item, "random", pin, shuffled(pos, item)),
                (t, item, "prose", pin, tuple(range(pos[0], pos[0] + len(pos)))),
            ]
        )
    write(out, label + "-status", "target item reason", status)
    write(
        out,
        label + "-choices",
        "target item edit comparison orders kept end loss sumloss atmost",
        rows,
    )
    print(label, len(rows), "choices in", len(names), "records", Counter(s[-1] for s in status))
    if trials:
        pack(raw, out, private, label, trials, 10, src)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), sys.argv[4])
