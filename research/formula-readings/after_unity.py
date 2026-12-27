"""Compare three ordered prayer elements and four independently attested units.
python3 -B research/formula-readings/after_unity.py RAW OUT PRIVATE
"""

import csv
import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import accumulate, permutations
from pathlib import Path

from numeral_advice import alphabet, records, write
from two_limits import target

MAIN = "BB00041"


# Sets of whole-token coordinates [start,stop), counting from 0 internally.
def find_tokens(w, exp):
    regex = re.compile(exp)
    return [(i, i + 1) for i, t in enumerate(w) if regex.fullmatch(t)]


def local(w):
    # length preserving on prepared spellings
    return [x.replace("ة", "ه").replace("ى", "ي") for x in w]


def spans(w):
    s = "".join(w)
    starts = list(accumulate(map(len, w), initial=0))

    def find(exp, whole=True):
        a = []
        for m in re.finditer(exp, s):
            i = bisect_right(starts, m.start()) - 1
            j = bisect_right(starts, m.end() - 1)
            if whole and starts[i] != m.start():
                if starts[i] + 1 != m.start() or s[starts[i]] not in "وف":
                    continue
            if whole and starts[j] != m.end():
                continue
            a.append((i, j))
        return a

    return find


def chains(events, order, span):
    def search(prefix):
        if len(prefix) == len(order):
            yield prefix
            return
        for loc in events[order[len(prefix)]]:
            if prefix and loc[0] < prefix[-1][1]:
                continue
            if prefix and span and loc[1] - prefix[0][0] > span:
                break
            yield from search(prefix + [loc])

    yield from search([])


def prayer(title):
    t = title.casefold().translate(str.maketrans("áíúʿ‘’", "aiu'''"))
    return bool(
        re.search(r"prayer|supplication|devotion|du'?a|munajat|ziyarat|visitation|salat", t)
    )


def run(r, o, d):
    o.mkdir(parents=True, exist_ok=True)
    d.mkdir(parents=True, exist_ok=True)
    _, v = alphabet(r)
    titles = {
        row["PIN"]: prayer(row["Title"]) for row in csv.DictReader((r / "catalog.csv").open())
    }
    rows = []
    seqs = []
    windows = []
    pres = []
    ctx = []
    occurrences = []
    pair_rows = []
    score = defaultdict(Counter)
    family = defaultdict(set)
    orders = ["".join(u) for n in (1, 2, 3) for u in permutations("SHT", n)]
    orders += ["source", "broad_ST", "broad_S", "broad_T"]
    for p, f, l, b, h in records(r, ("BB", "BH")):
        w = [v[k] for k in h]
        n = len(w)
        if not n:
            continue
        near = local(w)
        match = spans(near)
        quotes = list(target(w))

        def par(i):
            return bisect_right(b, i) + 1

        def excerpt(i, j):
            return " ".join(w[max(i, 0) : min(j, n)])

        q = match("لاحولولاقوهالا(?:بالله|بك)")
        a = {
            "S": find_tokens(near, "[وف]?اصنع"),
            "H": q,
            "T": find_tokens(near, "[وف]?(?:توكلت|متوكلا)"),
        }
        # Broader retrieval for variants. No inference from the unvowelled letters.
        broad = {"S": find_tokens(near, ".*صنع.*"), "T": find_tokens(near, ".*(?:توكل|متوكل).*")}
        words = {
            "I": match("حسبياللهوكفي", False),
            "D": match("سمعاللهلمندع[اي]", False),
            "W": match("وراءاللهمنتهي", False),
            "B": match("وانهبريءممنتبرا", False),
        }
        ext = {
            "I": match("حس[بني]+اللهوك[ف]+[ريا]", False),
            "W": match("ور(?:اء|ا|ي|ء)اللهمنتهي", False),
            "D": match("سمعاللهلمندع[ايا]", False),
            "B": match("وانهبر[ئي]ء?ممنتبر[ءاي]", False),
        }
        for group, z in [("primary", a), ("fifth", words), ("spelling", ext)]:
            for k, ls in z.items():
                for i, j in ls:
                    rows.append([p, f, par(i), i + 1, j, group, k, int(titles[p])])
                    if group != "primary" or k == "S":
                        ctx.append([p, par(i), i + 1, group, k, excerpt(i - 10, j + 13)])
        last = quotes[-1] if quotes else None
        for i, j in quotes:
            after = {k: [(u, z) for u, z in sites if u >= j] for k, sites in a.items()}
            post = [(after[k][0][0] + 1 if after[k] else 0) for k in "SHT"]
            prior = next(chains(after, "ST", None), None)
            full = next(chains(after, "SHT", 150), None)
            seqs.append(
                [
                    p,
                    f,
                    par(i),
                    i + 1,
                    j,
                    int((i, j) == last),
                    int(titles[p]),
                    *post,
                    int(bool(prior)),
                    int(bool(full)),
                    n - j,
                ]
            )
            windows.append([p, par(i), i + 1, j, n - j, excerpt(j, j + 170)])
            if p == MAIN:
                pre = {
                    "invocation": match("بسماللهالرحمنالرحيم"),
                    "blessing": match("(?:صل|صلي|تصلي)عليمحمد(?:وال|وعليال)محمد"),
                    "short": match("افعلبيماانتاهله"),
                    "amen": match("امينامين"),
                }
                for label, start in [("all", 0), ("500", max(0, i - 500))]:
                    for category, z in pre.items():
                        hits = [x + 1 for x, y in z if start <= x and y <= i]
                        pres.append([p, label, category, len(hits), " ".join(map(str, hits))])
        for label, E in [("strict", words), ("spelling", ext)]:
            # Locate the earliest consecutive pair, before checking a third.
            ranking = "IDWB"
            pairs = []
            for u, k in enumerate(ranking[:-1]):
                for x, y in chains(E, ranking[u : u + 2], 80):
                    pairs.append((x, y, u))
            for x, y, u in sorted(pairs):
                test = ranking[u + 2 : u + 3]
                z = next((j + 1 for j, k in E.get(test, []) if j >= y[1] and k - y[1] <= 80), 0)
                pair_rows.append(
                    [p, f, par(x[0]), label, ranking[u : u + 2], x[0] + 1, y[0] + 1, test, z]
                )
        for name in orders:
            for span in (150, 0):
                if name == "source":
                    count = 1
                else:
                    z = broad if name.startswith("broad_") else a
                    k = name.split("_")[-1]
                    matches = list(chains(z, k, span))
                    count = len(matches)
                    if (span == 150 and len(k) == 3) or (not span and k == "SHT"):
                        for chain in matches:
                            occurrences.append(
                                [
                                    p,
                                    f,
                                    par(chain[0][0]),
                                    name,
                                    span,
                                    *[u + 1 for u, j in chain],
                                    chain[-1][1] - chain[0][0],
                                ]
                            )
                if not count:
                    continue
                for kind in ("all", "elsewhere", "prayer", "prayer_elsewhere"):
                    if "elsewhere" in kind and (p == MAIN or f == MAIN):
                        continue
                    if "prayer" in kind and not titles[p]:
                        continue
                    key = (p[:2], kind, span, name)
                    score[key]["hits"] += count
                    score[key]["works"] += 1
                    family[key].add(f)
    results = []
    for panel in ("BB", "BH"):
        for kind in ("all", "elsewhere", "prayer", "prayer_elsewhere"):
            for s in (150, 0):
                for name in orders:
                    k = panel, kind, s, name
                    results.append([*k, score[k]["hits"], score[k]["works"], len(family[k])])
    write(o, "after-unity-counts", "panel scope limit order hits works families", results)
    write(
        o, "after-unity-places", "work family paragraph start end panel unit is_prayer_title", rows
    )
    write(o, "after-unity-before", "work scope item count positions", pres)
    write(
        o,
        "after-unity-order",
        "work family paragraph order limit first second third span",
        occurrences,
    )
    write(
        o,
        "after-unity-quotes",
        "work family paragraph start end last prayer S H T S_then_T SHT_150 available",
        seqs,
    )
    write(
        o, "after-unity-pairs", "work family paragraph match pair start second test at", pair_rows
    )
    write(d, "after-unity-words", "work paragraph start group item context", ctx)
    write(d, "after-unity-ends", "work paragraph start end available context", windows)
    print("anchors", Counter((s[5], s[6]) for s in rows))
    print("orders", Counter((s[3], s[4]) for s in occurrences))
    print("pairs", len(pair_rows))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
