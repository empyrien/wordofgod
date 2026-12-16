"""Unfamiliar pairings. Direct links between tested words are removed together.
See unseen-joins-plan.md. Paragraphs are immutable, each used once at most.
"""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
import sys
import numpy as np
from scipy.sparse import csr_matrix
from stage import read
from circle_text import conjunctions
from margin_read import candidates, SKIP
from matched_language import portion, twelve, seq, chance
from intact_spans import load, save
from read_streams import family
from verbs import rows
from stride_controls import key
from number_lookup import write


def find(paths, banned):
    opts = {}
    count = Counter()
    for _, k, n, w in rows(*paths):
        g = family(k)
        if g in banned:
            continue
        r = 3 if k[:2] in ("BB", "BH") else 4
        for h in range(4, min(12, len(w) // r) + 1):
            for j in range(len(w) - r * h + 1):
                if (
                    w[j] != w[j + h]
                    or w[j] != w[j + 2 * h]
                    or w[j + 1] != w[j + 1 + h]
                    or w[j + 1] != w[j + 1 + 2 * h]
                ):
                    continue
                if r == 4 and (w[j] != w[j + 3 * h] or w[j + 1] != w[j + 1 + 3 * h]):
                    continue
                units = [w[i : i + h] for i in range(j, j + r * h, h)]
                if len(set(units)) != r or sum(x != y for x, y in zip(units[1], units[2])) < 2:
                    continue
                value = key("margin-balance" + ("-three" if r == 3 else ""), k, n, j + 1, h)
                count[k[:2]] += 1
                if g not in opts or value < opts[g][0]:
                    opts[g] = value, k, n, j + 1, units
    return sorted(opts.values()), count


def envelope(panel, sample, tie=False):
    _, k, n, pos, a = sample
    ix = [j for j, (b, c) in enumerate(zip(a[1], a[2])) if b != c]
    i, j = ix[:2]
    return dict(
        panel=panel,
        pin=k,
        family=family(k),
        n=n,
        pos=pos,
        width=len(a[0]),
        rows=len(a),
        cols=[i + 1, j + 1],
        gap=j - i,
        earlier_tie=tie,
        left=[a[z][i] for z in (1, 2)],
        right=[a[z][j] for z in (1, 2)],
    )


def windows(paths):
    seen, _, others = candidates(paths[0], True)
    earlier = {
        r["family"]: abs(r["contrasts"]["23"][4]) < 1e-10
        for r in load("matched-language-ledger.json.gz")["cases"]
    }
    assert len(earlier) == 215
    new, n = find(paths, set(earlier) | SKIP)
    texts = []
    for label, q in (("seen", seen), ("more", others)):
        for r in q:
            t = (*r[:4], portion(r))
            texts.append((envelope(label, t, earlier[family(t[1])]), t[-1]))
    for t in new:
        label = "three" if len(t[-1]) == 3 else "comparison"
        texts.append((envelope(label, t), t[-1]))
    assert sum(r["earlier_tie"] for r, a in texts if r["panel"] == "more") == 137
    assert len(set(r["family"] for r, a in texts)) == len(texts)
    parents = list(range(len(texts)))

    def head(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    seen12 = {}
    for i, (row, words) in enumerate(texts):
        for q in sorted(twelve(words)):
            j = seen12.setdefault(q, i)
            a, b = head(i), head(j)
            parents[max(a, b)] = min(a, b)
    for i, (row, u) in enumerate(texts):
        row["cluster"] = texts[head(i)][0]["family"]
        row["first"] = head(i) == i
    return [r for r, u in texts], set(seen12), n


def fit_text(path, banned, twelve_set):
    vocab = {}

    def code(x):
        return vocab.setdefault(x, len(vocab) + 1)

    kept = set()
    stats = Counter()
    chunks = []
    for k, g in groupby(read(path), key=lambda r: r[0]):
        if family(k) in banned:
            stats["excluded_records"] += 1
            continue
        stats["other_records"] += 1
        for _, n, t in g:
            w = tuple(conjunctions(t).split())
            if len(w) < 2:
                continue
            h = sha256(" ".join(w).encode()).digest()
            if h in kept:
                stats["duplicate"] += 1
                continue
            kept.add(h)
            if any(w[i : i + 12] in twelve_set for i in range(len(w) - 11)):
                stats["overlap"] += 1
                continue
            chunks.append(np.fromiter(map(code, w), dtype=np.int32, count=len(w)))
            stats["paragraphs"] += 1
            stats["tokens"] += len(w)
    stats["types"] = len(vocab)
    return vocab, chunks, stats


def edge(t):
    return t[:2], t[-2:], min(3, max(0, (len(t) - 2) // 2))


class Network:
    def __init__(self, counts):
        self.counts = counts
        self.a = counts.copy().astype(float)
        self.a.data = np.log1p(self.a.data)
        self.b = self.a.T.tocsr()
        self.out = np.asarray(self.a.sum(axis=1)).ravel()
        self.inc = np.asarray(self.b.sum(axis=1)).ravel()

    @staticmethod
    def entries(a, l, exclude):
        i, j = a.indptr[l : l + 2]
        u = a.indices[i:j]
        keep = (u != exclude[0]) & (u != exclude[1])
        return u[keep], a.data[i:j][keep]

    def masked(self, left, right):
        # Outer two node sums must exclude all four edges. Every middle node
        # used by a surviving path lies outside the removed sides and is unchanged.
        us = [self.entries(self.a, t, right) for t in left]
        vs = [self.entries(self.b, t, left) for t in right]
        scores = np.zeros((2, 2))
        for i, (y, ly) in enumerate(us):
            if not len(y):
                continue
            left_v = ly / (np.sqrt(ly.sum()) * self.inc[y])
            for j, (x, xr) in enumerate(vs):
                if not len(x):
                    continue
                right_v = xr / (np.sqrt(xr.sum()) * self.out[x])
                # Choose the smaller outer slice. Avoid a full dense matrix.
                if len(x) < len(y):
                    z = self.a[x][:, y]
                    scores[i, j] = np.dot(right_v, z @ left_v)
                else:
                    z = self.b[y][:, x]
                    scores[i, j] = np.dot(left_v, z @ right_v)
        return scores

    def slow(self, l, r):
        a = self.a.toarray()
        a[np.ix_(l, r)] = 0
        z = np.sqrt(a.sum(axis=1)[:, None] * a.sum(axis=0)[None, :])
        b = np.divide(a, z, out=np.zeros_like(a), where=z != 0)
        return (b @ b.T @ b)[np.ix_(l, r)]


def checks():
    rng = np.random.RandomState(309)
    for _ in range(60):
        a = rng.randint(0, 7, size=(13, 13))
        a[a < 4] = 0
        a[0, :] = a[:, 0] = 0
        s = Network(csr_matrix(a))
        l, r = rng.randint(0, 13, size=(2, 2))
        f = s.masked(l, r)
        assert np.allclose(f, s.slow(l, r), atol=1e-13, rtol=0)
        a[np.ix_(l, r)] += 100
        v = Network(csr_matrix(a))
        assert np.allclose(f, v.masked(l, r), atol=1e-13, rtol=0)
    assert [edge("t" * i)[-1] for i in range(1, 9)] == [0, 0, 0, 1, 1, 2, 2, 3]


def numbers(arr):
    return float((arr[0, 0] + arr[1, 1]) - (arr[0, 1] + arr[1, 0]))


def score(vocab, train, items):
    edges = {}
    table = [0]
    for t, i in vocab.items():
        assert len(table) == i
        table.append(edges.setdefault(edge(t), len(edges) + 1))
    mapping = np.asarray(table, dtype=np.int32)
    for g in sorted(set(t["gap"] for t in items)):
        group = [u for u in items if u["gap"] == g]
        head = np.concatenate([a[:-g] for a in train if len(a) > g])
        tail = np.concatenate([a[g:] for a in train if len(a) > g])
        ones = np.ones(len(head), dtype=np.int32)
        for label, dict_, x, y in (
            ("word", vocab, head, tail),
            ("edge", edges, mapping[head], mapping[tail]),
        ):
            size = len(dict_) + 1
            m = Network(csr_matrix((ones, (x, y)), shape=(size, size)))
            for r in group:
                l = [dict_.get(t if label == "word" else edge(t), 0) for t in r["left"]]
                u = [dict_.get(t if label == "word" else edge(t), 0) for t in r["right"]]
                z = m.masked(l, u)
                r[label] = numbers(z)
                r[label + "_scores"] = z.ravel().tolist()
                if label == "word":
                    direct = m.counts[l][:, u].toarray()
                    r["counts"] = direct.ravel().tolist()
                    r["direct"] = numbers((direct > 0).astype(int))
                    r["unheard"] = int(not direct.any())
                    r["one_new"] = int(not direct[0, 0] or not direct[1, 1])
                    r["missing_type"] = 0 in l + u
                    r["spelling"] = numbers(
                        np.array([[seq(a, b) for b in r["right"]] for a in r["left"]])
                    )
            del m


def summarize(rows):
    out = dict(n=len(rows))
    for key0 in ("word", "edge", "direct", "spelling"):
        a = sum(r[key0] > 1e-12 for r in rows)
        b = sum(r[key0] < -1e-12 for r in rows)
        z = len(rows) - a - b
        d = dict(
            win=a,
            loss=b,
            tie=z,
            credit=(a + 0.5 * z) / len(rows) if rows else None,
            decisive=a / (a + b) if a + b else None,
        )
        if key0 == "word":
            p = chance(a + b, a)
            d.update(tail=p, adjusted=min(1, 2 * p))
        out[key0] = d
    return out


def run(paths, ledger):
    checks()
    rows, sequences, screen = windows(paths)
    vocab, text, stats = fit_text(paths[0], SKIP | {r["family"] for r in rows}, sequences)
    score(vocab, text, rows)
    groups = defaultdict(list)
    for r in rows:
        k = r["pin"][:2]
        panels = [r["panel"]]
        if r["panel"] == "more" and r["earlier_tie"]:
            panels += ["prior_ties"]
        cases = [
            "full",
            "keep_first" if r["first"] else "overlap",
            "adjacent" if r["gap"] == 1 else "apart",
        ]
        if r["one_new"]:
            cases += ["new"]
        if r["unheard"]:
            cases += ["none"]
        if r["missing_type"]:
            cases += ["oov"]
        elif r["unheard"]:
            cases += ["none_known_words"]
        for panel in panels:
            for side in (k, "both"):
                for pick in cases:
                    groups[panel + "/" + side + "/" + pick].append(r)
    save(rows, ledger)
    return dict(
        training=stats,
        eligible=screen,
        windows=len(rows),
        results={key: summarize(val) for key, val in sorted(groups.items())},
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
