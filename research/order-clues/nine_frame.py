"""Census of a repeated address and a test of the 81-letter insertion elsewhere.
All offsets written to reports are 1-based except gap lengths and cut widths.
"""

import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import groupby, accumulate
from hashlib import sha256

from verbs import rows
from positions import val
from stage import normalize
from number_lookup import table, write
from circle_text import printlist, ALT, joined, conjunctions
from verify_100 import PAIRS, TEXT, ACTIONS, VERSE, inspect, weight

SOURCE = "BB00299"
ORDER = ("BB", "BH", "AB", "IT")
ADDRESSES = ("اياك", "واياك")


def books(paths):
    seen = set()
    for k, b in groupby(rows(*paths), key=lambda row: row[1]):
        assert k not in seen
        seen.add(k)
        nums = []
        words = []
        pos = []
        for _, _, n, w in b:
            nums.append(n)
            pos.append(len(words))
            words.extend(w)

        def at(j):
            if not 0 <= j < len(words):
                raise ValueError("word offset")
            p = bisect_right(pos, j) - 1
            return nums[p], j - pos[p] + 1

        yield k, words, at


def paired(w, i):
    if w[i] not in ADDRESSES or i + 1 >= len(w):
        return 0
    j = i + 2
    while j + 1 < len(w) and w[j] == "واياك":
        j += 2
    return (j - i) // 2


def form(t):
    return len(t) == 4 and t.startswith("ن")


def window(w, i, j):
    # Deliberately keep only a little diagnostic context in the public report.
    return [w[max(0, i - 2) : i], w[j : j + 2]]


def addresses(k, w, at, out):
    counts = out["counts"]
    is_source = k == SOURCE
    for j, t in enumerate(w):
        if t not in ADDRESSES or j + 1 >= len(w):
            continue
        counts["address_tokens"] += 1
        if w[j + 1] == "نعبد":
            for s in range(j + 2, min(j + 123, len(w) - 1)):
                if w[s : s + 2] != ["واياك", "نستعين"]:
                    continue
                between = w[j + 2 : s]
                d = len(between)
                counts["paired_endpoints"] += 1
                if not d:
                    counts["adjacent"] += 1
                exact = d % 2 == 0 and 2 <= d <= 80 and set(between[::2]) == {"واياك"}
                a = between[1::2]
                if exact:
                    counts["insertion"] += 1
                if d or at(j)[0] != at(s + 1)[0] or t.startswith("و"):
                    out["references"].append(
                        dict(
                            loc=[k, *at(j)],
                            last=at(s + 1),
                            gap=d,
                            joined=t.startswith("و"),
                            single_pairs=exact,
                            all_nine=exact and len(a) == 9 and all(len(z) == 4 for z in a),
                            prediction=exact and tuple(a) == ACTIONS,
                            same_middle=exact and len(a) == 9 and a[4] == ACTIONS[4],
                            near=window(w, j, s + 2),
                        )
                    )
                else:
                    out["plain"].append([k, *at(j)])
        n = paired(w, j)
        if n < 2:
            continue
        if j >= 2 and w[j - 2] in ADDRESSES and t == "واياك":
            continue
        out["runs"][n] += 1
        z = j + 2 * n
        a = w[j + 1 : z : 2]
        if n >= 3:
            out["long"].append(
                dict(
                    loc=[k, *at(j)],
                    last=at(z - 1),
                    n=n,
                    first=t,
                    actions=a if len(a) < 26 else a[:8] + ["…"] + a[-2:],
                    width_9=sum(len(x) == 4 for x in a[1:]),
                    near=window(w, j, z),
                )
            )
        for h in range(n - 8):
            q = a[h : h + 9]
            if all(len(v) == 4 for v in q) and (h or t == "واياك"):
                counts["nine_nine"] += 1
                out["nine"].append(
                    [k, *at(j + 2 * h), q == list(ACTIONS), all(map(form, q)), is_source]
                )
        if n >= 6:
            u = a[-5:-1]
            m = all(map(form, u))
            v = (
                sum(val(x[-3:]) for x in u)
                if all(len(x) >= 3 and val(x) > 0 for x in u)
                else None
            )
            p = 3 * val(t + a[0])
            out["ratio"].append(
                dict(loc=[k, *at(j)], strict=m, variable=v, predicted=p, match=v == p)
            )
        if is_source and at(j) == (59, 3):
            assert at(j - 2) == (59, 1) and at(z - 1) == (59, 24)
            assert " ".join(w[j - 2 : z]) == TEXT
            assert w[j:z] == (" ".join(PAIRS[1:])).split()


def bank(cache, prior):
    groups = defaultdict(list)

    def add(tag, s):
        if len(joined(s)) == 19:
            groups[joined(s)].append((tag, list(accumulate(map(len, s.split())))[:-1]))

    for i, t in printlist(cache).items():
        add(f"pi{i:02}", t)
    for i, t in ALT.items():
        add(f"alt{i:02}", t)
    for i, _, t in table(prior):
        add(f"list{i:02}", conjunctions(normalize(t)))
    assert joined(VERSE) in groups
    return groups


def changes(bank):
    # With a 19-letter original and a cut inside it, one side always has >=10 letters.
    d = defaultdict(lambda: [set(), set()])
    for s in bank:
        d[s[:10]][0].add(s)
        d[s[-10:]][1].add(s)
    return [(seq, sorted(a), sorted(b)) for seq, (a, b) in sorted(d.items())]


def candidates(t, keys):
    for needle, prefix, suffix in keys:
        k = t.find(needle)
        while k >= 0:
            if k + 100 <= len(t):
                for s in prefix:
                    if t[k + 99] != s[-1]:
                        continue
                    for cut in range(10, 19):
                        if t.startswith(s[:cut], k) and t.startswith(s[cut:], k + cut + 81):
                            yield k, cut, s
            if k >= 90:
                start = k - 90
                for s in suffix:
                    if t[start] != s[0]:
                        continue
                    for cut in range(1, 10):
                        if t.startswith(s[:cut], start) and t.startswith(
                            s[cut:], start + cut + 81
                        ):
                            yield start, cut, s
            k = t.find(needle, k + 1)


def insertion(k, w, at, keys, sources, out):
    t = "".join(w)
    offsets = None
    for j, cut, s in candidates(t, keys):
        if offsets is None:
            offsets = [0, *accumulate(map(len, w))]
        a = bisect_right(offsets, j) - 1
        b = bisect_left(offsets, j + 100)

        def index(n):
            i = bisect_left(offsets, n)
            return i if offsets[i] == n else None

        u, v = index(j + cut), index(j + cut + 81)
        tips = index(j) is not None and index(j + 100) is not None
        inner = [index(j + cut + 9 * h) for h in range(10)]
        whole = tips and u is not None and v is not None
        source_words = any(cut in c for _, c in sources[s])
        width = whole and all(i is not None for i in inner)
        # For the secondary, count both single- and multi-word segments.
        # Also check a shared six-letter prefix without assuming any word split.
        pieces = [t[j + cut + h * 9 : j + cut + (h + 1) * 9] for h in range(9)]
        shared = len({p[:6] for p in pieces}) == 1
        pairs = width and all(y - x == 2 for x, y in zip(inner, inner[1:]))
        same = pairs and (len(set(w[u:v:2])) == 1 or shared)
        strict = (
            same
            and all(len(q) == 5 for q in w[u:v:2])
            and all(len(q) == 4 for q in w[u + 1 : v : 2])
        )
        out["transfer"].append(
            dict(
                loc=[k, *at(a)],
                letter=j - offsets[a] + 1,
                last=at(b - 1),
                sources=[r for r, _ in sources[s]],
                cut=cut,
                source_words=source_words,
                tips=tips,
                both_cuts=whole,
                nine_units=width,
                same_first6=shared,
                pairs=pairs,
                shared=same,
                strict=strict,
                primary=strict and source_words,
                secondary=width and source_words,
                near=window(w, a, b),
            )
        )
        out["cuts"][cut] += 1


def empty():
    return dict(
        counts=Counter(),
        references=[],
        plain=[],
        runs=Counter(),
        long=[],
        nine=[],
        ratio=[],
        transfer=[],
        cuts=Counter(),
    )


def run(paths, prior):
    data = bank(paths[0], prior)
    keys = changes(data)
    out = {s: empty() for s in ORDER}
    for k, w, at in books(paths):
        o = out[k[:2]]
        o["counts"]["works"] += 1
        o["counts"]["words"] += len(w)
        addresses(k, w, at, o)
        insertion(k, w, at, keys, data, o)
    assert any(x["loc"] == [SOURCE, 59, 3] and x["primary"] for x in out["BB"]["transfer"])
    assert any(x["loc"] == [SOURCE, 59, 3] and x["prediction"] for x in out["BB"]["references"])
    for s in ORDER:
        o = out[s]
        print(s, o["counts"], "runs", o["runs"])
        print(
            "all letters, full boundaries, nine units, primary",
            len(o["transfer"]),
            *[sum(x[n] for x in o["transfer"]) for n in ["both_cuts", "nine_units", "primary"]],
        )
    return dict(
        target=inspect(),
        sha256=sha256(TEXT.encode()).hexdigest(),
        action_sums=[weight(t) for t in ACTIONS],
        distinct_sources=len(data),
        sources=list(data.values()),
        reports=out,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
