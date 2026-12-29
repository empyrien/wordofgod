"""Continue inferred selections, then use a frozen table with no editorial opening."""

import sys
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

from blind import pack, nums, shuffled
from edits import expand, key, pairs
from extend import change, control_sets
from sample_texts import (
    exclusions,
    firsts,
    lang,
    paras,
    records,
    source_map,
    table,
    tag,
    vocab,
    write,
)
from switch_fit import apply, cell, infer, states, valid


def sample(raw, out):
    omit = exclusions()
    for f in (
        "targets",
        "five-targets",
        "pair-sites",
        "fold-sites",
        "residue-sample",
        "edge-counts",
    ):
        omit.update(r["pin"] for r in table(out, f))
    families = {fam for pin, fam, *_ in records(raw, ("BH",)) if pin in omit}
    first = firsts(raw, "BH")
    forms, _ = vocab(raw)
    pool = []
    for pin, fam, _, ends, seq in records(raw, ("BH",)):
        if pin not in first or fam in families:
            continue
        for j, offset, part in paras(ends, seq):
            if j < 3 or len(part) < 145:
                continue
            t = [forms[w] for w in part]
            language = lang(t)
            if language not in ("ar", "fa") or lang(t[:38]) != language:
                continue
            pool.append((tag(f"switch28/{pin}/{j}"), pin, fam, j, offset, len(part), language))
    selected = []
    using = set()
    sizes = Counter()
    for rank, pin, fam, j, offset, n, language in sorted(pool):
        if fam in using or sizes[language] >= 8:
            continue
        using.add(fam)
        sizes[language] += 1
        selected.append([f"S{language}{sizes[language]}", pin, fam, j, offset, n, language, rank])
    assert len(using) == 16
    write(
        out,
        "switch-targets",
        "id pin family paragraph offset words lang priority",
        sorted(selected),
    )


def parse(row):
    return sum(cell(r, s) for s, field in enumerate(("enter", "leave")) for r in nums(row[field]))


def moves(residues, flip):
    path = tuple(apply(residues, flip))
    # Only complete pairs of runs ending with a switch back to omission.
    finished = max((i for i, (s, t) in enumerate(path, 1) if s and not t), default=0)
    groups = [sum(1 for _ in g) for v, g in groupby(s for s, t in path[:finished])]
    assert len(groups) % 2 == 0
    return tuple(zip(groups[::2], groups[1::2]))


def forced(residues, pattern, known, visible):
    # The first unseen cell affects only the *next* word.
    start = expand(pattern)[-1]
    through = start
    n = fresh = 0
    unseen = False
    path = tuple(apply(residues, known[0]))
    for i in range(start, len(residues)):
        s, _ = path[i]
        n += int(s)
        through = i + 1
        fresh += int(s and through > visible)
        if not cell(residues[i], s) & (known[0] | known[1]):
            unseen = True
            break
    return through, n, fresh, int(unseen)


def alternatives(item, steps):
    seq = expand(steps)
    alt = ()
    mixed = ()
    for j in range(0, len(steps), 3):
        alt += change(steps[j : j + 3], item + str(j))
        part = seq[len(mixed) : len(expand(steps[: j + 3]))]
        mixed += shuffled(part, item + str(j))
    return {
        "main": seq,
        "reordered": expand(alt),
        "scrambled": mixed,
        "prose": tuple(range(seq[0], seq[0] + len(seq))),
    }


def run(raw, out, private):
    rules = table(out, "switch-leaders")
    if not rules:
        print("No compatible table for an approved opening")
        return
    choices = table(out, "switch-chosen")
    prior = {r["id"]: r for r in table(out, "targets")}
    fresh = table(out, "switch-targets")
    tasks = [("own", r["item"], prior[r["target"]], pairs(r["pattern"]), parse(r)) for r in choices]
    tasks.extend(("free", r["id"], r, (), parse(rules[0])) for r in fresh)
    src = source_map(raw, {r[2]["pin"] for r in tasks})
    _, v = vocab(raw)
    trials = defaultdict(list)
    trace = []
    extension = []
    for prefix, item, r, pattern, flip in tasks:
        pin = r["pin"]
        offset = int(r["offset"])
        n = int(r["words"])
        residues = tuple(states(v[w] for w in src[pin][1][offset : offset + n]))
        route = moves(residues, flip)
        start = len(pattern)
        if pattern:
            assert route[:start] == pattern
            known = infer(residues, pattern)
            assert valid(known) and flip == known[0]
            trace.append([item, pin, expand(pattern)[-1], *forced(residues, pattern, known, 38)])
        for num, suffix in [(3, "short"), (6, "long")]:
            study = prefix + suffix
            steps = route[: start + num]
            status = "available"
            if len(steps) < start + num:
                status = "unknown" if len(residues) < n else "exhausted"
            pos = expand(steps)
            beyond = sum(i > 38 for i in pos) if pattern else len(pos) - len(expand(steps[:3]))
            extension.append([study, item, pin, len(steps), key(steps), len(pos), beyond, status])
            if status != "available":
                continue
            if pattern:
                options = control_sets(item, pattern, steps[start:])
            else:
                options = alternatives(item, steps)
            for arm, indices in options.items():
                assert max(indices) <= n and len(indices) == len(pos)
                trials[study].append((pin, item, arm, pin, tuple(x + offset for x in indices)))
    write(out, "switch-forced", "item pin opening through retained beyond38 unseen", trace)
    write(out, "switch-next", "stage item pin spans steps words beyond status", extension)
    print(Counter((r[0], r[-1]) for r in extension))
    for study, rows in sorted(trials.items()):
        pack(raw, out, private, study, rows, 7, src)


if __name__ == "__main__":
    if sys.argv[1] == "sample":
        sample(*map(Path, sys.argv[2:4]))
    else:
        run(*map(Path, sys.argv[1:4]))
