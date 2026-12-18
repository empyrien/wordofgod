"""Exploratory reconstruction of a path from the intersection of two graphs."""

from collections import Counter, defaultdict
from pathlib import Path
from itertools import pairwise
import sys
import numpy as np
from sentences import save
from materials import load

DRAWS = 99999
SEED = 612222


def edges(works):
    pairs = defaultdict(list)
    for k, seq in works.items():
        for (i, j, x), (m, n, y) in pairwise(seq):
            if x != y:
                pairs[x, y].append((k, i, j, m, n))
    return pairs


def longest(graph):
    # Length in edges, not vertices. No self-loops and no repeated vertices.
    if not graph:
        return 0, []
    successors = defaultdict(list)
    for x, y in graph:
        successors[x].append(y)
    best = 0
    paths = []

    def visit(chain):
        nonlocal best, paths
        for dest in successors.get(chain[-1], []):
            if dest not in chain:
                visit(chain + (dest,))
        n = len(chain) - 1
        if n > best:
            best, paths = n, [chain]
        elif n == best:
            paths.append(chain)

    for start in successors:
        visit((start,))
    return best, sorted(paths)


def locate(links, source, target):
    out = {}
    for k in sorted({v[0] for e in links for v in target[e]}):
        # Hold the vocabulary and candidate links fixed. Only target occurrences are masked.
        lost = {e for e in links if not any(v[0] != k for v in target[e])}
        rest = links - lost
        candidates = []
        for e in sorted(source.keys() - rest):
            if longest(rest | {e})[0] == len(rest) + 1:
                candidates.append(e)
        out[k] = dict(
            lost=sorted(lost),
            predictions=candidates,
            unique=len(candidates) == 1 and lost == set(candidates),
        )
    return out


def rows(works):
    return [
        np.array([label for _, _, label in row], dtype=np.int16)
        for k, row in sorted(works.items())
        if len(row) > 1
    ]


def draws(rng, sequences, n, dim, shuffle):
    mat = np.zeros((n if shuffle else 1, dim * dim), dtype=bool)
    rr = np.arange(len(mat))[:, None]
    for r in sequences:
        if shuffle:
            m = rng.permuted(np.broadcast_to(r, (n, len(r))), axis=1)
        else:
            m = r[None, :]
        mat[rr, m[:, :-1] * dim + m[:, 1:]] = True
    mat[:, :: dim + 1] = False
    return mat


def sample(rng, a, b, dim, shuffle_a, shuffle_b, score, size):
    left, right = rows(a), rows(b)
    freq = Counter()
    for start in range(0, DRAWS, 5000):
        n = min(5000, DRAWS - start)
        m = draws(rng, left, n, dim, shuffle_a) & draws(rng, right, n, dim, shuffle_b)
        freq.update(map(bytes, np.packbits(m, axis=1)))
    hist = Counter()
    for key, w in freq.items():
        bits = np.flatnonzero(np.unpackbits(np.frombuffer(key, dtype=np.uint8)))
        graph = [divmod(int(z), dim) for z in bits]
        d, _ = longest(graph)
        hist[len(graph), d] += w
    total = sum(w for (e, lng), w in hist.items() if lng >= score)
    given = sum(w for (e, lng), w in hist.items() if e == size)
    tail = sum(w for (e, lng), w in hist.items() if e == size and lng >= score)
    assert sum(hist.values()) == DRAWS
    return dict(
        p=(total + 1) / (DRAWS + 1),
        at_least=total,
        conditioned=dict(
            matches=given, at_least=tail, p=(tail + 1) / (given + 1) if given else None
        ),
        expected=sum(w * length for (e, length), w in hist.items()) / DRAWS,
        hist=[[e, length, hist[e, length]] for e, length in sorted(hist)],
    )


def analyze(records, codes, omit, rng):
    def records_for(idx, name):
        result = defaultdict(list)
        for label, i in codes.items():
            for k, n, pos in records[idx][name][label]:
                if not (omit and k == "BB00004"):
                    result[k].append((n, pos, i))
        return {k: sorted(arr) for k, arr in sorted(result.items())}

    a, b = records_for("BB", "B_left"), records_for("BH", "B_right")
    s, t = edges(a), edges(b)
    common = s.keys() & t.keys()
    n, paths = longest(common)
    size = len(common)
    intersection = [dict(pair=e, source=s[e], target=t[e]) for e in sorted(common)]
    runs = {
        tag: sample(rng, a, b, len(codes), m1, m2, n, size)
        for tag, m1, m2 in [
            ("BB", True, False),
            ("BH", False, True),
            ("both", True, True),
        ]
    }
    return dict(
        labels=list(codes),
        left=len(s),
        right=len(t),
        common=intersection,
        max_length=n,
        paths=paths,
        withheld=locate(common, s, t),
        shuffles=runs,
    )


def run(out):
    assert longest({(1, 2), (2, 3), (3, 1), (4, 2)})[0] == 3
    assert longest([(1, 2), (7, 9)]) == (1, [(1, 2), (7, 9)])
    data = load(out / "patterns.json.gz")["observations"]
    common = data["BB"]["B_left"].keys() & data["BH"]["B_right"].keys()
    assert len(common) == 17
    rng = np.random.default_rng(SEED)
    tests = {}
    for lab, extra, omit in [
        ("new", False, False),
        ("expanded", True, False),
        ("omit", False, True),
    ]:
        lookup = {
            s: i
            for i, s in enumerate(sorted(k for k in common if extra or len(k) != 10))
        }
        tests[lab] = analyze(data, lookup, omit, rng)
    assert tests["new"]["max_length"] == len(tests["new"]["common"]) == 5
    return dict(draws=DRAWS, seed=SEED, tests=tests)


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    save(dest / "paths.json.gz", run(dest))
