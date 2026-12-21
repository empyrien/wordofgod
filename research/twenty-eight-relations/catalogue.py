"""How much of the order in the commentary is already present among similar initials?"""

import csv
import sys
from collections import defaultdict, Counter
from functools import cache
from itertools import combinations
from pathlib import Path
from names import HERE, dump, write
from pen import HIJAI, ABC
from pen_transfer import BASE
from sources import devotional


def later(extra):
    texts = {}
    for k, n, s in devotional(Path(extra)):
        if k == "IT07" and n in (315, 316):
            texts[n] = s
        if len(texts) == 2:
            break
    out = {}
    for tag, n, left, right in (
        ("IT07b", 315, "الثانية ما ذكرها", " قال رحمه الله"),
        ("IT07c", 316, "الثالثة ما ذكرها", " قال البادراي"),
    ):
        raw = texts[n].split(left)[1].split(" وهي ")[1].split(right)[0]
        for grp in ("شديد العقاب", "ذو الجلال والاكرام", "مالك الملك"):
            raw = raw.replace(grp, grp.replace(" ", "_"))
        out[tag] = raw.split()
    return out


def orders():
    lists = defaultdict(list)
    for row in csv.DictReader((HERE / "pen-catalogues.csv").open()):
        lists[row["source"]].append(row["head"])
    for row in csv.DictReader((HERE / "catalogue-later.csv").open()):
        lists[row["source"]].append(row["head"])
    for name, abc in (("abjad", ABC), ("hijai", HIJAI)):

        def token(t):
            return [abc.index(c) for c in t[2:].translate(str.maketrans("ؤئ", "وي"))]

        lists[name] = sorted(BASE, key=token)
    return {k: list(dict.fromkeys(s)) for k, s in lists.items()}


@cache
def distribution(ns):
    # Inversions contributed by item j are uniformly 0..j-1, independent for all j.
    out = [1]
    for n in ns:
        for j in range(2, n + 1):
            tmp = [0] * (len(out) + j - 1)
            for pos, c in enumerate(out):
                for m in range(j):
                    tmp[pos + m] += c
            out = tmp
    return tuple(out)


def tail(hist, inv):
    total = sum(hist)
    return dict(
        permutations=total, at_most=sum(hist[: inv + 1]), one_sided=sum(hist[: inv + 1]) / total
    )


def agreement(r, s, freeze=False):
    seq = [z for z in r if z in s]
    obs = [z for z in s if z in r]
    prior = [seq.index(z) for z in obs]
    pairs = list(combinations(range(len(obs)), 2))
    bad = sum(prior[y] < prior[x] for x, y in pairs)
    affected = [(x, y) for x, y in pairs if obs[x][2] == obs[y][2]]
    if freeze:
        first = {next(j for j, z in enumerate(obs) if z[2] == g) for g in set(z[2] for z in obs)}
        affected = [(x, y) for x, y in affected if x not in first]
    rev = sum(prior[y] < prior[x] for x, y in affected)
    groups = [n - int(freeze) for n in Counter(t[2] for t in seq).values() if n > int(freeze)]
    return dict(
        shared=len(obs),
        comparisons=len(pairs),
        reversed=bad,
        within=len(affected),
        same=len(affected) - rev,
        backwards=rev,
        multi=sum(n > 1 for n in groups),
        sizes=sorted(groups, reverse=True),
    )


def local(r, s, rows, k):
    for g in dict.fromkeys(t[2] for t in s):
        a = [t for t in r if t in s and t[2] == g]
        b = [t for t in s if t in r and t[2] == g]
        if len(a) < 2:
            continue
        seq = [a.index(t) + 1 for t in b]
        f = agreement(a, b)
        rows.append(
            (k, g, len(a), "".join(map(str, seq)), f["same"], f["backwards"], " ".join(a), " ".join(b))
        )


def main(extra):
    write(
        "catalogue-later.csv",
        "source position head",
        [(k, i, t) for k, row in later(extra).items() for i, t in enumerate(row, 1)],
    )
    tab = []
    data = {}
    references = orders()
    for k, r in references.items():
        if k == "Pen":
            continue
        block = {}
        for m, skip in (("all", False), ("fix_first", True)):
            f = agreement(r, BASE, freeze=skip)
            f["tail"] = tail(distribution(tuple(f["sizes"])), f["backwards"])
            block[m] = f
        seq = [t for t in r if t in BASE]

        # Minimum number of shared names that have to move within their own groups.
        def longest(paths):
            r = []
            for x in paths:
                r.append(1 + max([g for y, g in zip(paths, r) if y < x], default=0))
            return max(r, default=0)

        block["must_move"] = len(seq) - sum(
            longest([BASE.index(t) for t in seq if t[2] == g]) for g in set(t[2] for t in seq)
        )
        block["first_shared"] = sum(
            next(t for t in seq if t[2] == g) == next(t for t in BASE if t in seq and t[2] == g)
            for g in set(t[2] for t in seq)
            if sum(t[2] == g for t in seq) > 1
        )
        data[k] = block
        local(r, BASE, tab, k)
    write("catalogue-groups.csv", "source letter shared pattern agree disagree earlier target", tab)
    dump("catalogue-groups.json", data)


if __name__ == "__main__":
    main(*sys.argv[1:])
