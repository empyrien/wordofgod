"""Measure ambiguity of numerical readings on actual alternatives and the whole verse pool."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
from sentences import WEIGHTS, save, vector
from materials import cache
from caption import spans, cleanq, verses
from addresses import code, marked
from rows import ROWS, WANTED, num, letters
from circle_text import pools

SLOTS = (0, 18, 9)
SEED = 491306
B = 99999
OTHER = "اكرمكم عند الله اتقاكم"
QUERIES = {"guide": ROWS[2], "honour": OTHER, "title": WANTED}


def select(t, cols):
    return "".join(t[i] for i in cols)


def describe(xs):
    h = Counter(xs)
    return dict(
        unique=sum(v == 1 for v in h.values()),
        groups=len(h),
        max=max(h.values()),
        ambiguous=sum(v for v in h.values() if v >= 2),
        pairs=sum(n * (n - 1) // 2 for n in h.values()),
    )


def characterize(ws):
    texts = list(map("".join, ws))
    assert all(len(s) == 19 for s in texts)
    tot = list(map(num, texts))
    sig = list(map(code, texts))
    keys = list(zip(tot, sig))
    d = dict(
        n=len(ws),
        total=describe(tot),
        positions=describe(sig),
        both=describe(keys),
        word_count=describe((k, len(w)) for k, w in zip(keys, ws)),
        spaces=describe((k, tuple(map(len, w))) for k, w in zip(keys, ws)),
    )
    d["fourth"] = {
        i + 1: describe((k, t[i]) for k, t in zip(keys, texts))
        for i in range(19)
        if i not in SLOTS
    }
    return d


def ties(found):
    rows = defaultdict(list)
    for words, loc in found.items():
        t = "".join(words)
        rows[code(t), num(t)].append((t, loc))
    return [
        dict(
            total=n,
            signature=key,
            locations=[v for _, v in records],
            wrong=[
                j + 1
                for j, chars in enumerate(zip(*(s for s, _ in records)))
                if len(set(chars)) > 1
            ],
            anagram=len({vector(item) for item, _ in records}) == 1,
        )
        for (key, n), records in rows.items()
        if len(records) >= 2
    ]


def random_keys(ws):
    texts = list(map("".join, ws))
    groups = defaultdict(list)
    for j, t in enumerate(texts):
        groups[code(t)].append(j)
    left, right = np.array(
        [pair for row in groups.values() for pair in combinations(row, 2)],
        dtype=np.int32,
    ).T
    mat = np.asarray([vector(s) for s in texts], dtype=np.float64)
    w = np.array(WEIGHTS, dtype=np.float64)
    true = mat @ w
    goal = int((true[left] == true[right]).sum())
    rng = np.random.default_rng(SEED)
    keys = rng.permuted(np.broadcast_to(w, (B, 28)), axis=1)
    obs = np.empty(B, dtype=int)
    for i in range(0, B, 128):
        nums = (mat @ keys[i : i + 128].T).astype(np.int16)
        # All possible sums are at most 19,000.
        total = np.zeros(nums.shape[1], dtype=int)
        for j in range(0, len(left), 4096):
            total += np.count_nonzero(
                nums[left[j : j + 4096]] == nums[right[j : j + 4096]], axis=0
            )
        obs[i : i + len(total)] = total
    return dict(
        goal=goal,
        comparisons=len(left),
        seed=SEED,
        n=B,
        mean=float(obs.mean()),
        histogram=sorted(Counter(obs.tolist()).items()),
        at_least=(int((obs >= goal).sum()) + 1) / (B + 1),
        at_most=(int((obs <= goal).sum()) + 1) / (B + 1),
    )


def choices(path, found):
    primary, album = pools(path)
    labels = {**primary, **album}
    unique = list(dict.fromkeys(labels.values()))
    ws = list(found)
    ts = ["".join(t) for t in ws]
    bytext = defaultdict(list)
    for j, t in enumerate(ts):
        bytext[t].append(j)
    positions = [cols for k in range(4) for cols in combinations(SLOTS, k)]

    def minimal(t, items, number):
        def fit(t, u):
            return not number or num(t) == num(u)

        other = [u for u in items if u != t and fit(t, u)]
        good = [
            s for s in positions if not any(select(u, s) == select(t, s) for u in other)
        ]
        return dict(
            rivals=sum(code(u) == code(t) for u in other),
            shortest=[[j + 1 for j in c] for c in good if len(c) == len(good[0])],
        )

    def test(t):
        js = bytext[t]
        return dict(
            sum=num(t),
            letters=code(t),
            verse=any(x[-1] for j in js for x in found[ws[j]]),
            q_source=[found[ws[j]] for j in js],
            resolution={
                pool: {
                    k: minimal(t, items, n)
                    for k, n in [("slots", False), ("both", True)]
                }
                for pool, items in [("choice", unique), ("quran", ts)]
            },
        )

    results = {k: test(t) for k, t in labels.items()}
    # Compare every subset on each item, using unique nineteen-letter strings as candidate labels.
    # In the Qur'an control, count only candidates present there. Preserve alternative word breaks.
    sets = {
        "primary": list(dict.fromkeys(primary.values())),
        "plates": list(dict.fromkeys(album.values())),
        "both": unique,
    }
    all_chars = sorted({c for s in ts + unique for c in s})
    chars = {c: i for i, c in enumerate(all_chars)}
    base = len(chars)

    def array(strings):
        return np.array([[chars[c] for c in s] for s in strings], np.int32)

    def numeric(t, c):
        i, j, k = c
        return (t[:, i] * base + t[:, j]) * base + t[:, k]

    trials = {}
    cols = list(combinations(range(19), 3))
    actual = cols.index(tuple(sorted(SLOTS)))
    # Group by identical abjad value once when that clue is provided.
    for label, tests in sets.items():
        trials[label] = {}
        for against, y in [("choice", tests), ("quran", ts)]:
            elig = [s for s in tests if s in y]
            x = array(elig)
            q = array(y)
            test_sums = np.array([num(s) for s in elig], dtype=int)
            sums = np.array([num(s) for s in y], dtype=int)
            allowed = np.isin(sums, test_sums)
            against_q = q[allowed]
            match = test_sums[:, None] == sums[allowed]
            raw = []
            with_sum = []
            for c in cols:
                ix = numeric(x, c)
                ycode = numeric(q, c)
                ct = np.bincount(ycode, minlength=base**3)
                raw.append(int((ct[ix] == 1).sum()))
                ct = np.sum((ix[:, None] == numeric(against_q, c)) & match, axis=1)
                with_sum.append(int((ct == 1).sum()))

            def measure(rows):
                return dict(
                    chosen=rows[actual],
                    best=max(rows),
                    histogram=sorted(Counter(rows).items()),
                    at_least=sum(v >= rows[actual] for v in rows),
                    denominator=len(cols),
                )

            trials[label][against] = dict(
                n=len(elig), slots=measure(raw), both=measure(with_sum)
            )
    return dict(examples=results, all_triples=trials)


def concordance(source, related, quran):
    verse = next(cleanq(t).split() for a, b, t in verses(quran) if (a, b) == (49, 13))
    assert " ".join(verse[13:17]) == OTHER
    assert num(OTHER) == num(WANTED) == num(ROWS[2]) == 1073
    assert code(letters(OTHER)) == code(letters(ROWS[2]))
    terms = {
        "protection": ["حفظ", "حافظ"],
        "guidance": ["هداي", "هدي", "هدا"],
        "inscription": ["دائر", "داير", "لوح", "حرف", "حروف", "طلسم", "هيكل"],
        "nineteen": ["تسعةعشر", "تسععشر", "نوزده"],
        "equality": ["يساوي", "مساو", "يعادل", "برابر", "مطابق"],
    }

    def inspect(rows):
        matches = defaultdict(list)
        for k, n, t in rows:
            body = letters(t)
            for tag, w in QUERIES.items():
                s = letters(w)
                if s not in body:
                    continue
                ws = t.split()
                bounds = {0: 0}
                off = 0
                for j, x in enumerate(ws, 1):
                    off += len(x)
                    bounds[off] = j
                i = 0
                while (i := body.find(s, i)) != -1:
                    z = i + len(s)
                    p = i
                    i += 1
                    if z not in bounds:
                        continue
                    prefix = ""
                    if p not in bounds:
                        if p - 1 in bounds and body[p - 1] in "وف":
                            prefix = body[p - 1]
                            p -= 1
                        else:
                            continue
                    start, stop = bounds[p], bounds[z]
                    m = dict(
                        id=k,
                        paragraph=n,
                        first=start + 1,
                        last=stop,
                        attached=prefix,
                        words=ws[start:stop] == w.split(),
                        terms=[
                            term
                            for term, v in terms.items()
                            if any(u in body for u in v)
                        ],
                    )
                    if tag == "honour":
                        m.update(
                            before=bool(
                                start > 0
                                and ws[start - 1].removeprefix("و").removeprefix("ف")
                                == verse[12]
                            ),
                            after=bool(stop < len(ws) and ws[stop] == verse[17]),
                            continues=bool(ws[stop : stop + 4] == verse[17:21]),
                        )
                    matches[tag].append(m)
        return matches

    return dict(
        primary=inspect(cache(source)), comparison=inspect(cache(related, True))
    )


def main(source, related, quran, out):
    found = spans(quran, False)
    allws = list(found)
    full = [w for w, v in found.items() if any(o[-1] for o in v)]
    wh = marked(quran)
    alternatives = {"written": found, "marked": wh}
    result = dict(
        dimensions={
            k: characterize(rows)
            for k, rows in [("all", allws), ("verses", full), ("marked", list(wh))]
        },
        collisions={k: ties(v) for k, v in alternatives.items()},
        choices=choices(source, found),
        uses=concordance(source, related, quran),
        permutations=random_keys(allws),
    )
    assert (
        result["dimensions"]["all"]["both"]["pairs"] == result["permutations"]["goal"]
    )
    save(out / "ambiguity.json", result)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
