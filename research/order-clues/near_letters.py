"""Slacken only the length first. Keep all 18 cuts at the letter level.

For each distinct occurrence we also retain the aligned word-boundary cases.
Tests in near_address.py separately allow errors in the endpoint wording.
"""

from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import accumulate
import sys
from number_lookup import write
from nine_frame import books, ORDER, bank, changes, window

D = [(n * 9 + d, n, d) for n in (3, 9) for d in range(-5, 6)]


def candidates(t, keys):
    for needle, prefix, suffix in keys:
        k = t.find(needle)
        while k >= 0:
            for s in prefix:
                if k + 41 > len(t):
                    continue
                for gap, n, d in D:
                    if k + gap + 19 <= len(t) and t[k + gap + 18] == s[-1]:
                        for cut in range(10, 19):
                            if t.startswith(s[:cut], k) and t.startswith(s[cut:], k + cut + gap):
                                yield k, cut, s, gap, n, d
            for s in suffix:
                for gap, n, d in D:
                    start = k - gap - 9
                    if start >= 0 and t[start] == s[0]:
                        for cut in range(1, 10):
                            if t.startswith(s[:cut], start) and t.startswith(
                                s[cut:], start + cut + gap
                            ):
                                yield start, cut, s, gap, n, d
            k = t.find(needle, k + 1)


def ways(points, a, b, n):
    states = Counter({(a, 0): 1})
    for _ in range(n):
        step = Counter()
        for (j, edits), q in states.items():
            for width in (8, 9, 10):
                e = edits + abs(width - 9)
                if j + width in points and e <= 5 and j + width <= b:
                    step[j + width, e] += q
        states = step
    return {i: x for (p, i), x in sorted(states.items()) if p == b}


def best_prefix(t, points, j):
    if j in points:
        return "literal"
    if j > 0 and j - 1 in points and t[j - 1] == "و":
        return "waw"
    return "inside"


def go(paths, prior):
    sources = bank(paths[0], prior)
    keys = changes(sources)

    def make():
        return dict(
            counts={
                tag: Counter()
                for tag in [
                    "letters",
                    "word_ends",
                    "word_cut",
                    "waw_cut",
                    "regular",
                    "near",
                    "embedded",
                ]
            },
            cuts=Counter(),
            records=[],
            examples=[],
        )

    out = {s: {n: make() for n in (3, 9)} for s in ORDER}
    for k, w, at in books(paths):
        t = "".join(w)
        offsets = None
        for j, h, s, gap, n, d in candidates(t, keys):
            if offsets is None:
                offsets = [0, *accumulate(map(len, w))]
                points = set(offsets)
            a = j + h
            b = a + gap
            end = j + 19 + gap
            idx = bisect_right(offsets, j) - 1
            last = bisect_left(offsets, end) - 1
            tag = best_prefix(t, points, j)
            whole = tag != "inside" and end in points
            ins = whole and a in points and b in points
            source = any(h in q for _, q in sources[s])
            z = out[k[:2]][n]
            c = z["counts"]
            c["letters"][d] += 1
            z["cuts"][h] += 1
            if whole:
                c["word_ends"][d] += 1
            if not ins:
                # Keep a control if the inserted text still has a clear repeated address.
                if t[a:b].count("اياك") >= n:
                    c["embedded"][d] += 1
                    if len(z["examples"]) < 10:
                        z["examples"].append(
                            [k, *at(idx), j - offsets[idx] + 1, h, d, sources[s][0][0]]
                        )
                continue
            if source:
                c["word_cut" if tag == "literal" else "waw_cut"][d] += 1
            p = ways(points, a, b, n)
            if p:
                c["near"][d] += 1
                if 0 in p:
                    c["regular"][d] += 1
            i, u = bisect_left(offsets, a), bisect_left(offsets, b)
            v = w[i:u]
            z["records"].append(
                dict(
                    loc=[k, *at(idx)],
                    last=at(last),
                    start=tag,
                    length=gap,
                    delta=d,
                    source_cut=source,
                    sources=[r for r, _ in sources[s]],
                    cut=h,
                    words=len(v),
                    way_counts=p,
                    starts=v[:2],
                    ends=v[-2:],
                    most_common=Counter(v).most_common(1),
                    same_alternate=len(v) == 2 * n and len(set(v[::2])) == 1,
                    near=window(w, idx, last + 1),
                )
            )
    for k, p in out.items():
        for n, z in p.items():
            print(
                k,
                n,
                len(z["records"]),
                [(a, sum(b.values())) for a, b in z["counts"].items() if b],
            )
    assert sum(sum(p[9]["counts"]["letters"][d] for p in out.values()) for d in [0]) == 178
    return out


if __name__ == "__main__":
    write(go(sys.argv[1:4], sys.argv[4]), sys.argv[5])
