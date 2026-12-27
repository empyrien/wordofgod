"""Leave one title out of a coordinated series, retaining all spelling competitors.
python3 -B fourth_transfer.py RAW OUT PRIVATE
"""

from __future__ import annotations

import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
from numeral_advice import alphabet, records, write

PANEL = ("BB", "BH", "AB")
KNOWN = {"BB00022", "BB00031", "BB00090", "BB00657"}
LETTERS = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
FOLD = str.maketrans("ءةپچژگؤئٴ", "اهبجزكويا")
BASE = np.array([(i % 9 + 1) * 10 ** (i // 9) for i in range(28)], dtype=np.int32)
DRAWS = 1999


def value(t):
    w = t.translate(FOLD)
    if any(c not in LETTERS for c in w):
        return -1
    return sum(int(BASE[LETTERS.index(c)]) for c in w)


def edit(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) < len(b):
        a, b = b, a
    return any(a[:j] + a[j + 1 :] == b for j in range(len(a)))


def title(s):
    if s.startswith("وال") and len(s) >= 5:
        return s[3:], 2
    if s.startswith("ال") and len(s) >= 4:
        return s[2:], 1
    return "", 0


def runs(t, u, ends, waw):
    for i, k in enumerate(u):
        if not t[k][1]:
            continue
        j = i + 1
        stop = ends[bisect_right(ends, i)]
        words = [t[k][0]]
        positions = [i]
        while len(words) < 4 and j < stop:
            if u[j] == waw:
                j += 1
                if j >= stop or t[u[j]][1] != 1:
                    break
            elif t[u[j]][1] != 2:
                break
            words.append(t[u[j]][0])
            positions.append(j)
            if len(set(words)) < len(words):
                break
            yield tuple(words), tuple(positions)
            j += 1


def weights(ts):
    w = np.zeros((len(ts), 28), dtype=np.int32)
    for i, t in enumerate(ts):
        for c in t.translate(FOLD):
            w[i, LETTERS.index(c)] += 1
    return w


def measure(vals, axis):
    if vals.shape[-1] == 3:
        a, b, c = vals.transpose(2, 0, 1)
        same = (a == b) & (b == c)
        close = ((a == b) | (a == c) | (b == c)) & ~same
    else:
        a, b, c, d = vals.transpose(2, 0, 1)
        same = (a == b) & (b == c) & (c == d)
        close = (((a == b) & ((c == a) | (d == a))) | ((c == d) & ((a == c) | (b == c)))) & ~same
    return close.sum(axis=axis), same.sum(axis=axis)


def compare(seqs, n, rng, keys):
    names = sorted({w for seq in seqs for w in seq})
    idx = {t: i for i, t in enumerate(names)}
    w = weights(names)
    s = np.array([[idx[t] for t in seq] for seq in seqs], np.int32).reshape(-1, n)
    m = len(s)
    if not m:
        return []
    nt = np.arange(len(s), dtype=np.int32)
    limits = max(1, 420000 // len(s))
    standard = w @ BASE
    actual = standard[s][None, :, :]
    obs = measure(actual, 1)
    assert sum(x[0] for x in obs) == sum(max(Counter(row).values()) >= n - 1 for row in actual[0])
    keyt = [[], []]
    endrep = [[], []]
    lens = []
    for a in range(0, DRAWS, limits):
        v = keys[a : a + limits] @ w.T
        for ar, bucket in zip(measure(v[:, s], 1), keyt):
            bucket.extend(ar)
        z = len(v)
        ix = rng.permuted(np.broadcast_to(nt, (z, m)), axis=1)
        cand = s[:, -1][ix]
        mask = np.ones(ix.shape, dtype=bool)
        for col in range(n - 1):
            mask &= cand != s[:, col]
        x = np.broadcast_to(actual, (z, m, n)).copy()
        x[:, :, -1] = standard[cand]
        # A disallowed repeated final stem cannot take part in an equality.
        # Override its entire row with distinct artificial values.
        x[~mask] = np.arange(n)
        for ar, bucket in zip(measure(x, 1), endrep):
            bucket.extend(ar)
        lens.extend(mask.sum(axis=1))
    out = []
    for test, cols in [("values", keyt), ("last", endrep)]:
        den = np.array(lens, dtype=np.int64) if test == "last" else np.full(DRAWS, m)
        for score, o, c in zip(("one_different", "all_equal"), obs, cols):
            cnt = np.array(c, dtype=np.int64)
            nonzero = den > 0
            d = int(np.sum(nonzero))
            mu = float(np.mean(cnt[nonzero] * m / den[nonzero])) if d else None
            ge = int(np.sum(nonzero & (cnt * m >= int(o[0]) * den)))
            out.append(
                [
                    m,
                    test,
                    score,
                    int(o[0]),
                    round(mu, 6) if d else "",
                    d,
                    ge,
                    round((ge + 1) / (d + 1), 6) if d else "",
                    int(den.min()),
                    int(den.max()),
                ]
            )
    return out


def run(raw, o, d):
    assert value("يد") == 14 and value("بدء") == 7 and not edit("بدء", "يد") and edit("بد", "يد")
    assert edit("يد", "بد") and edit("وجه", "وجهه") and not edit("وجه", "وهاب")
    assert list(
        runs(
            [title(s) for s in ["و", "اليد", "والوجه", "الجواد", "والوهاب"]],
            [1, 2, 0, 3, 4],
            [4, 5],
            0,
        )
    ) == [(("يد", "وجه"), (0, 1)), (("يد", "وجه", "جواد"), (0, 1, 3)), (("وجه", "جواد"), (1, 3))]
    o.mkdir(exist_ok=True, parents=True)
    d.mkdir(exist_ok=True, parents=True)
    vals, v = alphabet(raw)
    waw = v.index("و")
    t = [title(s) for s in v]
    words = sorted(set(w for w, r in t if r and value(w) > 0))
    base = {w: value(w) for w in words}
    assert all(
        vals[i] < 0 or base.get(w) == vals[i] - 31 - (r == 2) * 6 for i, (w, r) in enumerate(t) if r
    )
    parts = defaultdict(list)
    pairs = defaultdict(set)
    freq = defaultdict(Counter)
    seen = defaultdict(set)
    skip = Counter()
    alln = Counter()
    edges = defaultdict(set)
    for p, f, l, b, h in records(raw, PANEL):
        a = p[:2]
        for i in h:
            if t[i][1]:
                freq[a][t[i][0]] += 1
        for seq, idxs in runs(t, h, b, waw):
            n = len(seq)
            if any(w not in base for w in seq):
                skip[a, n] += 1
                continue
            if n == 2:
                pairs[a, *sorted(seq)].add(f)
                for x, y in (seq, seq[::-1]):
                    edges[a, x].add(y)
                continue
            alln[a, n] += 1
            seen[a, n, 0].add(seq)
            if p not in KNOWN:
                seen[a, n, 1].add(seq)
            c = Counter(base[x] for x in seq)
            val, count = c.most_common(1)[0]
            if count < n - 1:
                continue
            bad = next((j for j, w in enumerate(seq) if base[w] != val), -1)
            left = max(0, idxs[0] - 40)
            right = idxs[-1] + 41
            excerpt = " ".join(v[i] for i in h[left:right])
            cue = bool(
                re.search(
                    r"عدد|عدت|عد[هة]|حساب|ابجد|استنطاق|شمار|ارقام|حاسب|حروف|احرف|هندس[هة]", excerpt
                )
            )
            parts[a, n].append(
                (p, f, bisect_right(b, idxs[0]) + 1, idxs, seq, val, bad, int(cue), excerpt)
            )
    idxval = defaultdict(list)
    for w in words:
        idxval[base[w]].append(w)

    @lru_cache(None)
    def variants(w, n):
        return [
            (u, "one" if edit(w, u) else "hamza_then_one")
            for u in idxval[n]
            if edit(w, u) or (w.endswith("ء") and edit(w[:-1], u))
        ]

    rows = []
    alts = []
    private = []
    sumr = []
    for a, n in sorted(parts):
        for p, f, para, idxs, seq, val, bad, cue, s in sorted(parts[a, n]):
            key = sha256(f"{p} {idxs}".encode()).hexdigest()[:12]
            near = 0
            linked = 0
            if bad >= 0:
                w = seq[bad]
                others = [x for x in seq if x != w]

                def paired(u):
                    return sum(bool(pairs.get((a, *sorted([u, x])), set()) - {f}) for x in others)

                naive = {
                    m
                    for x in others
                    for m in edges[a, x]
                    if m not in others
                    and (edit(w, m) or (w.endswith("ء") and edit(w[:-1], m)))
                    and paired(m)
                }
                for u, how in variants(w, val):
                    if u in others:
                        continue
                    near += 1
                    hit = paired(u)
                    linked += int(hit > 0)
                    alts.append(
                        [
                            key,
                            p,
                            n,
                            bad + 1,
                            w,
                            u,
                            how,
                            val,
                            freq[a][u],
                            hit,
                            paired(w),
                            len(naive),
                            int(naive == {u}),
                        ]
                    )
            rows.append(
                [
                    key,
                    p,
                    f,
                    para,
                    n,
                    int(p in KNOWN),
                    " ".join(str(j + 1) for j in idxs),
                    " ".join(map(str, [base[w] for w in seq])),
                    val,
                    bad + 1,
                    near,
                    linked,
                    cue,
                    sha256(s.encode()).hexdigest(),
                ]
            )
            private.append([key, p, para, " ".join(seq), s])
    assert any(z[1] == "BB00022" and z[2] == 4 and z[4:6] == ["بدء", "يد"] for z in alts)
    assert len(set(z[0] for z in rows)) == len(rows)
    for a in PANEL:
        for n in (3, 4):
            rr = [z for z in rows if z[1][:2] == a and z[4] == n]
            sumr.append(
                [
                    a,
                    n,
                    alln[a, n],
                    skip[a, n],
                    len(seen[a, n, 0]),
                    len(seen[a, n, 1]),
                    sum(z[9] == 0 for z in rr),
                    sum(z[9] > 0 for z in rr),
                    sum(z[10] > 0 for z in rr),
                    sum(z[10] == 1 for z in rr),
                    sum(z[10] == 1 and z[11] == 1 for z in rr),
                    sum(z[10] == 1 and z[12] == 1 for z in rr),
                ]
            )
    for name, cols, data in [
        (
            "series",
            "code pin family paragraph size known positions sums common exception near linked cue context_sha256",
            rows,
        ),
        (
            "options",
            "code pin size slot supplied proposal rule expected panel_frequency paired_companions supplied_paired near_pairs pair_alone_unique",
            alts,
        ),
        (
            "counts",
            "panel size total unknown unique unseen complete incomplete any_repair single single_paired single_cue",
            sumr,
        ),
    ]:
        write(o, "fourth-" + name, cols, data)
    write(d, "fourth-excerpts", "code pin paragraph stems context", private)
    for row in sumr:
        print(*row, flush=True)
    print("repairs", len(alts), flush=True)
    rng = np.random.default_rng(140228)
    keys = rng.permuted(np.broadcast_to(BASE, (DRAWS, len(BASE))), axis=1)
    out = []
    for a in PANEL:
        for n in (3, 4):
            prev = []
            for omit in (0, 1):
                seqs = sorted(seen[a, n, omit])
                if omit and seen[a, n, 0] == seen[a, n, 1]:
                    data = prev
                else:
                    data = compare(seqs, n, rng, keys)
                prev = data
                out.extend([a, n, omit, *r] for r in data)
    write(
        o,
        "fourth-controls",
        "panel size omit_known groups control score observed mean_rescaled trials at_least upper min_den max_den",
        out,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
