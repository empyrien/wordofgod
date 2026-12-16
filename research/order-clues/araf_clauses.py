"""Three witness readings in X.9. Check title order and every one-block omission.

All comparisons are at the normalized word level, not the line, byte, or glyph level.
The generated readings are normalized collation text, not diplomatic transcriptions.
Indices are one-based except the explicit number of words retained at a cut.
"""

import sys
from collections import Counter
from itertools import product, permutations, combinations
from circle_text import conjunctions
from stage import read
from intact_spans import save
from number_lookup import write
from five_links import TARGET, names, gaps
from five_inflected import match

NOUN = dict(zip("ABCDE", "معروف موصوف محبوب مقصود معبود".split()))
VERB = dict(zip("ABCDE", "يعرف يوصف يحب يقصد يعبد".split()))
END = dict(zip("ABCDE", "عابدون ذاكرون قانتون عاملون ساجدون".split()))


def initial(order, last_min=True, raised=True):
    v = []
    for k in order:
        sentence = (
            "قل الله "
            + NOUN[k]
            + " عند كل شيء ولا "
            + VERB[k]
            + " من شيء الا الله وكل له "
            + END[k]
        )
        if not last_min and k == "D":
            sentence = sentence.replace(" من ", " ")
        if not raised and k == "E":
            sentence = sentence.replace(" عند ", " ")
        v.extend(sentence.split())
    return v


def rank4(which):
    # Closed span through the last title. Exclude the following variegated praise.
    a = "معروف الا الله جل جلاله ولا موصوف الا اياه"
    b = " عزا عزازه ولا محبوب الا اياه مدا امداده ولا مقصود الا اياه"
    if which == "C":
        b = ""
    p = " علي" if which == "INBA" else " اعلي"
    return (a + b + p + " ارتفاعه ولا معبود").split()


def edit(a, b, trace=False):
    z = [list(range(len(b) + 1))]
    for i, x in enumerate(a, 1):
        t = [i]
        for j, y in enumerate(b, 1):
            t.append(min(t[-1] + 1, z[-1][j] + 1, z[-1][j - 1] + int(x != y)))
        z.append(t)
    i, j = len(a), len(b)
    if not trace:
        return z[i][j]
    way = []
    while i or j:
        if i and j and z[i][j] == z[i - 1][j - 1] + int(a[i - 1] != b[j - 1]):
            if a[i - 1] != b[j - 1]:
                way.append(["replace", i, a[i - 1], j, b[j - 1]])
            i -= 1
            j -= 1
        elif i and z[i][j] == z[i - 1][j] + 1:
            way.append(["drop", i, a[i - 1]])
            i -= 1
        else:
            way.append(["add", j, b[j - 1]])
            j -= 1
    assert len(way) == z[-1][-1]
    return way[::-1]


def prefix(x, y):
    n = 0
    for a, b in zip(x, y):
        if a != b:
            break
        n += 1
    return n


def assess(a, b, n):
    runs = []
    for i in range(len(a) - n + 1):
        j = i + n
        t = a[:i] + a[j:]
        e = edit(t, b, True)
        # Around the two junctions in the long reading, how many words are
        # identical just before both cuts, and just after both?
        left = prefix(a[:i][::-1], a[:j][::-1])
        right = prefix(a[i:], a[j:])
        runs.append(
            dict(
                start=i + 1,
                end=j,
                drop=n,
                edits=len(e),
                one_alignment=e,
                same_before=left,
                same_after=right,
                left=a[i - left : i],
                right=a[j : j + right],
                out=t,
            )
        )
    best = min(z["edits"] for z in runs)
    leaders = [z for z in runs if z["edits"] == best]
    candidates = []
    for row in leaders:
        if not any(z == row["out"] for z in candidates):
            candidates.append(row["out"])
    summary = dict(
        lengths=[len(a), len(b)],
        gap=n,
        trials=len(runs),
        ordinary_distance=edit(a, b),
        other_edits=best,
        possible_starts=[r["start"] for r in leaders],
        distinct_shorter=len(candidates),
        max_repeated_adjacent=max(t["same_before"] + t["same_after"] for t in leaders),
        histogram=Counter(t["edits"] for t in runs),
        example_edits=leaders[0]["one_alignment"],
    )
    return summary, runs


def report(t):
    q = [(i, names([m[0]])) for i, u in enumerate(t, 1) if (m := match(u)) and m[0] in TARGET]
    a = [i for i, k in q]
    return dict(length=len(t), order="".join(k for i, k in q), at=a, gaps=gaps(a))


def eligible(proposal, sub):
    return any("".join(s) == sub for s in combinations(proposal, len(sub)))


def main(path, details):
    groups = {
        n: conjunctions(t.replace("شييء", "شيء")).split()
        for k, n, t in read(path)
        if k == "BB00003" and n in (4197, 4217)
    }
    small = groups[4197]
    expected = initial("ACD")
    expected[29] = "ساجدون"
    del expected[33]
    assert small == expected
    assert groups[4217][4:29] == rank4("INBA")
    pool = {"INBA": small, "C": initial("ACBD")}
    pool["C_alt"] = ["يصف" if u == "يوصف" else u for u in pool["C"]]
    for mn, raised in product((True, False), repeat=2):
        code = "H" + ("_min" if mn else "_no_min") + ("_raised" if raised else "_no_raised")
        pool[code] = initial("ACBED", mn, raised)
    fourth = {tag: rank4(tag) for tag in ("INBA", "H", "C")}
    fourth["C_alt"] = ["ارتقاء" if u == "ارتفاعه" else u for u in fourth["C"]]
    scores = {}
    cuts = {}

    def compare(key, a, b, width):
        scores[key], cuts[key] = assess(a, b, width)

    for src, long in pool.items():
        if not src.startswith("H"):
            continue
        for label, n in (("INBA", 30), ("C", 15), ("C_alt", 15)):
            b = pool[label]
            compare("I/" + src + "/" + label, long, b, n)
            if n != len(long) - len(b):
                compare("I/" + src + "/" + label + "/length", long, b, len(long) - len(b))
    compare("I/C/INBA", pool["C"], small, 15)
    compare("I/C/INBA/length", pool["C"], small, len(pool["C"]) - len(small))
    compare("I/C_alt/INBA", pool["C_alt"], small, 15)
    compare("I/C_alt/INBA/length", pool["C_alt"], small, len(pool["C_alt"]) - len(small))
    for key in ["INBA", "H"]:
        for reading in ("C", "C_alt"):
            compare("IV/" + key + "/" + reading, fourth[key], fourth[reading], 12)
    assert scores["I/H_min_raised/C"]["other_edits"] == 0
    assert scores["I/H_min_raised/INBA"]["other_edits"] == 1
    assert scores["IV/H/C"]["other_edits"] == 0
    all_order = list(map("".join, permutations("ABCDE")))
    both = ["A" + a + b for a in ("BC", "CB") for b in ("DE", "ED")]
    comparisons = {}
    for sub in ["ACD", "ACBD", "ACBED"]:

        def selection(subset):
            return [v for v in subset if eligible(v, sub)]

        comparisons[sub] = dict(
            unrestricted=selection(all_order),
            first_fixed=selection([s for s in all_order if s.startswith("A")]),
            pairs_fixed=selection(both),
        )
    save(dict(first=pool, fourth=fourth, tests=cuts), details)
    return dict(
        first={k: report(v) for k, v in pool.items()},
        fourth={k: report(v) for k, v in fourth.items()},
        scores=scores,
        completions=comparisons,
    )


if __name__ == "__main__":
    write(main(sys.argv[1], sys.argv[2]), sys.argv[3])
