"""From matching blocks to directed chains. No words are inserted at an omitted interval."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path
import sys
import numpy as np
from sentences import tokens, vector, as_letters, save, stable, value
from pieces import Index, exclusive, describe
from materials import cache, family
from structures import reference, stats
from rectangles import scan, ROUTES
from refrains import tanzil
from circle_text import cleanq

CUES = set(
    "قوله قولهٴ قال قاله يقول فرموده فرمود ميفرمايد ميفرمايند نقطه مبشر بيان باب".split()
)
CUES = {p + c for c in CUES for p in ["", "و", "ف"]}


def quran(tz):
    tanzil(tz)  # verifies the pinned input
    q = defaultdict(list)
    for line in Path(tz).read_text(encoding="utf-8").splitlines():
        if line[:1].isdigit():
            c, j, t = line.split("|")
            q[c].extend(tokens(cleanq(t)))
    return {tuple(w[i : i + 5]) for w in q.values() for i in range(len(w) - 4)}


def words(index, i, n):
    return [index.words[j] for j in index.w[i : i + n].tolist()]


def occurrence(index, start, stop):
    return [*index.locate(start), *index.locate(stop - 1)]


def matched(index, x, y, size):
    return np.array_equal(index.w[x : x + size], index.w[y : y + size])


def runs(blocks, rev=False):
    if not blocks:
        return
    z = sorted(range(len(blocks)), key=lambda i: blocks[i][1], reverse=rev)
    where = {i: t for t, i in enumerate(z)}
    start = 0
    for i, (x, y, width) in enumerate(blocks):
        end = i == len(blocks) - 1 or where[i + 1] != where[i] + 1
        if not end:
            u, v, other = blocks[i + 1]
            h = u - x - width
            j = y - v - other if rev else v - y - width
            assert h >= 0 and j >= 0
            end = max(h, j) > 76
        if end:
            if i - start >= 2 and sum(t[2] for t in blocks[start : i + 1]) >= 19:
                yield start, i + 1
            start = i + 1


def local_context(index, pos):
    a = index.first[index.documents[pos]]
    return [
        w for w in words(index, max(a, pos - 38), pos - max(a, pos - 38)) if w in CUES
    ]


def continue_to(index, x):
    n = int(index.documents[x - 1])
    end = index.first[n + 1] if n + 1 < len(index.first) else len(index.w)
    return index.w[x : min(end, x + 19)]


def trace(index, blocks, rev, pair):
    x = blocks[0][0]
    y = min(b for _, b, _ in blocks)
    u = blocks[-1][0] + blocks[-1][2]
    v = max(b + w for _, b, w in blocks)
    guides = local_context(index, y)
    loc = describe(blocks, index, 0, len(blocks))
    count = sum(i[2] for i in blocks)
    out = {
        "ids": pair,
        "kin": family(pair[0]) == family(pair[1]),
        "n": len(blocks),
        "matched": count,
        "spans": [u - x, v - y],
        "maxspan": max(u - x, v - y),
        "locations": [occurrence(index, x, u), occurrence(index, y, v)],
        "pieces": loc,
        "cue": guides,
    }
    gaps = []
    if not rev:
        s = continue_to(index, u)
        t = continue_to(index, v)
        out["available"] = [len(s), len(t)]
        out["prefix"] = next(
            (i for i, (a, b) in enumerate(zip(s, t)) if a != b), min(len(s), len(t))
        )
        for (a, b, l1), (c, d, l2) in zip(blocks, blocks[1:]):
            aa = a + l1
            bb = b + l1
            left = words(index, aa, c - aa)
            right = words(index, bb, d - bb)
            item = {"width": [len(left), len(right)]}
            if left and right:
                try:
                    p, q = [
                        vector(as_letters(" ".join(seg), "written"))
                        for seg in [left, right]
                    ]
                except KeyError:
                    item["type"] = "unknown"
                else:
                    item.update(
                        type="same" if p == q else "test",
                        totals=[value(p), value(q)],
                        hashes=[stable(" ".join(w)) for w in (left, right)],
                    )
                    if p != q:
                        gaps.append((p, q))
                        item["diff"] = abs(value(p) - value(q))
            else:
                item["type"] = "touch"
            out.setdefault("gaps", []).append(item)
    return out, gaps


def tally(gaps):
    raw = np.array([np.subtract(a, b) for a, b in gaps], dtype=np.int64)
    if not len(raw):
        return {"n": 0}
    out = {"n": len(raw)}
    for name, keys in reference():
        z = np.abs(keys @ raw.T)
        out[name] = stats((z == 0).sum(1))
    out["differences_under_six"] = Counter(int(x) for x in z[0] if x < 6)
    return out


def rank(x):
    return -x["matched"], -x["n"], x["maxspan"], x["ids"], x["locations"]


def coverage(hits, all_gaps):
    used = {}
    keep = []
    for entry in sorted(hits, key=rank):
        if entry["kin"]:
            continue
        g = all_gaps[tuple(entry["ids"] + entry["locations"][0][:2])]
        for i, j in g:
            used.setdefault(tuple(sorted((i, j))), (i, j))
            keep.append((i, j))
    return dict(raw=tally(keep), unique=tally(list(used.values())))


def inv(q):
    return sum(x > y for x, y in combinations(q, 2))


def paragraphs(pos, q):
    matches = []
    for height, width, vertical, horizontal in ROUTES[6][q]:
        row = [{a[0] for a in pos[k : k + width]} for k in range(0, 6, width)]
        col = [{a[2] for a in pos[k::width]} for k in range(width)]
        if (
            all(len(s) == 1 for s in row + col)
            and len(set.union(*row)) == height
            and len(set.union(*col)) == width
        ):
            matches.append([height, width, vertical, horizontal])
    return matches


def grids(blocks, state, ids, index):
    if len(blocks) < 6:
        return
    rev = sorted(range(len(blocks)), key=lambda k: blocks[k][1])
    for i, j, n, q in scan(
        list(enumerate(range(1, len(blocks) + 1))),
        list(enumerate([k + 1 for k in rev])),
    ):
        if n != 6:
            continue
        d = inv(q)
        if d in (0, 15):
            continue
        state["hist"][d] += 1
        if q in ROUTES[6]:
            pos = describe(blocks, index, i, i + n)
            state["fits"].append(
                dict(ids=ids, d=d, paragraphs=paragraphs(pos, q), positions=pos)
            )


def expectation(g):
    available = Counter(inv(p) for p in permutations(range(6)) if inv(p) not in (0, 15))
    successes = Counter(map(inv, ROUTES[6]))
    total = sum(g["hist"].values())
    x = sum(c * successes[k] / available[k] for k, c in sorted(g["hist"].items()))
    g.update(
        total=total,
        unconditional=total * len(ROUTES[6]) / 718,
        conditional=x,
        opportunities=dict(sorted(available.items())),
        fitting=dict(sorted(successes.items())),
    )


def run(path, tz, out):
    idx = Index((k, n, tokens(t)) for k, n, t in cache(path))
    q = quran(tz)
    result = {}
    gap_tables = {}
    for key in ["maximal", "core"]:
        result[key] = {
            "counts": Counter(),
            "forward": [],
            "reverse": [],
            "isolated": [],
            "grids": {"fits": [], "hist": Counter()},
        }
        gap_tables[key] = {}
    for a, b, seeds in idx.seeds():
        if len(seeds) < 3:
            continue
        for key, blocks in zip(result, exclusive(idx.maximal(seeds))):
            r = result[key]
            grids(blocks, r["grids"], [a, b], idx)
    # Pairs with even a single eligible seed can contain a long match.
    for a, b, seeds in idx.seeds():
        if a[:2] == b[:2]:
            continue
        for key, blocks in zip(result, exclusive(idx.maximal(seeds))):
            r = result[key]
            cnt = r["counts"]
            cnt["pairs"] += 1
            cnt["before"] += len(blocks)
            keep = []
            for x, y, z in blocks:
                assert matched(idx, x, y, z)
                t = words(idx, x, z)
                if any(tuple(t[i : i + 5]) in q for i in range(len(t) - 4)):
                    continue
                keep.append((x, y, z))
            cnt["after"] += len(keep)
            cnt["before_forward"] += sum(1 for _ in runs(blocks))
            cnt["before_reverse"] += sum(1 for _ in runs(blocks, True))
            touched = set()
            for direction in ["forward", "reverse"]:
                rev = direction == "reverse"
                for i, j in runs(keep, rev):
                    detail, gs = trace(idx, keep[i:j], rev, [a, b])
                    r[direction].append(detail)
                    touched.update(range(i, j))
                    if not rev:
                        loc = tuple([a, b] + detail["locations"][0][:2])
                        assert loc not in gap_tables[key]
                        gap_tables[key][loc] = gs
            for i, (x, y, z) in enumerate(keep):
                if z >= 19 and i not in touched:
                    r["isolated"].append(trace(idx, [(x, y, z)], False, [a, b])[0])
    for key, r in result.items():
        expectation(r["grids"])
        for direction in ["forward", "reverse", "isolated"]:
            r[direction].sort(key=rank)
        r["gaps"] = coverage(r["forward"], gap_tables[key])
        for direction in ["forward", "reverse", "isolated"]:
            h = [v for v in r[direction] if not v["kin"]]
            r[direction + "_summary"] = dict(
                excluding_kin=len(h),
                related=len(r[direction]) - len(h),
                pairs=len(set(tuple(v["ids"]) for v in h)),
                uncued=sum(not v["cue"] for v in h),
                follow={
                    str(k): sum(v.get("prefix", -1) >= k for v in h)
                    for k in [6, 12, 19]
                },
            )
    save(out / "citations.json", result)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
