"""Find texts from unsegmented phrase values of BB00075.
There are no chapter/verse clues, a priori lengths or skips. Stop at a word boundary.
The seven-unit sequence uses one duplicate explained in prose.
"""

from itertools import permutations
from functools import lru_cache
from collections import Counter, defaultdict
from bisect import bisect_left
from hashlib import sha256
import sys
from number_lookup import write
from positions import val
from circle_text import conjunctions
from kawthar import load, groups
from stage import read

# as_written, remove al, remove waw, remove either, permit either,
# supplementary remove initial al except on Allah. Never cut both on one word.
MODES = ("written", "article", "waw", "either_always", "either_optional", "article_except_allah")
NONE = 1
AL = 2
WA = 4
BOTH = 8
FREE = 16
NOUN = 32
EVERY = 63
WIDTH = 6


def calls():
    labels = defaultdict(list)
    for s in [120, 126]:
        y = (66, 13, 66, 134, 114, s, 311)
        labels[y[:2] + y[3:]].append(f"{s}.unexpanded")
        for n in range(3, 8):
            for i in range(8 - n):
                labels[y[i : i + n]].append(f"{s}.{i + 1}-{i + n}")
        for num, z in enumerate(permutations(y[-4:])):
            labels[z].append(f"{s}.permutation{num}")
    return dict(labels)


LABELS = calls()
# A prefix trie indexes every requested order. Memoize every legal transition by
# the positive raw subtotal and the prefix of the first word.
INDEX = defaultdict(dict)
for goal in LABELS:
    for i, x in enumerate(goal):
        INDEX[goal[:i]][x] = goal[: i + 1]
LARGEST = {state: max(options) + WIDTH for state, options in INDEX.items()}


@lru_cache(None)
def flags(token):
    if token.startswith("ال") and len(token) > 2:
        return 31 if token != "الله" else -31
    if token.startswith("و") and len(token) > 1:
        return 6
    return 0


def adjustments(flag):
    if flag == 0:
        return ((0, EVERY),)
    mask = WA if flag == 6 else AL
    mask |= BOTH
    if flag == 31:
        mask |= NOUN
    return ((0, EVERY ^ mask), (abs(flag), mask | FREE))


@lru_cache(None)
def change(state, total, flag):
    results = []
    for amount, mask in adjustments(flag):
        n = total - amount
        if n <= 0:
            continue
        for target, after in INDEX[state].items():
            if abs(n - target) <= WIDTH:
                results.append((after, mask, n - target))
    return results


def paths(words):
    vals = [val(x) for x in words]
    marks = [flags(x) for x in words]
    length = len(vals)

    def visit(start, state, live, cuts, delta):
        if start == length:
            return
        pre = marks[start]
        cap = LARGEST[state] + abs(pre)
        total = 0
        for j in range(start, length):
            if vals[j] <= 0:
                break
            total += vals[j]
            if total > cap:
                break
            for seq, mask, err in change(state, total, pre):
                alive = live & mask
                if alive:
                    stop = cuts + (j + 1,)
                    errpath = delta + (err,)
                    if seq in LABELS:
                        yield seq, alive, stop, errpath
                    if seq in LARGEST:
                        yield from visit(j + 1, seq, alive, stop, errpath)

    for i in range(length - 2):
        yield from visit(i, (), EVERY, (i,), ())


def example(k, i, w, cuts, delta):
    return [
        k,
        i,
        cuts[0] + 1,
        [b - a for a, b in zip(cuts, cuts[1:])],
        delta,
        sha256(" ".join(w[cuts[0] : cuts[-1]]).encode()).hexdigest()[:16],
    ]


def consume(rows):
    hits = defaultdict(lambda: defaultdict(Counter))
    example_by_text = defaultdict(dict)
    exact_paths = defaultdict(set)
    count = words = 0
    for k, i, w in rows:
        count += 1
        words += len(w)
        best = {}
        for seq, mask, cuts, delta in paths(w):
            for b, mode in enumerate(MODES):
                if not (mask & (1 << b)):
                    continue
                key = (seq, mode)
                distance = max(map(abs, delta))
                hits[key]["partitions"][distance] += 1
                if distance == 0:
                    exact_paths[key].add((k, i, cuts))
                item = (key, cuts[0], cuts[-1])
                candidate = (distance, sum(map(abs, delta)), cuts, delta)
                if item not in best or candidate < best[item]:
                    best[item] = candidate
        for ((seq, mode), lo, end), (dist, _, stops, delta) in best.items():
            key = (seq, mode)
            hits[key]["spans"][dist] += 1
            if dist == 0 and mode in ("written", "either_optional", "article_except_allah"):
                sample = example(k, i, w, stops, delta)
                example_by_text[key].setdefault(sample[-1], sample)
            if k == 112:
                hits[key]["chapter112"][dist] += 1

    def pack(z):
        out = {}
        for key in ("partitions", "spans", "chapter112"):
            if key in z and (key == "spans" or z[key] != z["spans"] or key == "chapter112"):
                out[key] = [z[key][x] for x in range(WIDTH + 1)]
        return out

    items = {}
    for (seq, mode), z in hits.items():
        key = "-".join(map(str, seq))
        a = pack(z)
        if (seq, mode) in example_by_text:
            d = example_by_text[(seq, mode)]
            a["distinct_exact"] = len(d)
            a["exact_examples"] = list(d.values())[:25]
        items.setdefault(key, {})[mode] = a
    return dict(groups=count, words=words, results=items), exact_paths


def independent(chapters):
    # A second algorithm. Build arrays of cumulative letter-values. Enumerate
    # starting points and consume one whole array of targets at a time. Compare
    # all exact intervals and interior boundaries under each of the six rules.
    def candidates(w, mode):
        a = w.startswith("ال") and len(w) > 2
        b = w.startswith("و") and len(w) > 1
        take = 0
        if a and (mode in (1, 3, 4) or (mode == 5 and w != "الله")):
            take = 31
        if b and mode in (2, 3, 4):
            take = 6
        return [0, take] if mode == 4 and take else [take]

    res = defaultdict(set)
    begin = {x[0] for x in LABELS}
    for key, words in chapters.items():
        pref = [0]
        for token in words:
            assert val(token) > 0
            pref.append(pref[-1] + val(token))
        for b in range(6):
            add = [candidates(x, b) for x in words]

            def search(ends, rest):
                if not rest:
                    yield ends
                    return
                i = ends[-1]
                if i == len(words):
                    return
                for amt in add[i]:
                    v = pref[i] + rest[0] + amt
                    j = bisect_left(pref, v, i + 1)
                    if j < len(pref) and pref[j] == v:
                        yield from search(ends + (j,), rest[1:])

            by = defaultdict(list)
            for i in range(len(words)):
                for n in begin:
                    if any(True for _ in search((i,), (n,))):
                        by[n].append(i)
            for seq in LABELS:
                for i in by[seq[0]]:
                    for z in search((i,), seq):
                        res[(seq, MODES[b])].add((key, 1, z))
    return res


def describe(q):
    folded = groups(q)
    record, exact = consume((k, 1, w) for k, w in folded.items())
    alt = independent(folded)
    assert alt == exact
    record["checked_exact_partitions"] = sum(map(len, exact.values()))
    record["locations"] = {i: len(q[f"112.{i}"]) for i in range(1, 5)}
    return record


def inventory_rows(cache, prefix):
    for k, p, t in read(cache):
        if k.startswith(prefix):
            yield k, p, conjunctions(t).split()


def run(main, uth, full, cache):
    data = {
        "sequences": {"-".join(map(str, x)): v for x, v in LABELS.items()},
        "details": "Histogram bins give minimum absolute tolerance 0 to 6 per span. Partitions omitted when identical. Missing modes, sequences or chapter hits mean zero. An example gives record, paragraph, one-based start in that group, widths in words, signed errors and a 16-character SHA-256 prefix of normalized text. Quran starts count from the first word of the chapter.",
    }
    for f, p, kind in ((main, full, "simple"), (uth, uth, "uthmani")):
        q, _ = load(f, p, kind)
        data[kind] = describe(q)
        print(kind, data[kind]["checked_exact_partitions"], flush=True)
    for prefix in ("BB", "BH"):
        data[prefix] = consume(inventory_rows(cache, prefix))[0]
        print(prefix, data[prefix]["words"], flush=True)
    return data


if __name__ == "__main__":
    write(run(*sys.argv[1:5]), sys.argv[5])
