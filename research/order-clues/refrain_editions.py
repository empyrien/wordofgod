"""Same neighbors, other copies, then a background comparison."""

from collections import defaultdict, Counter
from itertools import groupby
from pathlib import Path
import gzip
import json
import sys
from refrain import works, family, read, tokens, val, write, save
from refrain_factor import keys, hits
from refrain_double import PAIR, collect
from balance_score import openiti
from official_openings import parse


def from_rows(rows):
    for k, grp in groupby(rows, lambda row: row[0]):
        yield k, tokens(" ".join(s for key, n, s in grp))


def gather(rows):
    data = defaultdict(list)
    count = 0
    for k, w in rows:
        count += 1
        for pair, (a, b, i, j) in collect(w, 3).items():
            if pair != PAIR:
                data[pair].append((k, i, j))
    return count, data


def union(*sources):
    out = defaultdict(list)
    for s in sources:
        for pair, loc in s.items():
            out[pair].extend(loc)
    return out


def summarize(data, orig):
    doubles = {
        a: v for a, v in data.items() if max(map(val, a)) == 2 * min(map(val, a))
    }
    return dict(
        distinct=len(data),
        rows=sum(map(len, data.values())),
        doublings=len(doubles),
        factor=sum(min(map(val, pair)) % 17 == 0 for pair in doubles),
        shared=[[a, v] for a, v in doubles.items() if a in orig],
        doubles=[[a, min(map(val, a)), v] for a, v in doubles.items()],
    )


def study(original, inputs, out):
    old = {
        k: w
        for k, w in works(original)
        if k.startswith("BH") and k != family("BH00154")
    }

    def pair(row):
        k, i, j = row
        return tuple(sorted((old[k][i - 1], old[k][j - 1])))

    old3 = {
        pair(row)
        for row in json.loads(
            gzip.decompress((out / "refrain-double-ledger.json.gz").read_bytes())
        )["BH3"]
    }
    old5 = {
        pair(row)
        for group in json.loads(
            gzip.decompress((out / "refrain-factor-new.json.gz").read_bytes())
        )
        for row in group
    }
    assert len(old3) == 5399 and len(old5) == 2744 and not old3 & old5
    block = old3 | old5 | {PAIR}
    manifest = {}

    def official():
        for ids, blocks in parse(inputs / "texts/brl.xhtml"):
            k = "BRL-" + ids[0]
            assert k not in manifest
            manifest[k] = ids
            yield k, tuple(w for b in blocks for w in b)

    brl_n, brl = gather(official())
    pi_n, pi = gather(
        (k, w)
        for k, w in from_rows(read(original))
        if k.startswith("BH") and k != family(k) and family(k) != family("BH00154")
    )
    fresh = {p: v for p, v in union(brl, pi).items() if p not in block}
    screens = {}
    ledgers = dict(BRL=list(brl.values()), PI=list(pi.values()))

    def record(label, d, n=None):
        stats = summarize(d, old3)
        if n is not None:
            stats["texts"] = n
        screens[label] = stats
        print(label, {k: v for k, v in stats.items() if k != "doubles"}, flush=True)

    record("BRL", brl, brl_n)
    record("PI", pi, pi_n)
    record("unseen", fresh)
    if fresh:
        freq = [
            sum(a % 17 == 0 for a in vals)
            for ids, vals in hits(list(fresh), keys(9999, 170053, True))
        ]
        assert freq[0] == screens["unseen"]["factor"]
        screens["unseen"].update(
            p=sum(n >= freq[0] for n in freq) / len(freq), control=Counter(freq[1:])
        )
        ledgers["tallies"] = freq[1:]
    books = []
    for k, w in from_rows(openiti(inputs / "comparison")):
        n, d = gather([(k, w)])
        books.append(d)
        record(k, d, n)
        ledgers[k] = list(d.values())
    assert len(books) == 10
    record("background", union(*books), len(books))
    ledgers["BRLids"] = manifest
    write(screens, out / "refrain-editions.json")
    save(ledgers, out / "refrain-editions-ledger.json.gz")


if __name__ == "__main__":
    study(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
