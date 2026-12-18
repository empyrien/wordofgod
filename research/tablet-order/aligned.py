"""Consecutive epithets with exact and non-anagram abjad constraints."""

from collections import defaultdict, Counter
from itertools import combinations
from materials import documents, family, save
from volumes import mark, TO, V, W
import sys


def sequences(D, kind, cut):
    for k, d in D.items():
        selected = set()
        if kind == "pronoun":
            selected = {(r.p, z) for r in d.runs for z in range(r.a + 1, r.b)}
        s = []
        for p, row in d.paragraphs.items():
            for j, (t, *_) in enumerate(row):
                if cut and t == "انتهي" and s:
                    yield k, s
                    s = []
                f = mark(t)
                if f and (kind != "pronoun" or (p, j) in selected):
                    s.append((TO[f], p, j + 1))
                elif kind == "intact" and s:
                    yield k, s
                    s = []
            if kind == "intact" and s:
                yield k, s
                s = []
        if s:
            yield k, s


SORTED = ["".join(sorted(w)) for w in W]
VAL = V.tolist()


def compare(n, seqs):
    index = defaultdict(lambda: defaultdict(list))
    for k, seq in seqs:
        ids = [t[0] for t in seq]
        nums = [VAL[z] for z in ids]
        for j in range(len(seq) - n + 1):
            key = tuple(nums[j : j + n])
            titles = tuple(ids[j : j + n])
            index[key][titles].append((k, seq, j))
    count = Counter(signatures=len(index))
    evidence = []
    for group, chains in index.items():
        loc = Counter()
        for members in chains.values():
            loc.update(k for k, s, i in members)
        m = sum(loc.values())
        total = (m * m - sum(t * t for t in loc.values())) // 2
        if not total:
            continue
        count["overlap"] += 1
        count["pairs"] += total
        for a, b in combinations(chains, 2):
            changes = [i for i in range(n) if SORTED[a[i]] != SORTED[b[i]]]
            if not changes:
                continue
            x = Counter(k for k, s, i in chains[a])
            y = Counter(k for k, s, i in chains[b])
            weight = len(chains[a]) * len(chains[b]) - sum(x[k] * y[k] for k in x)
            if not weight:
                continue
            count["non_anagram"] += weight
            equal = [i for i in range(n) if a[i] == b[i]]
            if equal:
                count["plus_anchor"] += weight
            if len(changes) >= 2:
                count["two_changes"] += weight
            if len({group[i] for i in changes}) < 2:
                continue
            count["two_values"] += weight
            if not equal:
                continue
            count["eligible"] += weight

            def addresses(s):
                return [
                    [k, [[p, j] for z, p, j in w[i : i + n]]] for k, w, i in chains[s]
                ]

            evidence.append(
                dict(
                    values=group,
                    one=[W[t] for t in a],
                    other=[W[t] for t in b],
                    pairs=weight,
                    first=addresses(a),
                    second=addresses(b),
                )
            )
    return dict(count), evidence


def analysis(D, kind, cut):
    seqs = [(k, z) for k, z in sequences(D, kind, cut) if len(z) >= 3]
    summary = {"sequences": len(seqs), "works": len(set(k for k, z in seqs))}
    ledger = {}
    for n in range(3, 7):
        c, e = compare(n, seqs)
        summary[str(n)] = c
        ledger[str(n)] = e
        print(
            kind,
            cut,
            n,
            [
                c.get(x, 0)
                for x in [
                    "pairs",
                    "non_anagram",
                    "two_changes",
                    "two_values",
                    "eligible",
                ]
            ],
            flush=True,
        )
    # A longer window may have two changes far apart and an anchor even
    # if no single shorter subwindow contains all three. Stop only on zero
    # repeated numerical signatures across works.
    all_sizes = []
    for n in range(7, 1 + max(len(w) for k, w in seqs)):
        seqs = [(k, w) for k, w in seqs if len(w) >= n]
        c, e = compare(n, seqs)
        if not c.get("pairs"):
            break
        summary[str(n)] = c
        if e:
            ledger[str(n)] = e
        all_sizes.append(n)
    summary["longest_any"] = max(
        [n for n in range(3, 7) if summary[str(n)].get("pairs")] + all_sizes + [0]
    )
    summary["longest_eligible"] = max([int(k) for k, v in ledger.items() if v] + [0])
    return summary, ledger


def main(src, folder):
    D = {
        k: d
        for k, d in documents(src, folder).items()
        if k == family(k) and not d.marked
    }
    res = {}
    data = {}
    for cut in (True, False):
        for style in ("intact", "pronoun", "all"):
            key = style + ("/bounded" if cut else "/whole")
            res[key], data[key] = analysis(D, style, cut)
            print(
                key, res[key]["longest_any"], res[key]["longest_eligible"], flush=True
            )
    save("aligned.json", res)
    save("aligned-records.json.gz", data)


if __name__ == "__main__":
    main(*sys.argv[1:])
