"""Ask whether four decimal places order a reported question and answer.

Calibration only. All generated orders are source positions in reading order.
Archive positions start at one. The permutation null holds the question fixed.
"""

from collections import Counter
from datetime import date, timedelta
from itertools import combinations, permutations, product
from math import gcd
from pathlib import Path
import re
import sys

import numpy as np

from sentences import alpha, ab, HERE, save, normalize
from materials import cache, load, holm

N = 15
SEED = 5285
DRAWS = 9999
R = range(N)
VALUES = tuple(range(1, N + 1))
HEADS = (1, 2, 4, 8)
AYQ = "".join(sorted(alpha, key=lambda c: (int(str(ab[c])[0]), ab[c])))
assert AYQ == "ايقغبكرجلشدمتهنثوسخزعذحفضطصظ"
# Searches are for the group with its letter bodies as well as the copies' variants.
TERMS = re.compile(
    r"(?:^| )((?:[وبفل]{0,3})(?:ال)?(?:ايقغ|ابقغ|ابقن|ابقف|ايقع|نضع|نفس|وضع|ابتث|ايقن)(?:ي[ةه])?)(?= |$)"
)
GROUP = re.compile(r"(?:^| )((?:[وفبلك]{0,3})(?:ال)?ا ?[يب] ?ق ?[غع](?:ي[ةه])?)(?= |$)")
CIRC = re.compile(r"(?:دا[يئ]ر[ةه]|دوا[يئ]ر)")
ASK = re.compile("س[وؤئ]ال|سوال|جواب")


def context(paths):
    counts = Counter()
    works = set()
    found = {}
    question = solution = None
    for j, path in enumerate(paths):
        for k, n, raw in cache(path, j == 1):
            text = normalize(raw)
            counts[k[:2]] += 1
            works.add(k)
            if (k, n) == ("BB00506", 11):
                question = (
                    text.split("بتلك العباره ")[-1]
                    .split("بتلك العبارة ")[-1]
                    .split(" فجاء الجواب")[0]
                    .split(" فجا الجواب")[0]
                )
                solution = text.split("من الجفر")[1].split(" خذ")[0].strip()
            kinds = {}
            circles = list(CIRC.finditer(text))
            for m in GROUP.finditer(text):
                if "يقع" not in m[1] or circles or m[1].endswith(("يه", "ية")):
                    kinds.setdefault("group", []).append(m[1])
            for m in TERMS.finditer(text):
                if any(abs(x.start() - m.start()) <= 24 for x in circles):
                    kinds.setdefault("near_circle", []).append(m[1])
            if (
                "جواب" in text
                and re.search("س[وؤئ]ال", text)
                and any(x in text for x in ("جفر", "حرف", "حروف", "استخرج", "يستخرج"))
            ):
                kinds["question_answer"] = [m[0] for m in ASK.finditer(text)]
            if kinds:
                found[f"{k}:{n}"] = kinds
    old = load(HERE.parent / "order" / "anagram.json")["source"]
    assert (question, solution) == (
        normalize(old["question"]),
        normalize(old["answer"]),
    ), (question, solution)
    q, a = question.replace(" ", ""), solution.replace(" ", "")
    assert len(q) == N and Counter(q) == Counter(a)
    assert sum(ab[c] for c in q) == sum(ab[c] for c in a) == old["abjad"]
    days = sum(ab[c] for c in a[4:])
    assert days == old["last_words"] == 698
    death = date(1849, 8, 1)
    return (
        q,
        a,
        dict(
            question=question,
            answer=solution,
            days_if_assumed=days,
            assumed_end=str(death),
            elapsed=str(death - timedelta(days=days)),
            inclusive=str(death - timedelta(days=days - 1)),
            works=Counter(k[:2] for k in sorted(works)),
            paragraphs=counts,
            locations=found,
        ),
    )


def extension(basis):
    # Choose independent images of the four standard basis vectors.
    out = [0]
    for v in basis:
        if v in out:
            return None
        out.extend([x ^ v for x in out])
    return tuple(z - 1 for z in out[1:])


def edges(m, wrap=False):
    return [
        (i, j)
        for i, j in combinations(R, 2)
        if j - i == m
        or (j - i == 1 and i // m == j // m)
        or (wrap and i == 0 and j == N - 1)
    ]


def layouts():
    rect = set()
    for w in (3, 5):
        grid = np.arange(N).reshape(-1, w)
        for a in (grid, grid.T):
            for x, y in product((1, -1), repeat=2):
                rect.add(tuple(int(j) for j in a[::x, ::y].flat))

    def affine(strides):
        return [
            tuple((offset + i * step) % N for i in R)
            for step in strides
            for offset in R
        ]

    result = dict(
        axes=[extension(p) for p in permutations(HEADS)],
        binary=[p for b in permutations(VALUES, 4) if (p := extension(b))],
        rectangle=sorted(rect),
        ring=affine((1, -1)),
        stride=affine([s for s in VALUES if gcd(s, N) == 1]),
    )
    assert len(result["binary"]) == len(set(result["binary"])) == 20160
    assert len(result["stride"]) == 120
    return result


def shapes():
    return dict(
        cube=[(i, j) for i, j in combinations(R, 2) if (i + 1) ^ (j + 1) in HEADS],
        line=edges(N),
        circle=edges(N, True),
        width3=edges(3),
        width5=edges(5),
        triples=[
            (i, j, k) for i, j, k in combinations(R, 3) if (i + 1) ^ (j + 1) == k + 1
        ],
    )


def sorted_orders(q, alphabet):
    mult = Counter(q)
    result = {}
    for i, c in enumerate(alphabet):
        for sign in (1, -1):
            symbols = [
                alphabet[(i + j * sign) % len(alphabet)] for j in range(len(alphabet))
            ]
            for rounds in (True, False):
                if rounds:
                    s = "".join(
                        x
                        for j in range(max(mult.values()))
                        for x in symbols
                        if mult[x] > j
                    )
                else:
                    s = "".join(x * mult[x] for x in symbols)
                result.setdefault(s, []).append([c, sign, rounds])
    return result


def assignments(q):
    groups = [[i for i, x in enumerate(q) if x == v] for v in sorted(set(q))]
    p = []
    for order in product(*(permutations(z) for z in groups)):
        dest = list(R)
        for z, t in zip(groups, order):
            for i, j in zip(z, t):
                dest[i] = j
        p.append(dest)
    assert len(p) == 96
    return np.array(p, dtype=np.uint8)


def trans(pair):
    return [x + 1 for x in pair]


def geometry(q, random_answers):
    # Each row is already an ordered permutation of the indices of q.
    # Permuting the labels of identical letters gives all 96 possible maps.
    perms = assignments(q)
    answer_maps = perms[:, random_answers[0]]
    assert len(set(map(tuple, answer_maps))) == 96
    metrics = shapes()
    assert [len(x) for x in metrics.values()] == [28, 14, 15, 22, 22, 35]
    hits = {}
    review = {}
    for name, adj in metrics.items():
        k = len(adj[0])
        table = np.zeros((N,) * k, dtype=np.uint8)
        for t in adj:
            for z in permutations(t):
                table[z] = 1
        indexes = np.asarray(adj).T

        def score(maps):
            return table[tuple(maps[..., ls] for ls in indexes)].sum(axis=-1)

        assert score(np.arange(N)) == len(adj)
        obs = score(answer_maps)
        select = answer_maps[obs == obs.max()].tolist()
        review[name] = dict(
            elements=[trans(t) for t in adj],
            best_maps=[trans(t) for t in select],
            best=int(obs.max()),
            scores=obs.tolist(),
        )
        a = [
            score(perms[:, random_answers[i : i + 100]]).max(axis=0)
            for i in range(0, len(random_answers), 100)
        ]
        hits[name] = np.concatenate(a)
        assert hits[name][0] == obs.max()
    return review, hits, [trans(t) for t in answer_maps.tolist()]


def evaluate(q, answers):
    words = np.array(list(q))
    targets = words[answers]
    lookup = np.zeros(65536, dtype=np.int8)
    for i, c in enumerate(sorted(set(q)), 1):
        lookup[ord(c)] = i
    shift = 4 * np.arange(N, dtype=np.uint64)

    def pack(t):
        return (lookup[t.view(np.uint32)].astype(np.uint64) << shift).sum(axis=1)

    ref = pack(targets)

    def scores(t):
        bank = pack(t)
        mask = np.uint64(0x111111111111111)

        def best(arr):
            x = arr[:, None] ^ bank
            x |= x >> np.uint64(2)
            x |= x >> np.uint64(1)
            return N - np.bitwise_count(x & mask).min(axis=1)

        result = np.concatenate([best(ref[i : i + 64]) for i in range(0, len(ref), 64)])
        for j in (0, 1, 2):
            assert result[j] == (t == targets[j]).sum(axis=1).max()
        return result

    per, hits, choices = geometry(q, answers)
    banks = layouts()
    for label, maps in banks.items():
        a = np.array(maps)
        assert (np.sort(a) == np.arange(N)).all()
        t = words[a]
        correct = (t == targets[0]).sum(axis=1)
        hits[label] = scores(t)
        winners = a[correct == correct.max()].tolist()
        per[label] = dict(
            total=len(maps),
            unique=len(set(map(tuple, t.tolist()))),
            best=int(correct.max()),
            best_maps=[trans(g) for g in winners],
            best_strings=sorted(set("".join(words[g]) for g in winners)),
            exact=int((correct == N).sum()),
        )
    for label, alphabet in (("abjad", alpha), ("decimal", AYQ)):
        opts = sorted_orders(q, alphabet)
        t = np.array([list(s) for s in opts])
        correct = (t == targets[0]).sum(axis=1)
        hits[label] = scores(t)
        per[label] = dict(
            total=sum(map(len, opts.values())),
            unique=len(opts),
            best=int(correct.max()),
            orders=opts,
            best_strings=["".join(s) for s in t[correct == correct.max()]],
            exact=int((correct == N).sum()),
        )
    # Full line preservation is equivalent to additivity in this binary space.
    normal = {tuple(trans(t)) for t in banks["binary"]}
    assert set(map(tuple, choices)) & normal == set(
        tuple(x) for x, y in zip(choices, per["triples"]["scores"]) if y == 35
    )
    triples = shapes()["triples"]
    assert all(
        ((p[i] + 1) ^ (p[j] + 1)) == p[k] + 1
        for p in banks["binary"]
        for i, j, k in triples
    )
    cube = {tuple(trans(t)) for t in banks["axes"]}
    assert set(map(tuple, choices)) & cube == set(
        tuple(x) for x, y in zip(choices, per["cube"]["scores"]) if y == 28
    )
    assert len(hits) == 13
    nulls = {k: int(sum(v[1:] >= v[0])) for k, v in hits.items()}
    p = {k: (v + 1) / len(answers) for k, v in nulls.items()}
    for k, v in hits.items():
        assert v[0] == per[k]["best"]
        per[k].update(
            null_at_least=nulls[k],
            p=p[k],
            holm=holm(p)[k],
            null_mean=float(v[1:].mean()),
            null_histogram=dict(sorted(Counter(v[1:].tolist()).items())),
        )
    return dict(tests=per, all_maps=choices)


def experiment(original, related):
    q, a, src = context([original, related])
    rng = np.random.Generator(np.random.PCG64(SEED))
    b = list(q)
    first = []
    for c in a:
        i = b.index(c)
        first.append(i)
        b[i] = None
    assert sorted(first) == list(R)
    samples = np.array(
        [first] + [rng.permutation(N).tolist() for _ in range(DRAWS)], dtype=np.uint8
    )
    return dict(
        source=src,
        orders=[alpha, AYQ],
        random_draws=DRAWS,
        seed=SEED,
        **evaluate(q, samples),
    )


if __name__ == "__main__":
    save(Path(sys.argv[3]) / "fifteen.json", experiment(*sys.argv[1:3]))
