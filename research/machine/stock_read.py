"""Seven successive share distances, with same-text and order controls."""

import hashlib
import json
import random
import sys
from itertools import accumulate, permutations
from pathlib import Path

from scope import HERE
from switches import HASHES, family, read
from read_streams import Pairs, lang


BOOK = {"BB00020": 196, "BH00001": 21}
TAIL = "القاف و الفاء".split()
SCALE = json.loads((HERE / "scope-checks.json").read_text())["scale"]
STEPS = tuple(SCALE["BB00020"]["targets"])
assert (
    STEPS == tuple(SCALE["BH00001"]["targets"]) == (540, 480, 420, 360, 300, 240, 180)
)
PERMS = list(permutations(range(7)))
BLOCK = sum(STEPS)


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def targets(cache):
    assert hashlib.sha256(cache.read_bytes()).hexdigest() == HASHES[0]
    books = {k: [] for k in BOOK}
    for k, n, t in read(cache):
        if k in BOOK:
            books[k].extend((n, i, u) for i, u in enumerate(t.split(), 1))
    out = {}
    for k, chap in BOOK.items():
        a = books[k]
        j = max(
            i + 2
            for i, x in enumerate(a)
            if x[0] == chap and [p[2] for p in a[i : i + 3]] == TAIL
        )
        out[k] = (j, a)
    return out


def units(books):
    rows = {}
    for k, (start, a) in books.items():
        for cycle in range((len(a) - start - 1) // BLOCK):
            x = start + cycle * BLOCK
            idx = [x + n for n in accumulate(STEPS)]
            alt = [i + 1 for i in idx]
            assert alt[-1] < len(a)
            for kind, loc in dict(
                original=idx,
                permuted=[idx[i - 1] for i in (3, 1, 4, 2, 7, 5, 6)],
                near=alt,
                intact=list(range(idx[0], idx[0] + 7)),
            ).items():
                rows[k + "-" + str(cycle + 1) + "-" + kind] = dict(
                    start=[start + 1, *a[start]],
                    positions=[[i + 1, *a[i]] for i in loc],
                )
    assert len(rows) == 16
    return rows


def pack(rows, out):
    keys = {}
    for reader in ("east", "west"):
        rng = random.Random("seven-shares-5-" + reader)
        labels = list(rows)
        rng.shuffle(labels)
        tag = [f"{reader[0].upper()}{i:02}" for i in range(1, len(labels) + 1)]
        keys[reader] = dict(zip(tag, labels))
        (out / (reader + ".txt")).write_text(
            "".join(
                t + " " + " ".join(x[-1] for x in rows[item]["positions"]) + "\n"
                for t, item in keys[reader].items()
            )
        )
    dump(out / "stock-key.json", keys)
    dump(out / "stock-spans.json", rows)


def train(cache):
    model = Pairs()
    seen = set()
    for k, n, t in read(cache):
        if k != family(k) or k in BOOK:
            continue
        w = t.split()
        if len(w) < 12 or lang(w) != "ar":
            continue
        sha = hashlib.sha256(t.encode()).digest()
        if sha in seen:
            continue
        seen.add(sha)
        model.add(w)
    return model, len(seen)


def holm(p):
    r = {}
    best = 0
    for i, k in enumerate(sorted(p, key=p.get)):
        best = max(best, min(1, p[k] * (len(p) - i)))
        r[k] = best
    return r


def score(books, model):
    p = {}
    results = {}
    for k, (j, a) in books.items():

        def total(ws):
            return sum(model.weight(x, y) for x, y in zip(ws, ws[1:]))

        for n in range((len(a) - j - 1) // BLOCK):
            x = j + n * BLOCK
            assert x + BLOCK + 59 < len(a)

            def walked(steps, offset=0):
                return [a[x + offset + t][2] for t in accumulate(steps)]

            words = walked(STEPS)
            real = total(words)
            key = k + "-" + str(n + 1)

            def rank(tag, scores):
                assert scores[0] == real
                g = sum(t >= real for t in scores)
                if n == 0:
                    p[key + "-" + tag] = g / len(scores)
                return [g, len(scores), sum(t == real for t in scores)]

            results[key] = dict(
                score=real,
                distances=rank(
                    "distances",
                    [total(walked([STEPS[i] for i in order])) for order in PERMS],
                ),
                word_order=rank(
                    "word_order", [total([words[i] for i in order]) for order in PERMS]
                ),
                start=rank("start", [total(walked(STEPS, i)) for i in range(60)]),
            )
    return dict(cycles=results, fractions=p, adjusted=holm(p))


if __name__ == "__main__":
    cache, out = map(Path, sys.argv[1:3])
    books = targets(cache)
    pack(units(books), out)
    print("Packed four sets of seven and controls.", flush=True)
    model, n = train(cache)
    d = score(books, model)
    dump(out / "stock-scores.json", dict(paragraphs=n, transitions=model.total, **d))
    print("Scored every specified comparison.")
