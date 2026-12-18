"""Exact distinctive phrase overlaps. See both pieces-plan.md and piece-ends-plan.md."""

from pathlib import Path
from collections import Counter, defaultdict
from itertools import groupby
from array import array
from bisect import bisect_right
import sys
import numpy as np
from sentences import numbered, normalize, tokens, save
from witness import old
from materials import cache, family
from rectangles import scan, ROUTES

SIZE = 5


class Index:
    def __init__(self, rows):
        store = array("i")
        assert store.itemsize == 4
        ids = {}
        marks = []
        pars = []
        first = []
        names = []
        for k, block in groupby(rows, key=lambda x: x[0]):
            if not k.startswith(("BH", "BB")):
                continue
            names.append(k)
            first.append(len(store))
            for _, n, words in block:
                if not words:
                    continue
                marks.append(len(store))
                pars.append(n)
                store.extend(ids.setdefault(t, len(ids)) for t in words)
        assert len(set(names)) == len(names)
        self.w = np.frombuffer(store, np.int32)
        self.words = tuple(ids)
        self.names = names
        self.pars = pars
        self.first = first
        self.marks = marks + [len(store)]
        self.documents = np.repeat(
            np.arange(len(names), dtype=np.int32), np.diff(first + [len(store)])
        )
        self.paridx = np.repeat(
            np.arange(len(marks), dtype=np.int32), np.diff(self.marks)
        )
        self.stats = dict(
            records=Counter(k[:2] for k in names),
            pars=len(pars),
            words=len(store),
            vocab=len(ids),
        )

    def locate(self, i):
        p = int(self.paridx[i])
        return [self.pars[p], i - self.marks[p] + 1]

    def seeds(self):
        """All cross-record pairs with a five-gram unique within each source.
        Sort exact tuples with the document identifier as the final tiebreak.
        """
        w = self.w
        codes = np.array(
            [int(k[2:]) + (100000 if k.startswith("BH") else 0) for k in self.names]
        )
        which = self.documents
        ok = self.paridx[: len(w) - SIZE + 1] == self.paridx[SIZE - 1 :]
        start = np.flatnonzero(ok).astype(np.int32)
        keys = [w[start + i] for i in reversed(range(SIZE))]
        order = np.lexsort([codes[which[start]], *keys])
        ordered = start[order]
        del start, keys, order, ok
        equal = np.ones(len(ordered) - 1, dtype=bool)
        for i in range(SIZE):
            v = w[ordered + i]
            equal &= v[1:] == v[:-1]
        begin = np.r_[True, ~equal]
        doc = which[ordered]
        repeated = equal & (doc[1:] == doc[:-1])
        different = ~np.r_[False, repeated]
        group = np.cumsum(begin, dtype=np.int32) - 1
        freq = np.bincount(group[different])
        singles = different & (~np.r_[repeated, False])
        use = singles & (freq[group] <= 10) & (freq[group] >= 2)
        self.stats.update(
            seeds=len(ordered),
            types=len(freq),
            shared_types=int((freq >= 2).sum()),
            rare_shared_types=int(((freq >= 2) & (freq <= 10)).sum()),
        )
        keys = group[use]
        pos = ordered[use]
        del group, ordered, doc, repeated, begin, different, singles, use, equal
        chunks = []
        for offset in range(1, 10):
            i = np.flatnonzero(keys[:-offset] == keys[offset:])
            if not len(i):
                break
            chunks.append(np.column_stack((pos[i], pos[i + offset])))
        if not chunks:
            self.stats.update(seed_pairs=0, record_pairs=0)
            return
        p = np.vstack(chunks)
        del chunks
        a, b = p.T
        key = which[a].astype(np.int64) * len(self.names) + which[b]
        order = np.lexsort((b, a, key))
        p = p[order]
        key = key[order]
        s = np.r_[0, np.flatnonzero(key[:-1] != key[1:]) + 1, len(key)].tolist()
        self.stats.update(seed_pairs=len(a), record_pairs=len(s) - 1)
        for i, j in zip(s, s[1:]):
            x, y = divmod(int(key[i]), len(self.names))
            assert self.names[x] < self.names[y]
            yield self.names[x], self.names[y], p[i:j].tolist()

    def maximal(self, pairs):
        """Return (x,y,width) -> all seed x-coordinates. Never bridge a paragraph."""
        runs = defaultdict(list)
        by_delta = {}
        for x, y in pairs:
            old = by_delta.get(y - x)
            if old and old[0] <= x and old[0] + old[2] >= x + SIZE:
                runs[old].append(x)
                continue
            left = 0
            a, b = self.paridx[x], self.paridx[y]
            low = min(x - self.marks[a], y - self.marks[b])
            while left < low and self.w[x - left - 1] == self.w[y - left - 1]:
                left += 1
            right = SIZE
            high = min(self.marks[a + 1] - x, self.marks[b + 1] - y)
            while right < high and self.w[x + right] == self.w[y + right]:
                right += 1
            key = (x - left, y - left, right + left)
            runs[key].append(x)
            by_delta[y - x] = key
        return runs


def exclusive(pool):
    cnt = Counter()
    for x, y, width in pool:
        cnt.update(range(x, x + width))
        cnt.update(range(y, y + width))
    initial = []
    core = []
    for key in sorted(pool, key=lambda k: (-k[2], k[0], k[1])):
        x, y, width = key
        if all(cnt[x + a] >= 1 and cnt[y + a] >= 1 for a in range(width)):
            initial.append(key)
            for base in (x, y):
                for a in range(width):
                    cnt[base + a] = -abs(cnt[base + a])
        if not any(abs(cnt[x + a]) > 1 or abs(cnt[y + a]) > 1 for a in range(width)):
            core.append(key)
            continue
        cuts = (
            [-1]
            + [a for a in range(width) if abs(cnt[x + a]) > 1 or abs(cnt[y + a]) > 1]
            + [width]
        )
        keep = None
        for start, end in zip(cuts, cuts[1:]):
            length = end - start - 1
            if length < SIZE or (keep and keep[2] >= length):
                continue
            begin = x + start + 1
            i = bisect_right(pool[key], begin - 1)
            if i < len(pool[key]) and pool[key][i] + SIZE <= begin + length:
                keep = (begin, y + start + 1, length)
        if keep:
            core.append(keep)
    return sorted(initial), sorted(core)


def bell(folder, legacy):
    t = next(t for _, k, n, _, t, _ in numbered(folder, "DR") if k == "DR26" and n == 1)
    z = " ".join(s for n, s in old(legacy, "at") if n in (100, 101))
    a = "هذه روضة الفردوس"
    b = "وان هذا لحق معلوم"
    z = z[z.index(a) :]
    w = tokens(z)
    line = w[: w.index("معلوم") + 1]
    assert " ".join(line).endswith(b)
    return calculation([("BH00001", 1, tokens(normalize(t))), ("BH00002", 1, line)])


def calculation(rows):
    idx = Index(rows)
    results = []
    for a, b, seeds in idx.seeds():
        for blocks in exclusive(idx.maximal(seeds)):
            results.append(
                {
                    "blocks": [
                        [idx.locate(i)[1], idx.locate(j)[1], width]
                        for i, j, width in blocks
                    ],
                    "order": [
                        blocks.index(k) + 1 for k in sorted(blocks, key=lambda k: k[1])
                    ],
                }
            )
    return results


def distance(row):
    return min(
        sum(x != y for x, y in zip(row, r))
        for r in [range(len(row)), reversed(range(len(row)))]
    )


def monitors():
    return {
        "summary": Counter(),
        "by_size": defaultdict(Counter),
        "within361": defaultdict(Counter),
        "examples": [],
        "longest": {},
        "_seen": defaultdict(set),
        "_records": defaultdict(set),
    }


def describe(blocks, index, first, last):
    return [
        [*index.locate(i), *index.locate(j), width]
        for i, j, width in blocks[first:last]
    ]


def streak(x, step):
    if not x:
        return (0, 0)
    best = 1
    start = b = 0
    for k in range(1, len(x)):
        if x[k] != x[k - 1] + step:
            start = k
        if k - start + 1 > best:
            b = start
            best = k - start + 1
    return b, best


def assess(record, index, blocks, names):
    n = len(blocks)
    a = record["summary"]
    a["qualified_pairs"] += 1
    a["kept_blocks"] += n
    a["kept_word_pairs"] += sum(z[2] for z in blocks)
    a["at_least_four"] += int(n >= 4)
    a["at_least_six"] += int(n >= 6)
    if not blocks:
        return
    fa = tuple(family(k) for k in names)
    xy = list(range(n))
    zy = sorted(xy, key=lambda j: blocks[j][1])
    assert all(blocks[i][0] + blocks[i][2] <= blocks[j][0] for i, j in zip(xy, xy[1:]))
    assert all(blocks[i][1] + blocks[i][2] <= blocks[j][1] for i, j in zip(zy, zy[1:]))
    for direction, step in [("forward", 1), ("reverse", -1)]:
        start, m = streak(zy, step)
        if m >= 6:
            a[direction + "_six"] += 1
            record["_seen"][direction].add(fa)
            record["_records"][direction].update(names)
        if m >= 2:
            ids = zy[start : start + m]
            i = min(ids)
            wordcount = sum(x[2] for x in blocks[i : i + m])
            cur = record["longest"].get(direction, {})
            if (m, wordcount) > (cur.get("n", 0), cur.get("words", 0)):
                record["longest"][direction] = dict(
                    pair=names,
                    n=m,
                    words=wordcount,
                    positions=describe(blocks, index, i, i + m),
                )
    if n < 4:
        return
    rec = {"pair": names, "intervals": []}
    for i in range(n - 1):
        x, y, width = blocks[i]
        u, v, r = blocks[i + 1]
        a["abutting_in_first"] += int(x + width == u)
        a["abutting_in_both"] += int(x + width == u and y + width == v)
    for i, j, k, q in scan(
        list(enumerate(range(1, n + 1))), list(enumerate([a + 1 for a in zy]))
    ):
        x = blocks[i][0]
        y = blocks[zy[j]][1]
        u = blocks[i + k - 1]
        v = blocks[zy[j + k - 1]]
        spans = [u[0] + u[2] - x, v[1] + v[2] - y]
        dif = distance(q)
        qualified = q in ROUTES[k]
        for label in ["by_size"] + (["within361"] if max(spans) <= 361 else []):
            cnt = record[label][k]
            cnt["windows"] += 1
            cnt[
                "forward"
                if q[0] == 0 and not dif
                else "backward"
                if not dif
                else "other"
            ] += 1
            if qualified:
                cnt["fits"] += 1
                if dif >= 4:
                    cnt["four_or_more"] += 1
        if qualified:
            record["_seen"]["two_by_two" if k == 4 else "large"].add(fa)
            record["_records"]["two_by_two" if k == 4 else "large"].update(names)
            rec["intervals"].append(
                dict(
                    size=k,
                    span=spans,
                    order=[z + 1 for z in q],
                    orientation=ROUTES[k][q],
                    changed=dif,
                    positions=describe(blocks, index, i, i + k),
                )
            )
    if rec["intervals"]:
        record["examples"].append(rec)
        a["pairs_with_fit"] += 1
        if any(t["size"] > 4 for t in rec["intervals"]):
            a["pairs_with_large_fit"] += 1


def finalize(tables):
    for panel in tables.values():
        for group in panel.values():
            for k, v in [("_seen", "families"), ("_records", "records")]:
                group[v] = {name: len(keys) for name, keys in group.pop(k).items()}
            for key in ("by_size", "within361"):
                group[key] = dict(sorted(group[key].items()))


def verify():
    # The same literal repeated sequence is ineligible in one record; partial overlaps are not reused.
    def story(order, step="a"):
        return [
            w for i in order for w in [str(i) + chr(j + 65) for j in range(7)] + [step]
        ]

    for order in [
        (0, 3, 1, 4, 2, 5),
        (0, 3, 6, 1, 4, 7, 2, 5, 8),
        (0, 2, 1, 3, 4, 5),
        tuple(reversed(range(7))),
    ]:
        x = story(range(len(order)))
        y = story(order, "b")
        a, b = calculation([("BH00002", 1, y), ("BH00001", 1, x)])
        for result in (a, b):
            assert tuple(i - 1 for i in result["order"]) == order
        assert (order in ROUTES.get(len(order), {})) == (order[1] == 3)
    x = story([1, 2, 1])
    y = story([2, 1], "b")
    for obj in calculation([("BH00001", 1, x), ("BH00002", 1, y)]):
        assert len(obj["blocks"]) == 1
    x = exclusive({(0, 90, 9): [0, 1, 2], (8, 54, 10): [9, 11]})
    assert x == ([(8, 54, 10)], [(0, 90, 8), (9, 55, 9)])
    assert (
        list(Index([("BH" + str(10000 + j), 1, "abcde") for j in range(11)]).seeds())
        == []
    )
    assert streak([0, 1, 4, 3, 2], -1) == (2, 3)


def run(path, folder, legacy, out):
    verify()
    control = bell(folder, legacy)
    print("Bell", control, flush=True)
    index = Index((k, n, tokens(t)) for k, n, t in cache(path))
    print(index.stats, flush=True)
    result = {
        "index": index.stats,
        "bell": control,
        "panels": {k: defaultdict(monitors) for k in ("maximal", "core")},
    }
    retained = {}
    count = 0
    for a, b, pairs in index.seeds():
        if not count:
            print(index.stats, flush=True)
        count += 1
        panel = a[:2] + "-" + b[:2] + ("/kin" if family(a) == family(b) else "/other")
        blocks = index.maximal(pairs)
        if len(blocks) == 1:
            # The only possible order is the identical singleton.
            word_length = next(iter(blocks))[2]
            for r in result["panels"].values():
                h = r[panel]["summary"]
                h["qualified_pairs"] += 1
                h["kept_blocks"] += 1
                h["kept_word_pairs"] += word_length
            continue
        x, y = exclusive(blocks)
        if max(len(x), len(y)) >= 4:
            entry = [describe(x, index, 0, len(x))]
            if y != x:
                entry.append(describe(y, index, 0, len(y)))
            retained[a + "." + b] = entry
        for t, items in zip(result["panels"].values(), (x, y)):
            assess(t[panel], index, items, (a, b))
    finalize(result["panels"])
    result["at_least_four_either"] = len(retained)
    save(out / "pieces-positions.json.gz", retained)
    save(out / "pieces.json", result)
    print("Pairs", count, "retained", len(retained))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
