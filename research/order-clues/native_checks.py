"""The isolated native near matches in wider context and under other readings."""

from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import json, sys
from stage import read
from positions import val
from circle_text import conjunctions
from native_calls import SPELLINGS, SECOND, FIRST, FILL, run as generate
from number_lookup import write
import numpy as np

LOCK = "48551fe5fa24c27c8dd51017321fa7bad68ee0cccf46e43ab8d997ae00a1e2fe"
START = [FIRST, "علي", "كل", FILL]
END = [SECOND, "علي", "كل", "شيء"]


def analyze_grammar(cache, lock):
    raw = Path(lock).read_bytes()
    assert sha256(raw).hexdigest() == LOCK
    frozen = json.loads(raw)
    assert frozen == generate(cache)
    predictions = {s: {x: ans for x, n, ans in frozen["bh"][s]["forecasts"]} for s in SPELLINGS}
    starts = Counter()
    full = defaultdict(Counter)
    phrases = []
    parallels = []
    first = []
    occurrences = Counter()
    pair_only = Counter()
    for k, n, t in read(cache):
        w = conjunctions(t).split()
        a = k[:2]
        if k == "BH11071":
            if n == 2:
                assert w[34:42] == START + END
            continue
        for j in range(len(w) - 3):
            x = w[j]
            y = x[1:] if x.startswith("وال") else x
            if w[j + 1 : j + 4] == START[1:] and y == FIRST:
                first.append([k, n, j + 1, w[j + 4 : j + 8]])
            if a == "BH" and j + 1 < len(w) and y == FIRST and w[j + 1] in (SECOND, SECOND[1:]):
                pair_only[w[j + 1]] += 1
            if w[j + 1 : j + 3] != START[1:3]:
                continue
            z = w[j + 3]
            if y.startswith("ال") and len(y) > 2 and val(y) > 0 and a == "BH":
                starts[y] += 1
                full[z][y] += 1
                if z == FILL or z in SPELLINGS:
                    phrases.append([k, n, j + 1, x, z])
            if j + 7 >= len(w) or w[j + 5 : j + 7] != END[1:3]:
                continue
            if z != FILL and z not in SPELLINGS:
                continue
            if w[j + 7] not in SPELLINGS and w[j + 7] != FILL:
                continue
            if z == FILL and w[j + 7] in SPELLINGS:
                tag = "target"
                possible = predictions[w[j + 7]].get(x, [])
                occurrences["scorable"] += len(possible) == 1
                occurrences["right"] += possible == [w[j + 4]]
            else:
                tag = "other"
            parallels.append([k, n, j + 1, x, z, w[j + 4], w[j + 7], tag])
            occurrences[a + "_" + tag] += 1
    return dict(
        forms=starts,
        cases={s: full[s] for s in SPELLINGS + [FILL, "شاهد", "صغير"]},
        nearby=phrases,
        exact_start=first,
        parallel=parallels,
        stats=occurrences,
        without_intervening=pair_only,
    )


def sequence(cache):
    t = next(s for k, n, s in read(cache) if (k, n) == ("BB00005", 534))
    w = conjunctions(t).split()
    a = [w[i] for i in range(23, len(w) - 1, 4)]
    assert len(a) == 22 and all(w[i] == w[i + 1] for i in range(23, len(w) - 1, 4))
    assert a[14:17] == ["ملاكيه", "قرابيه", "علائيه"]
    # Ocean of Lights PDF p.126, checked against scanned pp.156-157. Use the same h-value
    # as the primary for final ta marbuta. Keep the distinct spellings in the inputs.
    full = a[:11] + ["جذابيه", "علاميه", "قداريه"] + a[11:]
    variant = [s[:-1] + "ة" for s in full]
    out = {}
    for kind, terms in [("inventory", a), ("extended", variant)]:
        letter_values = np.array([val(u) for u in terms])
        vals = letter_values.tolist()
        ii = [
            (i + 1, j + 1) for i, b in enumerate(vals) for j, c in enumerate(vals) if c == 3 * b
        ]
        hits = [(i, j) for i, j in ii if i + 1 == j]
        draws = np.random.default_rng(106318).permuted(np.tile(letter_values, (99999, 1)), axis=1)
        any_triple = (draws[:, 1:] == 3 * draws[:, :-1]).any(axis=1)
        out[kind] = dict(
            n=len(terms),
            values=vals,
            triple_any_order=ii,
            triple_adjacent=hits,
            expected=len(ii) / len(terms),
            random_at_least_one=int(any_triple.sum()),
        )
    return dict(
        called=[954, 530],
        next=w[87],
        value=val(w[87]),
        previous=val(w[75]),
        seed=106318,
        trials=99999,
        cases=out,
    )


if __name__ == "__main__":
    write(
        dict(lock=LOCK, titles=analyze_grammar(*sys.argv[1:3]), series=sequence(sys.argv[1])),
        sys.argv[3],
    )
