"""Two independent position masks between repetitions. See refrain-plan.md."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
import json
import gzip
import sys
from pathlib import Path
import numpy as np
from crossing import HASHES, read, tokens, family, val, ab, idx, alpha, write, lang
from intact_spans import save

MARK = "\u0674"
ab[MARK] = 1
idx[MARK] = idx["ا"]
val.cache_clear()
SETS = ("first", "reserve", "sermon", "BB", "AB")


def digest(s):
    return sha256(s.encode()).hexdigest()


def group(k):
    if k.startswith("BH"):
        if k == family("BH00181"):
            return "sermon"
        return SETS[int(digest("refrain-17/" + k), 16) % 2]
    return k[:2]


def works(path, label=None):
    assert sha256(Path(path).read_bytes()).hexdigest() == HASHES[int(label == "AB")]
    for k, g in groupby(read(path), lambda row: row[0]):
        if k != family(k) or (label and group(k) != label):
            continue
        yield k, tokens(" ".join(t for _, n, t in g))


def intervals(w):
    pairs = defaultdict(list)
    for i, p in enumerate(zip(w, w[1:])):
        pairs[p].append(i)
    best = []
    for hits in pairs.values():  # iteration order = earliest first occurrence
        if len(hits) < 5:
            continue
        bodies = [(a + 2, b) for a, b in zip(hits, hits[1:]) if b - a >= 5]
        if len(bodies) > len(best):
            best = bodies
    return best if len(best) >= 4 else []


def variant_positions(w):
    seen = {}
    for a, x, b in zip(w, w[1:], w[2:]):
        if seen.setdefault((a, b), x) != x:
            seen[a, b] = None
    return {i for i in range(1, len(w) - 1) if seen[w[i - 1], w[i + 1]] is None}


def rows(w, spans):
    variants = variant_positions(w)
    z = []
    for a, b in spans:
        total = sum(map(val, w[a:b]))
        left = val(w[a])
        s = []
        m = []
        exact = 0
        for i in range(a + 1, b - 1):
            v = val(w[i])
            delta = left - (total - left - v)
            if i in variants:
                s.append(i + 1)
            if delta % 19 == 0:
                m.append(i + 1)
            exact += delta == 0 and i in variants
            left += v
        z.append([a + 1, b, s, m, exact])
    return z


def masks(row):
    s = set()
    m = set()
    for a, b, struct, num, exact in row["bodies"]:
        s.update(struct)
        m.update(num)
    return s, m


def halves(marks, cut):
    return sorted(j for j in marks if j < cut), sorted(j for j in marks if j >= cut)


def pack(k, w, spans):
    item = dict(
        pin=k,
        length=len(w),
        language=lang(w),
        cut=spans[len(spans) // 2][0] + 1,
        bodies=rows(w, spans),
    )
    s, m = masks(item)
    a, b = halves(s & m, item["cut"])
    if min(len(a), len(b)) >= 4:
        item["read"] = a[-4:] + b[:4]
    return item


def load(out, label):
    return json.loads(
        gzip.decompress((out / ("refrain-" + label + ".json.gz")).read_bytes())
    )


def select(path, label, out):
    assert label in SETS
    out.mkdir(exist_ok=True)
    ledger = []
    skipped = Counter()
    for k, w in works(path, label):
        if any(val(x) < 0 for x in w):
            skipped["unvalued"] += 1
            continue
        spans = intervals(w)
        if not spans:
            skipped["too_few"] += 1
            continue
        ledger.append(pack(k, w, spans))
    pool = [x for x in ledger if "read" in x]
    if label in SETS[:2]:
        for rank, item in enumerate(
            sorted(pool, key=lambda r: digest("read-17/" + r["pin"]))[:12]
        ):
            item["rank"] = rank + 1
    save(ledger, out / ("refrain-" + label + ".json.gz"))
    counts = dict(
        label=label,
        skipped=skipped,
        works=len(ledger),
        eligible=len(pool),
        by_language=Counter(r["language"] for r in pool),
        chosen=[
            {k: item[k] for k in ("pin", "cut", "language", "rank", "read")}
            for item in ledger
            if "rank" in item
        ],
    )
    write(counts, out / ("refrain-" + label + "-sample.json"))
    print(label, skipped, len(ledger), len(pool), counts["by_language"])


def simulate(path, label, out):
    # Flatten the bodies for fast cumulative sums. The scalar ledger above
    # was produced separately, without the vector implementation.
    ledger = load(out, label)
    table = {r["pin"]: r for r in ledger}
    ids = []
    vocab = {}
    length = []
    weight = []
    yes = []
    all_num = []
    exact = 0
    for k, w in works(path, label):
        if k not in table:
            continue
        for a, b, s, m, e in table[k]["bodies"]:
            start = len(ids)
            ids.extend(vocab.setdefault(x, len(vocab)) for x in w[a - 1 : b])
            yes.extend(start + j - a for j in s)
            all_num.extend(start + j - a for j in m)
            length.append(b - a + 1)
            weight.append(len(s) / (b - a - 1))
            exact += e
    ids = np.asarray(ids, dtype=np.int32)
    lengths = np.asarray(length, dtype=np.int32)
    starts = np.cumsum([0] + length[:-1], dtype=np.int32)
    ends = starts + lengths - 1
    mask = np.ones(len(ids), dtype=bool)
    mask[starts] = False
    mask[ends] = False
    struct = np.zeros(len(ids), dtype=bool)
    struct[yes] = True
    expect = np.repeat(np.array(weight), lengths)
    expect[~mask] = 0
    mat = np.zeros((len(vocab), 28), dtype=np.int32)
    for x, i in vocab.items():
        for ch in x:
            mat[i, idx[ch]] += 1
    base = np.array([ab[x] for x in alpha], dtype=np.int32)
    assert np.array_equal(mat @ base, list(map(val, vocab)))

    def delta(key):
        v = ((mat @ key) % 19)[ids]
        sums = np.cumsum(v, dtype=np.int32)
        adjust = sums[ends] + (sums[starts] - v[starts])
        return (2 * sums - v - np.repeat(adjust, lengths)) % 19

    d = delta(base)
    assert np.flatnonzero((d == 0) & mask).tolist() == all_num

    def result(d):
        j = int(struct[d == 0].sum())
        e = float(expect[d == 0].sum())
        return j, e, j - e

    by = []
    for i in range(19):
        hits, e, gap = result((d - i) % 19)
        by.append(
            dict(
                remainder=i,
                numeric=int(((d == i) & mask).sum()),
                joint=hits,
                expected=e,
                excess=gap,
            )
        )
    assert sum(x["joint"] for x in by) == len(yes)
    rng = np.random.default_rng(191217)
    trials = [result(delta(rng.permutation(base))) for _ in range(999)]
    over = sum(t[2] >= by[0]["excess"] - 1e-8 for t in trials)
    stats = dict(
        label=label,
        bodies=len(length),
        interior=int(mask.sum()),
        structure=len(yes),
        exact_joint=exact,
        primary=by[0],
        other=by[1:],
        at_least=over,
        p=(1 + over) / 1000,
        quantiles=np.quantile([t[2] for t in trials], [0.025, 0.5, 0.975]).tolist(),
        trials=trials,
    )
    write(stats, out / ("refrain-" + label + "-keys.json"))
    print(label, stats["primary"], over, stats["p"])


if __name__ == "__main__":
    command, path, label, folder = sys.argv[1:]
    assert intervals(tuple("RSAXBRSAYBRSAXBRSAYBRS")) == [
        (2, 5),
        (7, 10),
        (12, 15),
        (17, 20),
    ]
    assert variant_positions(tuple("RSAXBRSAYBRS")) == {3, 8}
    {"select": select, "keys": simulate}[command](path, label, Path(folder))
