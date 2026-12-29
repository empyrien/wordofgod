"""Plant one series of letters in two unrelated texts, in independently chosen words."""

from array import array
from collections import defaultdict
import json
from pathlib import Path
import random
import sys

import scan

LENGTHS = (10, 12, 16, 20, 25)
TRIALS = 200


def main(collection, name, dest):
    texts = scan.prepare(collection)
    fam = scan.Family(texts, name)
    weight = fam.weight(fam.a)
    size, kinds = scan.SEED[name]
    rng = random.Random(f"same letters {name}")
    pool = defaultdict(list)
    for a, b in zip(fam.a, fam.b):
        pool[a].append(b)
    source = [[c for _, _, w in flat for c in w] for _, flat, _ in texts if len(flat) > 60]
    streams = range(len(fam.meta))
    size_of = [fam.start[s + 1] - fam.start[s] for s in streams]
    out = {}
    for length in LENGTHS:
        eligible = [s for s in streams if size_of[s] >= length]
        scores = []
        while len(scores) < TRIALS:
            s, t = rng.sample(eligible, 2)
            if fam.meta[s][0] == fam.meta[t][0]:
                continue
            letters = rng.choice(source)
            k = rng.randrange(len(letters) - length)
            message = letters[k:k + length]
            if any(c not in pool for c in message):
                continue
            x, y, ids, starts = array("b"), array("b"), array("i"), []
            for n, st in enumerate((s, t)):
                lo, hi = fam.start[st], fam.start[st + 1]
                xs, ys = list(fam.a[lo:hi]), list(fam.b[lo:hi])
                at = rng.randrange(len(xs) - length + 1)
                for m, c in enumerate(message):
                    xs[at + m], ys[at + m] = c, rng.choice(pool[c])
                starts.append(len(x))
                x.extend(xs), y.extend(ys), ids.extend([n] * len(xs))
            starts.append(len(x))
            best = 0.0
            for p, q in scan.seeds(x, y, ids, size, kinds):
                if ids[p] == ids[q]:
                    continue
                back = min(p, q - starts[1])
                i, j = p - back, q - back
                n = min(starts[1] - i, starts[2] - j)
                score, _, _, distinct = scan.segment(x, y, weight, i, j, n)
                if distinct >= scan.DISTINCT:
                    best = max(best, score)
            scores.append(round(best, 3))
        out[length] = dict(eligible_streams=len(eligible), scores=scores)
        print(name, length, "found", sum(v >= 8 for v in scores), "of", TRIALS,
              "median", sorted(scores)[TRIALS // 2], flush=True)
    (Path(dest) / f"power-{name}.json").write_text(json.dumps(out) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:4])
