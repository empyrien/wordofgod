"""A graph on the Báb's numbered addresses. No drawing is assumed."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product
from pathlib import Path
import sys

from greatest import SEVEN, SIX
from sentences import save
from materials import load
from two_scales import num

# Positive linear addresses 1..361 in row-major order.
SOURCE = load(Path(__file__).resolve().parents[1] / "last-gate/key.json")
WORD = {19 * (u - 1) + g: w for u, g, p, w, *_ in SOURCE["chart"]}
WHERE = defaultdict(list)
for i, w in WORD.items():
    WHERE[w].append(i)
UNIQUE = {i for i, w in WORD.items() if len(WHERE[w]) == 1}
BY_WORD = {"ال" + WORD[i]: i for i in UNIQUE}
VALUE = {i: num(w) for i, w in WORD.items()}
TARGET = tuple(BY_WORD[w] for w in SIX)
FIRST = tuple(BY_WORD[w] for w in SEVEN)
ENDING = set(TARGET[-2:])
RULES = ("exact", "four", "any")


def point(i):
    return ((i - 1) // 19 + 1, (i - 1) % 19 + 1)


def address(u, g):
    return 19 * (u - 1) + g


def neighborhood(i):
    x, y = point(i)
    return frozenset(
        address(u, g)
        for u, g in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        if 1 <= u <= 19 and 1 <= g <= 19
    )


NBR = {i: neighborhood(i) for i in WORD}


def components(t):
    pending = set(t)
    groups = []
    while pending:
        head = pending.pop()
        group = {head}
        todo = [head]
        while todo:
            i = todo.pop()
            near = NBR[i] & pending
            pending.difference_update(near)
            group.update(near)
            todo.extend(near)
        groups.append(sorted(group))
    return sorted(groups)


def connected(t):
    return len(components(t)) == 1


def path(t):
    cells = set(t)
    degree = sorted(len(NBR[i] & cells) for i in cells)
    return degree == [1, 1] + [2] * (len(t) - 2) and connected(cells)


def in_order(t):
    return [int(b in NBR[a]) for a, b in zip(t, t[1:])]


def longest(s):
    def extend(x, over):
        return 1 + max((extend(y, over - {y}) for y in NBR[x] & over), default=0)

    return max(extend(i, set(s) - {i}) for i in s)


def eligible(t, mode):
    # The failed four-letter comparison is retained for calibration.
    if mode == "any":
        return True
    if not all(WORD[i].startswith("ا") for i in t):
        return False
    return sorted(len(WORD[i]) for i in t) == (
        [3, 3] + [4] * (len(t) - 2) if mode == "exact" else [4] * len(t)
    )


def signature(t):
    # All translations, axis reversals and quarter turns have the same signature.
    pts = [point(i) for i in t]

    def shift(seq):
        u = min(x for x, y in seq)
        v = min(y for x, y in seq)
        return tuple(sorted((x - u, y - v) for x, y in seq))

    return min(
        shift([(x * a, y * b) if not swap else (y * a, x * b) for x, y in pts])
        for a, b, swap in product((1, -1), (1, -1), (False, True))
    )


REFERENCE = signature(TARGET)


def build(pool, n):
    """Connected sets by adjoining a neighbor. Deduplicate at each size."""
    levels = {frozenset([p]) for p in pool}
    for _ in range(1, n):
        levels = {
            s | {j}
            for s in levels
            for j in (frozenset.union(*(NBR[i] for i in s)) & pool) - s
        }
    return levels


def corner(t):
    known = set(t)
    r = []
    for x in range(1, 19):
        for y in range(1, 19):
            sq = {address(x + dx, y + dy) for dx, dy in product(range(2), repeat=2)}
            gap = sq - known
            if len(gap) == 1:
                r.extend(gap)
    return sorted(r)


def fixed(t):
    adj = in_order(t)
    scores = Counter(sum(in_order(p)) for p in permutations(t))
    ways = [list(p) for p in permutations(t) if all(in_order(p))]
    return dict(
        addresses=list(t),
        coordinates=[point(i) for i in t],
        components=components(t),
        degrees=[len(NBR[i] & set(t)) for i in t],
        sum=sum(VALUE[i] for i in t),
        steps=adj,
        paths=ways,
        longest=longest(t),
        permutations=dict(sorted(scores.items())),
        corners=corner(t),
    )


def article_index():
    desired = sorted(set(FIRST) | set(corner(TARGET)))
    data = SOURCE["comparison"]["rows"]
    info = {}
    for i in desired:
        matches = [[p, w] for p, u, g, w, *_ in data if i == address(u, g)]
        word = WORD[i]
        info[i] = dict(
            expected=word,
            coordinate=point(i),
            primary_paragraph=46 + 20 * (point(i)[0] - 1) + point(i)[1],
            observed=matches,
            exact=sum(w == word for p, w in matches),
        )
    return info


def list_order(t):
    found = [WHERE[k[2:]] for k in t]
    choices = []
    for path0 in product(*found):
        steps = [(y - x) % 361 for x, y in zip(path0, path0[1:])]
        choices.append(
            dict(
                places=path0,
                increasing=list(path0) == sorted(path0),
                decreasing=list(path0) == sorted(path0, reverse=True),
                steps=steps,
                uniform=len(set(steps)) == 1,
            )
        )
    return choices


def features(t):
    v = [VALUE[i] for i in t]
    total = sum(v)
    n = len(t)
    return dict(
        connected=connected(t),
        simple=path(t),
        same=signature(t) == REFERENCE,
        sum666=total == 666,
        mean_member=any(z * n == total for z in v),
        endings=ENDING <= set(t),
        both=connected(t) and total == 666,
    )


def rotations():
    results = []
    for a, b in product(range(19), repeat=2):
        row = tuple(
            address(u, 1 + (g - 1 + (a if u == 1 else b)) % 19)
            for u, g in map(point, TARGET)
        )
        # Rotate the locations while holding the words and their values fixed.
        results.append(
            dict(
                shift=[a, b],
                cells=row,
                connected=connected(row),
                simple=path(row),
                same=signature(row) == REFERENCE,
                actual_order=sum(in_order(row)),
            )
        )
    return results


def chart_wide():
    all6 = build(UNIQUE, 6)
    result = {}
    counts = {"connected", "simple", "same", "sum666", "mean_member", "endings"}
    for mode in RULES:
        result[mode] = dict(tally=Counter(), sum_hits=[], same_hits=[])
    for ss in sorted(tuple(sorted(s)) for s in all6):
        vals = features(ss)
        assert vals["connected"]
        feats = sorted(name for name in counts if vals[name])
        for mode in RULES:
            if not eligible(ss, mode):
                continue
            info = result[mode]
            for j in range(1, len(feats) + 1):
                info["tally"].update("+".join(f) for f in combinations(feats, j))
            if vals["sum666"]:
                info["sum_hits"].append(ss)
            if vals["same"]:
                info["same_hits"].append(ss)
    return result


@lru_cache(None)
def flags(t):
    """Bits for connected, simple, sum, connected and sum, simple and sum."""
    n = sum(VALUE[i] for i in t) == 666
    c = connected(t)
    p = c and path(t)
    return 1 * c + 2 * p + 4 * n + 8 * (c and n) + 16 * (p and n)


def examine():
    # Six or seven distinct, uniquely addressed title spellings from the first
    # two units. Use each sequence once as a set, before choosing any omission.
    a = sorted(i for i in UNIQUE if i <= 19)
    b = sorted(i for i in UNIQUE if 20 <= i <= 38)
    d = defaultdict(Counter)
    for left in combinations(a, 4):
        lm = ["any"]
        if eligible(left, "exact"):
            lm.append("exact")
        if eligible(left, "four"):
            lm.append("four")
        for width in (2, 3):
            for right in combinations(b, width):
                t = left + right
                modes = lm if eligible(right, "four") else ("any",)
                if width == 2:
                    code = flags(t)
                else:
                    # Each property can be supplied by any deletion. The
                    # conjunction bits require the same deletion throughout.
                    code = 0
                    for i in range(7):
                        code |= flags(t[:i] + t[i + 1 :])
                for m in modes:
                    d[m, width + 4, "all"][code] += 1
                    if ENDING.issubset(t):
                        d[m, width + 4, "end"][code] += 1
    flags.cache_clear()
    answer = {}
    for m, n, f in product(RULES, (6, 7), ("all", "end")):
        cur = d[m, n, f]
        row = {"n": sum(cur.values()), "codes": dict(sorted(cur.items()))}
        for j, feat in enumerate(("connected", "simple", "sum666", "joint", "path666")):
            row[feat] = sum(v for code, v in cur.items() if code & 2**j)
        answer[f"{m}-{n}-{f}"] = row
    return answer


def validate():
    assert len(WORD) == 361 and set(WORD) == set(range(1, 362))
    assert set(FIRST) - set(TARGET) == {23} and sum(VALUE[i] for i in TARGET) == 666
    assert 20 not in NBR[19]
    assert all(a in NBR[b] for b, xx in NBR.items() for a in xx)
    assert eligible(TARGET, "exact") and not eligible(TARGET, "four")
    test = {address(i, j) for i in range(1, 4) for j in range(1, 5)}
    for width in (2, 3, 5, 6):
        assert build(test, width) == {
            frozenset(s) for s in combinations(test, width) if connected(s)
        }
    assert path(TARGET) and not path(FIRST) and not connected(FIRST)
    assert signature(TARGET) == signature(
        tuple(address(4 + b, 8 - a) for a, b in map(point, TARGET))
    )
    assert len(fixed(TARGET)["paths"]) == 2


def run():
    validate()
    return dict(
        numbers=article_index(),
        seven=fixed(FIRST),
        six=fixed(TARGET),
        omissions=[
            dict(omitted=FIRST[j], **fixed(FIRST[:j] + FIRST[j + 1 :]))
            for j in range(7)
        ],
        reading={"six": list_order(SIX), "seven": list_order(SEVEN)},
        rotations=rotations(),
        chart=chart_wide(),
        rows=examine(),
    )


if __name__ == "__main__":
    save(Path(sys.argv[1]) / "chart.json.gz", run())
