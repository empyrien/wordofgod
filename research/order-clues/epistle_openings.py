"""Does one opening predict the next name? See letters-opening-plan.md.
The 20 identifier list follows the series numbers, never filename order.
"""

from collections import Counter, defaultdict
from itertools import permutations
from math import comb, factorial
import sys
import numpy as np

from number_lookup import write
from openings import B, CUES, COMMON, extract, choose, SEED, TRIALS
from verbs import rows

ORDER = [
    "BB00447",
    "BB00472",
    "BB00459",
    "BB00440",
    "BB00448",
    "BB00469",
    "BB00420",
    "BB00442",
    "BB00437",
    "BB00474",
    "BB00446",
    "BB00392",
    "BB00466",
    "BB00396",
    "BB00480",
    "BB00339",
    "BB00433",
    "BB00443",
    "BB00285",
    "BB00426",
]
DISCOVERY = (3, 14, 18)


def letters(paths):
    docs = defaultdict(list)
    for _, k, n, w in rows(*paths):
        if k in ORDER:
            docs[k].append((n, w))
    result = {}
    for i, k in enumerate(ORDER, 1):
        found = []
        prefix = 0
        for index, (n, w) in enumerate(docs[k]):
            for j in range(len(w)):
                if w[j : j + 2] == B and prefix + j < 80:
                    found.append((index, n, j, prefix + j))
            prefix += len(w)
        assert found
        ix, n, j, pos = found[0]
        opening = docs[k][ix][1][j:]
        assert len(opening) >= 4
        body = tuple(t for _, w in docs[k][ix + 1 :] for t in w)
        a, b = opening[2:4]
        following = 0
        for v in opening[4:]:
            if not v.startswith("ال"):
                break
            following += 1
        total = 7 + len(a) + len(b)
        result[i] = dict(
            id=k,
            at=[n, j + 1],
            position=pos + 1,
            words=opening,
            pair=(a, b),
            pair_lengths=(len(a), len(b)),
            total=total,
            delta=total - 19,
            through_paragraph=len("".join(opening)),
            further_articles=following,
            body_length=len(body),
            known=i in DISCOVERY,
            body=body,
        )
    return result


def dist(pairs, equal=False, verbose=True):
    # Matching cells for sum and equality form disjoint rectangles.
    # The rook polynomial of their union is the product of their polynomials.
    # For each k, place k non-attacking rooks and permute the rest.
    # Binomial inversion recovers the count with exactly j successes.
    u = [len(a) for a, b in pairs]
    v = [len(b) for a, b in pairs]
    n = len(u)
    rv = Counter(v)

    def need(x):
        return x if equal else 12 - x

    def hits(seq):
        return sum(need(a) == b for a, b in zip(u, seq))

    obs = hits(v)
    coef = [1]
    for x, r in sorted(Counter(u).items()):
        b = rv[need(x)]
        if not b:
            continue
        z = [comb(r, t) * comb(b, t) * factorial(t) for t in range(min(r, b) + 1)]
        tmp = [0] * (len(coef) + len(z) - 1)
        for s, c in enumerate(z):
            for j, d in enumerate(coef):
                tmp[s + j] += c * d
        coef = tmp
    pick = [c * factorial(n - j) for j, c in enumerate(coef)]
    freq = {
        j: sum((-1) ** (k - j) * comb(k, j) * pick[k] for k in range(j, len(coef)))
        for j in range(len(coef))
    }
    total = factorial(n)
    assert min(freq.values()) >= 0 and sum(freq.values()) == total and freq[obs] > 0
    if n <= 8:
        assert Counter(hits(t) for t in permutations(v)) == Counter(
            {k: x for k, x in freq.items() if x}
        )
    if n:
        assert sum(k * c for k, c in freq.items()) * n == sum(rv[need(x)] for x in u) * total
    exceed = sum(c for k, c in freq.items() if k >= obs)
    shifts = [hits(v[j:] + v[:j]) for j in range(n)]
    out = dict(
        n=n,
        observed=obs,
        mean=round(sum(k * c for k, c in freq.items()) / total, 8),
        upper=exceed / total,
        at_least_by_shift=sum(t >= obs for t in shifts),
        best=max(shifts, default=0),
    )
    if verbose:
        out.update(
            distribution={j: c for j, c in freq.items() if c},
            hits_by_shift=shifts,
            numerator=exceed,
            denominator=total,
        )
    return out


def survey(data):
    per = defaultdict(list)
    for rec in data["BB", "bism"]:
        if rec[3] in ("first", "later") and rec[4]:
            per[rec[0]].append(rec[6])
    groups = Counter(len(set(z)) for z in per.values())
    top = {}
    for k, z in sorted(per.items()):
        if len(set(z)) < 6:
            continue
        row = {}
        for name, vals in [
            ("all", z),
            ("different_words", [p for p in z if p[0] != p[1]]),
            ("distinct", list(dict.fromkeys(z))),
            ("uncommon", [p for p in z if p not in COMMON]),
        ]:
            row[name] = dict(complement=dist(vals, False, False), equal=dist(vals, True, False))
        top[k] = row
    return dict(eligible=len(per), histogram=dict(sorted(groups.items())), comparison=top)


def guesses(targets, training, omit):
    overall = defaultdict(Counter)
    by = defaultdict(lambda: defaultdict(Counter))
    for k, (a, b) in training:
        overall[k][b] += 1
        by[k][a][b] += 1
    records = []
    points = defaultdict(Counter)
    for i, d in targets.items():
        a, b = d["pair"]
        local = Counter()
        pool = Counter()
        for k, t in overall.items():
            if k == d["id"]:
                continue
            local.update(by[k][a])
            pool.update(t)
        if omit:
            pool[b] -= local[b]
            local[b] = 0
        score = {
            m: choose(a, local, pool, v)
            for m, v in [("word", None), ("total", 12 - len(a)), ("equal", len(a))]
        }
        layers = ["all", "early" if i <= 18 else "extra"]
        if i in DISCOVERY:
            layers.append("initial_examples")
        if i <= 18 and i not in DISCOVERY:
            layers.append("unseen_pairs")
        if i <= 18 and score["word"] != score["total"]:
            layers.append("disagree")
        if i <= 18 and all(score.values()):
            layers.append("all_called")
        for layer in layers:
            pts = points[layer]
            pts["n"] += 1
            for m, c in score.items():
                pts[m + ".called"] += int(c is not None)
                pts[m + ".correct"] += int(c == b)
        records.append(dict(i=i, pair=[a, b], forecast=score))
    return dict(points=points, records=records)


def evidence(words, pair, mode):
    a, b = pair

    def has(t, u):
        return t == u or mode != "literal" and t == "و" + u

    if mode in ("literal", "waw"):
        x, y = [any(has(t, name) for t in words) for name in pair]
        z = any(has(t, a) and has(w, b) for t, w in zip(words, words[1:]))
    elif mode == "allah":
        first = [v for t, v in zip(words, words[1:]) if has(t, "الله")]
        x, y = [u in first for u in pair]
        z = any(
            has(t, "الله") and w == a and r == b for t, w, r in zip(words, words[1:], words[2:])
        )
    else:
        cue = CUES[mode]
        tails = [
            words[i + len(cue) : i + len(cue) + 2]
            for i, t in enumerate(words)
            if has(t, cue[0]) and words[i + 1 : i + len(cue)] == cue[1:]
        ]
        x, y = [any(u in g for g in tails) for u in pair]
        z = pair in tails
    return int(x), int(y), int(x) + int(y), int(x and y), int(z)


def matches(docs, indices):
    n = len(indices)
    ids = np.arange(n)
    rng = np.random.default_rng(SEED)
    perms = rng.permuted(np.broadcast_to(ids, (TRIALS, n)), axis=1)
    result = {}
    for slice_, cut in [
        ("body", slice(None)),
        ("front30", slice(30)),
        ("end30", slice(-30, None)),
    ]:
        for mode in ("literal", "waw", "allah", "huwa", "huwa_allah", "innaka", "innahu"):
            q = np.array(
                [
                    [evidence(docs[i]["body"][cut], docs[j]["pair"], mode) for j in indices]
                    for i in indices
                ],
                dtype=np.int16,
            )
            out = {}
            for col, m in enumerate(("first", "second", "terms", "both", "ordered")):
                mat = q[:, :, col]
                observed = int(np.trace(mat))
                if not mat.any():
                    continue
                turns = [int(mat[ids, (ids + k) % n].sum()) for k in range(n)]
                value = mat[ids, perms].sum(1)
                h = int((value >= observed).sum())
                out[m] = dict(
                    hits=observed,
                    where=[i for i, x in zip(indices, mat.diagonal()) if x],
                    mean=float(mat.sum()) / n,
                    shifts=turns,
                    ge=h,
                    draws=TRIALS,
                    upper=(h + 1) / (TRIALS + 1),
                )
            result[slice_ + "." + mode] = out
    return result


def main(paths):
    docs = letters(paths)
    pairs = {i: d["pair"] for i, d in docs.items()}
    data, counts, _ = extract(paths)
    other = [(r[0], r[6]) for r in data["BB", "bism"] if r[0] not in ORDER]
    series = [(d["id"], d["pair"]) for d in docs.values()]
    vars = {}
    subsets = {
        "first18": list(range(1, 19)),
        "reserve": [i for i in range(1, 19) if i not in DISCOVERY],
        "common_removed": [i for i in range(1, 19) if pairs[i] not in COMMON],
        "first19": list(range(1, 20)),
        "all": list(docs),
        "four_word_only": [i for i in range(1, 19) if len(docs[i]["words"]) == 4],
        "two_titles": [i for i in range(1, 19) if i not in (7, 12)],
        "reserve_two_titles": [i for i in range(1, 19) if i not in (7, 12, *DISCOVERY)],
    }
    for title, idx in subsets.items():
        v = [
            (
                pairs[i][0],
                "".join(docs[i]["words"][3:]) if title.endswith("two_titles") else pairs[i][1],
            )
            for i in idx
        ]
        vars[title] = dict(indices=idx, complement=dist(v), equal=dist(v, True))
    study = survey(data)
    study["without_eligible"] = counts["BB"]["works"] - study["eligible"]
    first = [t for t in data["BB", "bism"] if t[0] not in ORDER and t[3] != "inside" and t[4]]
    return dict(
        openings={i: {k: v for k, v in d.items() if k != "body"} for i, d in docs.items()},
        comparisons=vars,
        other_works=study,
        predictions={
            m + (".omit_pair" if omit else ""): guesses(docs, train, omit)
            for m, train in [
                ("series18", series[:18]),
                ("series20", series),
                ("elsewhere", other),
                ("elsewhere_clean", [(r[0], r[6]) for r in first]),
            ]
            for omit in (False, True)
        },
        body={m: matches(docs, subsets[m]) for m in ("first18", "reserve", "first19", "all")},
    )


if __name__ == "__main__":
    write(main(sys.argv[1:4]), sys.argv[4])
