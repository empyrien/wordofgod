"""Take disjoint paired excerpts without exposing any continuation to the second readers.
Usage: python3 -B research/formula-readings/closing.py RAW OUT PRIVATE
"""

from __future__ import annotations

import csv
import json
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from random import Random

from numeral_advice import alphabet, records, write

HERE = Path(__file__).resolve().parent
SEED = 652
MARK = {"قال", "قوله", "ميفرمايد"}
CAP = 600
N = 19


def read(f):
    with f.open(encoding="utf8", newline="") as fh:
        return list(csv.DictReader(fh))


def fingerprint(words):
    return sha256(" ".join(words).encode()).hexdigest()


def exclusions():
    linked = read(HERE / "data" / "other-cues-reuse.csv")
    numbers = {r["pair"] for r in linked}
    known = linked + [
        r
        for r in read(HERE / "data" / "other-cues-pairs.csv")
        if r["arm"] == "cue" and r["pair"] in numbers
    ]
    vals = {r["text_sha256"] for r in known}
    assert len(known) == 14 and len(vals) == 5
    return {r["family"] for r in known}, vals


def data(root):
    _, v = alphabet(root)
    v = [s.replace("ى", "ي").replace("ة", "ه").replace("\u200c", "") for s in v]
    drop, known = exclusions()
    corpus = {}
    for p, f, _, b, w in records(root, ("BB", "BH")):
        if f in drop or len(w) < N:
            continue
        corpus[p] = (f, b, [v[t] for t in w])
    return corpus, known


def regions(c):
    for p in sorted(c):
        f, stops, w = c[p]
        a = 0
        for b in stops + [len(w)]:
            end = min(len(w) - N + 1, b - 3)
            if end > a:
                yield p, f, w, a, end
            a = b


def groups(c, known):
    key = set()
    for p, f, w, a, b in regions(c):
        for i in range(a, b - 1):
            if w[i] in MARK:
                for j in range(i + 1, min(i + 11, b)):
                    key.add(tuple(w[j : j + 4]))
    g = {k: [] for k in key if fingerprint(k) not in known}
    for p, f, w, a, b in regions(c):
        for i in range(a, b):
            k = tuple(w[i : i + 4])
            if k in g:
                g[k].append((p, i, f, bool(MARK.intersection(w[max(a, i - 10) : i]))))
    return g


def draw(r, g):
    # All valid unordered pairs have two orientations. Sample ranks in that set.
    n = len(g)
    families = Counter(t[2] for t in g)
    marked = Counter(t[2] for t in g if t[3])
    m = marked.total()
    size = [(n - families[f] if mark else m - marked[f]) for _, _, f, mark in g]
    total = sum(size)
    if not total:
        return
    assert total % 2 == 0
    k = r.randrange(total)
    for a, v in zip(g, size):
        if k >= v:
            k -= v
            continue
        others = [b for b in g if a[2] != b[2] and (a[3] or b[3])]
        assert len(others) == v
        return a, others[k], total // 2
    raise AssertionError


def get(c, t):
    p, i, f, flag = t
    return c[p][2][i : i + N]


def locate(c, t):
    p, i, f, flag = t
    return [p, f, bisect_right(c[p][1], i) + 1, i + 1, int(flag)]


def excerpt(c, t, k):
    p, i, f, flag = t
    _, b, w = c[p]
    z = set(b)
    return " ".join(
        ("¶ " if j in z else "")
        + ("[" if j == i else "")
        + ("{" if j == i + 3 + k else "")
        + w[j]
        + ("]" if j == i + 3 else "")
        + ("}" if j == i + 3 + k else "")
        for j in range(max(i - 10, 0), i + N)
    )


def sample(c, g):
    r = Random(SEED)
    temp = []
    for key in sorted(g):
        ab = draw(r, g[key])
        if ab is None:
            continue
        a, b, n = ab
        x, y = get(c, a), get(c, b)
        assert tuple(x[:4]) == tuple(y[:4]) == key
        k = next((j - 3 for j in range(4, N) if x[j] != y[j]), 16)
        temp.append((a, b, n, k, fingerprint(key)))
    r.shuffle(temp)
    used = defaultdict(set)
    paired = []
    for a, b, n, k, h in temp:
        if any(used[p].intersection(range(i, i + N)) for p, i, *_ in (a, b)):
            continue
        for p, i, *_ in (a, b):
            used[p].update(range(i, i + N))
        paired.append((a, b, n, k, h))
    return paired, len(temp)


def run(root, out, private):
    c, known = data(root)
    g = groups(c, known)
    z, n = sample(c, g)
    rows = []
    prompts = []
    for j, (a, b, m, k, h) in enumerate(z, 1):
        selected = j <= CAP and k < 16
        xid = f"W{j:04d}"
        rows.append([xid, int(selected), *locate(c, a), *locate(c, b), m, k, h])
        if selected:
            prompts.append([xid, excerpt(c, a, k), excerpt(c, b, k)])
    counts = [
        ("eligible_records", len(c)),
        ("marked_strings", len(g)),
        ("paired_strings", n),
        ("disjoint", len(z)),
        ("sample", min(CAP, len(z))),
        ("coder", len(prompts)),
    ]
    for tag, xx in [("sample", z[:CAP]), ("all", z)]:
        numbers = Counter(t[3] for t in xx)
        counts.extend((f"{tag}_k{k}", numbers[k]) for k in range(1, 17))
    print(counts)
    private.mkdir(exist_ok=True, parents=True)
    out.mkdir(exist_ok=True, parents=True)
    write(out, "closing-counts", "criterion count", counts)
    write(
        out,
        "closing-sample",
        "id coder work1 family1 paragraph1 start1 marked1 work2 family2 paragraph2 start2 marked2 possible_pairs k phrase_sha256",
        rows,
    )
    (private / "changes.json").write_text(json.dumps(prompts, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
