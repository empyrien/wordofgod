"""Proportional layouts, seams and fixed reading rules for the three numbered Tablets."""

import sys
from hashlib import sha256
from pathlib import Path
from collections import Counter
from itertools import combinations, permutations
from xml.etree.ElementTree import parse
import numpy as np
from materials import cache, save, split_tokens, holm, val
from stage import normalize
from volumes import BAGS, V, mark, TO
from volume_test import metric
from refrain_factor import keys
from interior import train
from language import packet
from random import Random

SHA = "9b3d17b2647e96b765ec8ddff158ab6c719ef1557e8e7b4ef4f78b35892eea3b"
NAMES = ("اشراق", "طراز", "تجلي")
PINS = ("BH00053", "BH00308", "BH00668")
STARTS = {
    "BRL": (
        [688, 690, 692, 694, 696, 698, 700, 702, 708],
        [238, 242, 248, 256, 264, 270],
        [327, 331, 335, 337],
    ),
    "PI": (
        [54, 56, 58, 60, 62, 64, 66, 68, 72],
        [8, 10, 13, 17, 21, 24],
        [10, 12, 14, 15],
    ),
}
ENDS = {
    "BRL": ((710, 740), (272, 298), (349, 351)),
    "PI": ((74, 89), (26, 39), (20, 21)),
}
BOOKS = "ITJ"
ROWS = [list(range(9)), list(range(9, 15)), list(range(15, 19))]
LABELS = [b + str(i + 1) for b, r in zip(BOOKS, ROWS) for i in range(len(r))]
ORDERS = {
    "".join(BOOKS[i] for i in order): sum([ROWS[i] for i in order], [])
    for order in permutations(range(3))
}
NORM = ["exact", "extra", "cosine", "triple_dice"]


def texts(src, brl):
    assert sha256(Path(brl).read_bytes()).hexdigest() == SHA
    pi = {(k, i): (i, split_tokens(t)) for k, i, t in cache(src) if k in PINS}
    official = {}
    for i, e in enumerate(parse(brl).iter()):
        if e.tag.endswith("}p"):
            loc = next((x.get("id") for x in e.iter() if x.get("id")), None)
            official[i] = (loc, split_tokens(normalize("".join(e.itertext()))))
    for edition, starts in STARTS.items():
        for long in (0, 1):
            paras = {}
            body = []
            for k, pin in enumerate(PINS):
                d = (
                    official
                    if edition == "BRL"
                    else {i: z for (h, i), z in pi.items() if h == pin}
                )
                stop = ENDS[edition][k][long] + 1
                for a, b in zip(starts[k], starts[k][1:] + [stop]):
                    words = []
                    for p in sorted(i for i in d if a <= i < b):
                        loc, tokens = d[p]
                        assert loc
                        row = [
                            [pin, loc, j, left, right, w]
                            for j, (w, left, right) in enumerate(tokens, 1)
                        ]
                        words += row
                        paras[pin, loc] = row
                    assert words[0][-1] == NAMES[k], (pin, words[:2])
                    body.append(words[2:])
            yield edition + ("-long" if long else ""), body, paras


def titlepos(ws):
    d = {}
    for i, w in enumerate(ws):
        if t := mark(w):
            d.setdefault(t, []).append((i + 0.5) / len(ws))
    return d


def metrics(body):
    word = [[x[-1] for x in row] for row in body]
    names = [titlepos(w) for w in word]
    tf = [Counter(w) for w in word]
    df = Counter(k for row in tf for k in row)
    terms = sorted(df)
    X = np.array([[t[k] * np.log(20 / (1 + df[k])) for k in terms] for t in tf])
    X /= np.maximum(1e-14, np.linalg.norm(X, axis=1))[:, None]
    tri = [set(zip(r, r[1:], r[2:])) for r in word]
    abc = keys(9999, 964019, True) @ BAGS.T
    assert np.array_equal(abc[0], V)
    out = np.zeros((4, 19, 19))
    adv = np.zeros((19, 19))
    out[2] = X @ X.T
    gain = np.zeros(len(abc))
    details = []
    for a, b in combinations(ROWS, 2):
        mix = Counter(zip(np.repeat(a, 36 // len(a)), np.repeat(b, 36 // len(b))))
        for i in a:
            for j in b:
                u, v = names[i], names[j]
                ab = u.keys() & v.keys()
                denom = max(1, len(u) + len(v))
                out[0, i, j] = out[0, j, i] = 2 * len(ab) / denom
                out[3, i, j] = out[3, j, i] = (
                    2 * len(tri[i] & tri[j]) / max(1, len(tri[i]) + len(tri[j]))
                )
                diff = sum(u[t][0] + u[t][-1] - v[t][0] - v[t][-1] for t in sorted(ab))
                adv[i, j], adv[j, i] = diff, -diff
                # Count min(nL,nR) over values left after exact one-to-one matches.
                left = sorted(u.keys() - ab)
                right = sorted(v.keys() - ab)
                counts = np.zeros(len(abc))
                if left and right:
                    L = abc[:, [TO[t] for t in left]]
                    R = abc[:, [TO[t] for t in right]]
                    for m in range(len(left)):
                        counts += (L[:, : m + 1] == L[:, m, None]).sum(1) <= (
                            R == L[:, m, None]
                        ).sum(1)
                eq = Counter(map(val, left)) & Counter(map(val, right))
                assert sum(eq.values()) == counts[0]
                gain += (
                    (mix[i, j] / 36 - 1 / (len(a) * len(b))) * 2 * counts / (3 * denom)
                )
                out[1, i, j] = out[1, j, i] = 2 * counts[0] / denom
                details.append(
                    dict(
                        pair=[LABELS[i], LABELS[j]],
                        cells=mix[i, j],
                        measures=out[:, i, j].tolist(),
                        shared=sorted(ab),
                        added=sorted(eq.elements()),
                        advantage=diff,
                        triples=len(tri[i] & tri[j]),
                    )
                )
    return word, names, out, adv, gain, details


def shuffle(n, rng, ends=False):
    ids = np.tile(np.arange(19), (n + 1, 1))
    for row in ROWS:
        cols = row[1:-1] if ends else row
        ids[1:, cols] = rng.permuted(ids[1:, cols], axis=1)
    return ids


def aligned(matrix, ids):
    out = np.zeros((4, len(ids)))
    for a, b in combinations(ROWS, 2):
        pairs = Counter(zip(np.repeat(a, 36 // len(a)), np.repeat(b, 36 // len(b))))
        for (i, j), width in pairs.items():
            out += width * matrix[:, ids[:, i], ids[:, j]] / 108
    return out


def compare(body):
    words, names, mat, adv, gain, details = metrics(body)
    result = dict(
        lengths=list(map(len, body)), titles=[sorted(t) for t in names], pairs=details
    )
    rng = np.random.default_rng(190964)
    for end in (False, True):
        sims = aligned(mat, shuffle(99999, rng, end))
        result["fixed" if end else "free"] = {k: metric(v) for k, v in zip(NORM, sims)}
    result["alphabet"] = metric(gain)
    assert np.isclose(
        gain[0],
        sum(
            (
                t["cells"] / 36
                - 1
                / (
                    len(ROWS[BOOKS.index(t["pair"][0][0])])
                    * len(ROWS[BOOKS.index(t["pair"][1][0])])
                )
            )
            * t["measures"][1]
            / 3
            for t in details
        ),
    )
    result["holm"] = holm(
        {k: result["free"][k]["p"] for k in NORM[:3]}
        | {"alphabet": result["alphabet"]["p"]}
    )
    rev = np.tile(np.arange(19), (3, 1))
    for k, row in enumerate(ROWS):
        rev[k, row] = row[::-1]
    result["reverse"] = dict(zip(BOOKS, aligned(mat, rev).T.tolist()))
    result["joins"] = {}
    for order, ids in ORDERS.items():
        edges = [(i, j) for i, j in zip(ids, ids[1:]) if LABELS[i][0] != LABELS[j][0]]
        result["joins"][order] = [
            dict(
                edge=[LABELS[i], LABELS[j]],
                measures=mat[:, i, j].tolist(),
                advantage=float(adv[i, j]),
            )
            for i, j in edges
        ]
    return result


def readings(body):
    rules = {k: [] for k in ["first", "last", "before", "after", "figure", "ordinal"]}
    for i, row in enumerate(body):
        hits = [j for j, x in enumerate(row) if mark(x[-1])]

        def near(j, k):
            return (
                row[j + k]
                if 0 <= j + k < len(row) and row[j][1] == row[j + k][1]
                else None
            )

        for key, x in zip(
            rules,
            [
                row[0],
                row[-1],
                near(hits[0], -1) if hits else None,
                near(hits[-1], 1) if hits else None,
                row[28 * (i + 1) - 1] if 28 * (i + 1) <= len(row) else None,
                row[int(LABELS[i][1:]) - 1],
            ],
        ):
            rules[key].append(x)
    return rules


def crossed(ids):
    return [
        j for j in range(len(ids) - 5) if LABELS[ids[j]][0] != LABELS[ids[j + 5]][0]
    ]


def scored(models, rules):
    # Summing integer microbits avoids moving a tie by rounding.
    labels = list(models)
    ordertest = {o: {} for o in ORDERS}
    ids = shuffle(9999, np.random.default_rng(964007))
    best = np.full(len(ids), -(10**12), dtype=np.int64)
    for key, row in rules.items():
        mat = np.array(
            [
                [
                    [m.weight(a[-1], b[-1]) if a and b else -(10**10) for b in row]
                    for a in row
                ]
                for m in models.values()
            ],
            dtype=np.int64,
        )
        edges = mat[:, ids[:, :-1], ids[:, 1:]]
        for j in crossed(ORDERS["ITJ"]):
            best = np.maximum(best, edges[:, :, j : j + 5].sum(2).max(0))
        for o, order in ORDERS.items():
            candidates = []
            for start in crossed(order):
                ix = order[start : start + 6]
                if all(row[i] for i in ix):
                    scores = mat[:, ix[:-1], ix[1:]].sum(1)
                    candidates.append(
                        dict(
                            start=start + 1,
                            positions=[LABELS[i] for i in ix],
                            scores=dict(zip(labels, scores.tolist())),
                            best=int(max(scores)),
                        )
                    )
            ordertest[o][key] = sorted(candidates, key=lambda r: -r["best"])
    maxima = {
        o: max(r["best"] for records in results.values() for r in records)
        for o, results in ordertest.items()
    }
    assert best[0] == maxima["ITJ"]
    return dict(crossings=ordertest, maxima=maxima, search=metric(best))


def slate(paras, rules, result):
    rng = Random(391964)
    examples = []
    for key, options in result["crossings"]["ITJ"].items():
        row = rules[key]
        for win in options[:2]:
            if win["best"] != options[0]["best"]:
                continue
            first = win["start"] - 1
            windows = [("selected", first)]
            for j in [first + 6, first - 6]:
                if j >= 0 and j + 6 <= 19 and all(row[j : j + 6]):
                    windows.append(("next" if j > first else "previous", j))
                    break
            for role, j in windows:
                z = row[j : j + 6]
                case = f"{key}-{first + 1}-{role}"
                for x in z:
                    paragraph = paras[x[0], x[1]]
                    if len(paragraph) >= 6:
                        s = min(max(0, x[2] - 1 - 3), len(paragraph) - 6)
                        intact = paragraph[s : s + 6]
                        break
                else:
                    raise ValueError(case)
                examples.extend(
                    [
                        (case, role, z),
                        (case, "permutation", rng.sample(z, len(z))),
                        (case, "shift", z[3:] + z[:3]),
                        (case, "prose", intact),
                    ]
                )
    return examples


def main(src, ab, brl, scratch):
    models, stats = train(src, ab)
    runs = {}
    for edition, body, paras in texts(src, brl):
        results = compare(body)
        selections = readings(body)
        ranking = scored(models, selections)
        if edition == "BRL":
            masked = packet(
                Path(scratch), "sections", slate(paras, selections, ranking), 964046
            )
        runs[edition] = dict(**results, words=selections, **ranking)
        print(edition, results["holm"], ranking["search"], ranking["maxima"])
    save(
        "sequence-sections.json",
        dict(labels=LABELS, train=stats, editions=runs, masked=masked),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
