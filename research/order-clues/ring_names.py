"""Circle name readings. All edit neighbors, exact assignment, parallel searches."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations
from math import factorial
from pathlib import Path
import json, sys

from stage import read
from positions import val
from partners import alpha, ab

TARGETS = [
    ("ضاد", "ضار", 1001),
    ("منجم", "منعم", 200),
    ("ظهور", "طهور", 220),
    ("كبير", "كبر", 222),
]
CHAIN = "ودود حبيب منعم بر طهور كبر".split()
OUTER = "مظلل ضار عظم".split()
FORMS = {a: b for a, b, _ in TARGETS}


def options(w):
    for i in range(len(w) + 1):
        if i < len(w):
            yield w[:i] + w[i + 1 :]
        for c in alpha:
            yield w[:i] + c + w[i:]
            if i < len(w):
                yield w[:i] + c + w[i + 1 :]


def points(w):
    # See letter-points/pointing.py. Only one letter may change in this test.
    result = {w}
    for i, s in enumerate(w):
        families = "جحخ دذ رز سش صض طظ عغ ".split() + (
            "بتث".split() if i + 1 == len(w) else "بتثني فق".split()
        )
        for family in families:
            if s in family:
                result.update(w[:i] + c + w[i + 1 :] for c in family)
    return result


@lru_cache(None)
def costs(word, maximum):
    # Cost of changing first i characters of word to *any* abjad string
    # worth n, allowing substitutions and insertions/deletions at cost 1.
    # Minimum over final operation. ab(c)>0 guarantees acyclic traversal.
    nums = [ab[c] for c in alpha]
    prev = [0]
    for j in range(1, maximum + 1):
        prev.append(1 + min(prev[j - u] for u in nums if u <= j))
    for i, c in enumerate(word):
        row = [i + 1]
        v = ab[c]
        for n in range(1, maximum + 1):
            y = prev[n] + 1
            if n >= v:
                y = min(y, prev[n - v])
            for u in nums:
                if u > n:
                    break
                if row[n - u] + 1 < y:
                    y = row[n - u] + 1
                if prev[n - u] + 1 < y:
                    y = prev[n - u] + 1
            row.append(y)
        prev = row
    return prev


def assign(terms, goal):
    n = len(terms)
    assert len(goal) == n
    matrix = [[costs(s, max(goal))[v] for v in goal] for s in terms]
    for s, row in zip(terms, matrix):
        a = set(map(val, options(s)))
        assert [x == 0 for x in row] == [val(s) == v for v in goal]
        assert [x <= 1 for x in row] == [v in a for v in goal]

    # Exact multiplicities. Targets are indexed, including any repeats.
    def score(p):
        a = [r[j] for r, j in zip(matrix, p)]
        return (a.count(0), sum(x <= 1 for x in a), sum(a))

    current = score(range(n))
    layer = {0: Counter({(0, 0, 0): 1})}
    for row in matrix:
        nextlayer = defaultdict(Counter)
        for mask, h in layer.items():
            for i, v in enumerate(row):
                if (mask >> i) & 1:
                    continue
                out = nextlayer[mask | (1 << i)]
                for (exact, weak, cost), ways in h.items():
                    out[exact + (v == 0), weak + (v <= 1), cost + v] += ways
        layer = nextlayer
    hist = layer[(1 << n) - 1]
    if n <= 6:
        assert hist == Counter(score(p) for p in permutations(range(n)))
    assert sum(hist.values()) == factorial(n)

    def summarize(i):
        a = Counter()
        for k, v in hist.items():
            a[k[i]] += v
        best = (max if i < 2 else min)(a)
        at_least = sum(v for k, v in a.items() if (k >= current[i] if i < 2 else k <= current[i]))
        return dict(
            original=current[i], best=best, at_least=at_least, optimal=a[best], histogram=dict(a)
        )

    return dict(
        indexed_orders=factorial(n),
        values=goal,
        distance_matrix=matrix,
        exact=summarize(0),
        within_one=summarize(1),
        total_edits=summarize(2),
        simultaneous=sum(
            v
            for (a, b, c), v in hist.items()
            if a >= current[0] and b >= current[1] and c <= current[2]
        ),
    )


def candidate_grid(rows):
    out = []
    for row in rows:
        for i, (word, num) in enumerate(zip(row["terms"], row["constructed"]), 1):
            a = sorted(s for s in set(options(word)) if val(s) == num)
            out.append(
                dict(
                    row=len(row["terms"]),
                    slot=i,
                    term=word,
                    expected=num,
                    neighbors=a,
                    point_only=sorted(set(a) & points(word)),
                )
            )
    return out


def phrases():
    def variants(vals):
        for i in range(len(vals) - 1):
            yield " ".join(vals[i : i + 2])
            if i + 2 < len(vals):
                yield " ".join(vals[i : i + 3])
        yield " ".join(vals)

    lib = set()
    for seq in [CHAIN, OUTER]:
        lib.update(variants(seq))
        lib.update(variants([{w: s for s, w, _ in TARGETS}.get(o, o) for o in seq]))
    return sorted(lib)


def checks(caches, grid, proof):
    lex = {x for row in grid for x in row["neighbors"]} | set(FORMS) | set(FORMS.values())
    pats = phrases()
    roots = set(" ".join(pats).split()) | lex
    lookup = {
        p + s: s
        for s in sorted(roots)
        for p in ("", "و", "ال", "وال", "يا", "ويا", "ياال", "وياال")
    }
    # Exact word takes precedence over a split. Keep both if needed instead
    # of relying on a unique mapping of prefixed words.
    allowed = defaultdict(set)
    for s in sorted(roots):
        for p in ("", "و", "ال", "وال", "يا", "ويا", "ياال", "وياال"):
            allowed[p + s].add(s)
    assert set(lookup) == set(allowed)
    triggers = defaultdict(list)
    for phrase in pats:
        t = phrase.split()
        triggers[t[0]].append((t, phrase))
    freq = defaultdict(lambda: defaultdict(Counter))
    examples = defaultdict(lambda: defaultdict(list))
    matches = defaultdict(lambda: defaultdict(list))
    for cache in caches:
        for k, i, t in read(cache):
            if k == "BB00047":
                continue
            a = k[:2]
            w = t.split()
            if not any(u in lookup for u in w):
                continue

            def voc(n):
                return 0 <= n < len(w) and (
                    w[n].startswith(("يا", "ويا")) or (n > 0 and w[n - 1] in ("يا", "ويا"))
                )

            for j, x in enumerate(w):
                if x not in lookup:
                    continue
                for root in sorted(allowed[x]):
                    if root in lex:
                        ct = freq[a][root]
                        ct["affixed"] += 1
                        if x == root:
                            ct["bare"] += 1
                        if voc(j):
                            ct["vocative"] += 1
                            # literal vocative marker before this and also a
                            # different word within three places either way
                            if any(
                                n != j
                                and 0 <= n < len(w)
                                and w[n] not in ("يا", "ويا", "و")
                                and voc(n)
                                for n in range(j - 3, j + 4)
                            ):
                                ct["list"] += 1
                                z = examples[a][root]
                                if len(z) < 4:
                                    z.append([k, i, j + 1])
                    for seq, key in triggers.get(root, []):
                        end = j
                        for expected in seq[1:]:
                            end += 1
                            if end < len(w) and w[end] == "و":
                                end += 1
                            if end < len(w) and w[end] in ("يا", "ويا"):
                                end += 1
                            if end == len(w) or expected not in allowed.get(w[end], ()):
                                break
                        else:
                            true = w[j : end + 1] == seq
                            matches[a][key].append([k, i, j + 1, true])
                            if proof:
                                print(
                                    k,
                                    i,
                                    j + 1,
                                    key,
                                    true,
                                    " ".join(w[max(0, j - 4) : end + 5]),
                                    file=proof,
                                )
    table = {}
    for a in ("BB", "BH", "AB"):
        table[a] = dict(
            freq={s: dict(freq[a][s]) for s in sorted(lex)},
            list_examples=examples[a],
            totals={
                s: [sum(int(m[-1]) for m in matches[a][s]), len(matches[a][s])] for s in pats
            },
            locations={s: v for s, v in matches[a].items() if len(v) <= 50},
        )
    return table


if __name__ == "__main__":
    rows = json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))["names"]
    proof = open(sys.argv[5], "w", encoding="utf8") if len(sys.argv) > 5 else None
    g = candidate_grid(rows)
    score = {
        str(len(row["terms"])) + "_" + key: assign(row["terms"], row[key])
        for key in ["constructed", "written"]
        for row in rows
    }
    res = dict(grid=g, assignment=score, sources=checks(sys.argv[2:4], g, proof))
    Path(sys.argv[4]).write_text(
        json.dumps(res, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf8"
    )
