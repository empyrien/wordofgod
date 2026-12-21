"""Both orders of article-bearing phrases, before interpreting any one of them."""

from collections import Counter, defaultdict
from itertools import groupby, permutations
import re
import sys
from names import dump, write
from lines import DEF
from sources import works
from geometry import ABC, abjad

NOUN = re.compile(r"^(?:[وف]?(?:[بك]?ال|لل))(.{2,})$")
VALUE = {letter: abjad(i) for i, letter in enumerate(ABC)}
FOCAL = {"السرين", "السطرين"}


def sum_letters(x):
    return sum(VALUE[c] for c in x)


def edit(a, b):
    """Indices in the longer stem (one based). Preserve ambiguous edge positions."""
    if len(a) > len(b):
        a, b = b, a
    if len(b) != len(a) + 1:
        return None
    edits = [i for i in range(len(b)) if b[:i] + b[i + 1 :] == a]
    if not edits:
        return None
    inner = [i for i in edits if 0 < i < len(b) - 1]
    return (
        b[edits[0]],
        " ".join(str(i + 1) for i in edits),
        int(bool(inner)),
        int(len(inner) == len(edits)),
    )


def triples(items, bound=150):
    """Three distinct candidates anywhere inside one paragraph."""
    for i, (a, s) in enumerate(items):
        for j in range(i + 1, len(items)):
            b, t = items[j]
            if b - a >= bound:
                break
            if s == t:
                continue
            for k in range(j + 1, len(items)):
                c, u = items[k]
                if c - a > bound:
                    break
                if u in (s, t):
                    continue
                yield (s, t, u), (a, b, c), k == i + 2


def gather(collection):
    positions = {}
    phrases = defaultdict(lambda: defaultdict(list))
    for x in works(collection):
        if x.author not in ("BB", "BH"):
            continue
        fields = []
        for i, t in enumerate(x.w):
            if t == "في" and 0 < i < len(x.w) - 1:
                left, right = x.w[i - 1], x.w[i + 1]
                if (a := NOUN.fullmatch(left)) and (b := NOUN.fullmatch(right)):
                    phrases[x.author][(a[1], b[1])].append(
                        (x.key, x.loc(i - 1), left, right, int(x.at[i - 1][0] == x.at[i + 1][0]))
                    )
            if t.endswith("ين") and (d := DEF.fullmatch(t)):
                fields.append((x.at[i][0], x.at[i][1], "ال" + d[1]))
        if fields:
            positions[x.key] = fields
    return positions, phrases


def aligned(positions):
    # Intersect the lexicons first. Keep all candidates in place in computing adjacency.
    lex = {
        a: {t for k, fs in positions.items() if k.startswith(a) for _, _, t in fs}
        for a in ("BB", "BH")
    }
    shared = lex["BB"] & lex["BH"]
    master = defaultdict(list)
    count = Counter()
    all_match, contains = [], []
    full = []
    for author in ("BB", "BH"):
        for key in sorted(positions):
            if not key.startswith(author):
                continue
            for para, rows in groupby(positions[key], lambda v: v[0]):
                seq = [(p, w) for _, p, w in rows]
                if len(seq) < 3:
                    continue
                keys = {w for _, w in seq}
                if FOCAL.issubset(keys):
                    full.append(
                        (key, para, " ".join(t for _, t in seq), " ".join(str(p) for p, _ in seq))
                    )
                if len(keys & shared) < 3:
                    continue
                for words, idx, block in triples(seq):
                    if not all(w in shared for w in words):
                        continue
                    d = idx[-1] - idx[0]
                    rec = (key, para, " ".join(map(str, idx)), d, int(block))
                    if author == "BB":
                        master[words].append(rec)
                        continue
                    for ordered in permutations(words):
                        if ordered not in master:
                            continue
                        match = (
                            "same"
                            if ordered == words
                            else "reverse"
                            if ordered == words[::-1]
                            else "changed"
                        )
                        for bb in master[ordered]:
                            span = max(bb[-2], d)
                            for bound in (40, 150):
                                if span > bound:
                                    continue
                                label = f"span{bound}_{match}"
                                count[label] += 1
                                if bb[-1] and block:
                                    count[label + "_blocks"] += 1
                                if span == 2:
                                    count[label + "_consecutive"] += 1
                            row = (match, span, " ".join(ordered), " ".join(words), *bb, *rec)
                            all_match.append(row)
                            if FOCAL.issubset(words):
                                contains.append(row)
    header = "order max_span words_BB words_BH BB paragraph_BB at_BB span_BB block_BB BH paragraph_BH at_BH span_BH block_BH"
    write("dual-triples.csv.gz", header, all_match)
    write("dual-focal.csv", header, contains)
    write("dual-chains.csv", "id paragraph chain positions", full)
    return dict(
        counts=count,
        shared_names=len(shared),
        distinct_types={k: len(v) for k, v in lex.items()},
        both_focal=len(contains),
    )


def compare(data):
    inserted, turns, dual = [], [], []
    counts = defaultdict(Counter)
    for band in ("all", "suffix"):
        for author in ("BB", "BH"):
            for (x, y), where in data[author].items():
                if band == "suffix" and not (
                    x.endswith("ين") and y.endswith("ين") and len(x) > 2 and len(y) > 2
                ):
                    continue
                c = counts[band + "_" + author]
                c["types"] += 1
                c["different_types"] += x != y
                c["occurrences"] += len(where)
                same = data["BH"].get((x, y), [])
                back = data["BH"].get((y, x), [])
                if author == "BB" and x != y:
                    c["shared_same_types"] += bool(same)
                    c["shared_reverse_types"] += bool(back)
                    for direction, other in (("same", same), ("reverse", back)):
                        for a in where:
                            for b in other:
                                if band == "all" and direction == "same":
                                    continue
                                dest = turns if band == "all" else dual
                                dest.append((direction, "ال" + x, "ال" + y, *a, *b))
                gap = edit(x, y)
                if gap:
                    c["one_letter_types"] += 1
                    c["allows_interior"] += gap[2]
                    c["interior_only"] += gap[3]
                    c["occurrences_one_letter"] += len(where)
                    c["occurrences_interior"] += len(where) * gap[2]
                    for row in where:
                        inserted.append(
                            (
                                band,
                                author,
                                *row,
                                "ال" + x,
                                "ال" + y,
                                *gap,
                                int((y, x) in data["BH" if author == "BB" else "BB"]),
                            )
                        )
    fields = (
        "direction first second BB at_BB raw1_BB raw2_BB within_BB BH at_BH raw1_BH raw2_BH within_BH"
    )
    write("dual-returns.csv", fields, dual)
    write("noun-returns.csv", fields, turns)
    write(
        "insertions.csv",
        "class author id at a b within definite_a definite_b letter positions any_internal all_internal other_direction",
        inserted,
    )
    assert counts["suffix_BB"]["occurrences"] == 27 and counts["suffix_BH"]["occurrences"] == 18
    return counts


def main(folder):
    assert edit("سر", "سطر") == ("ط", "2", 1, 1)
    assert edit("سر", "سرر") == ("ر", "2 3", 1, 0)
    assert edit("سطرين", "سرين") == ("ط", "2", 1, 1)
    assert not edit("اسرار", "اسطر")
    positions, data = gather(folder)
    triples_data = aligned(positions)
    pairs = compare(data)
    dump(
        "orientation.json",
        dict(
            alignment=triples_data,
            pair_counts=pairs,
            sums={
                k: sum_letters(k)
                for k in "ط سر سطر السر السطر سرين سطرين السرين السطرين بالسرين في".split()
            },
        ),
    )


if __name__ == "__main__":
    main(sys.argv[1])
