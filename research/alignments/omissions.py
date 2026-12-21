"""Where does a shorter list preserve all but one interior word of a longer one?"""

from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from itertools import product
import sys

from chart import BY_WORD, TARGET, FIRST, connected, path, in_order
from greatest import SIX, SEVEN, BLOCK
from six_orders import sets
from nineteen_titles import segments, STOP
from sentences import stable, save
from materials import family
from two_scales import num

LABELS = ["BB", "BH", "AB", "Q"]
HOLD = BLOCK | {family("BB00016")}
EXPOSED = tuple(map(frozenset, (SIX, SEVEN)))
RULES = ("penult", "fixed", "member", "second", "shape", "joint")


def digest(t):
    return stable(" ".join(t))


def rows_for(corpus):
    result = defaultdict(list)
    for k, n, t in corpus:
        if "ال" in t:
            w = t.split()
            for i, seq in segments(w, STOP):
                result[seq].append((k, n, i + 1))
    return result


def address_list(t):
    if len(set(t)) == len(t) and all(w in BY_WORD for w in t):
        return tuple(BY_WORD[w] for w in t)


def wordsums(t):
    return [num(w[2:]) for w in t]


def selection(t, interior=True):
    z = address_list(t)
    vals = wordsums(t)
    options = {key: [] for key in RULES}
    for j in range(1, len(t) - 1) if interior else range(len(t)):
        v = vals[:j] + vals[j + 1 :]
        total = sum(v)
        small = z[:j] + z[j + 1 :] if z else None
        pen = total == v[-2] * len(v)
        shape = bool(small and connected(small))
        for k, rule in zip(
            RULES,
            (
                pen,
                total == 111 * len(v),
                total in {x * len(v) for x in v},
                j == 1,
                shape,
                pen and shape,
            ),
        ):
            if rule:
                options[k].append(j + 1)
    return options


def clean(raw):
    results = {}
    for t, loc in raw.items():
        if len(set(t)) != len(t) or len(t) > 19 or frozenset(t) in EXPOSED:
            continue
        take = [z for z in loc if family(z[0]) not in HOLD]
        if take:
            results[t] = take
    return results


def observed(left, right):
    # A link is an ordered pair of distinct strings, not an occurrence pair.
    hits = []
    for t, a in left.items():
        if not 4 <= len(t) <= 19:
            continue
        for j in range(1, len(t) - 1):
            small = t[:j] + t[j + 1 :]
            if small not in right:
                continue
            b = right[small]
            num_pairs = sum(k != q for (k, n, i), (q, m, x) in product(a, b))
            if num_pairs:
                hits.append(
                    dict(
                        key=digest(t),
                        length=len(t),
                        after=digest(small),
                        long=a,
                        short=b,
                        sites=num_pairs,
                        position=j + 1,
                        distinct_family=any(
                            family(u[0]) != family(v[0]) for u, v in product(a, b)
                        ),
                        chart=bool(address_list(t)),
                        values=wordsums(t),
                        predict=selection(t),
                    )
                )
    return hits


def poisson(scores, k):
    # Coefficients of the product of (m - 1 + x), with m possible deletions.
    mass = [1]
    for z in scores:
        new = [0] * (len(mass) + 1)
        for i, v in enumerate(mass):
            new[i] += (z["length"] - 3) * v
            new[i + 1] += v
        mass = new
    tail = Fraction(sum(mass[k:]), sum(mass))
    return dict(
        expect=sum(1 / (z["length"] - 2) for z in scores),
        upper=float(tail),
        ratio=[tail.numerator, tail.denominator],
    )


def evaluate(a):
    unique = {}
    for x in a:
        unique.setdefault((x["key"], x["position"]), x)
    cases = list(unique.values())
    by_long = Counter(x["key"] for x in cases)
    out = {}
    for desc, z in (
        ("every", cases),
        ("unambiguous", [v for v in cases if by_long[v["key"]] == 1]),
    ):
        score = {}
        for key in RULES:
            q = [e for e in z if e["chart"] or key not in ("shape", "joint")]
            choices = [e for e in q if len(e["predict"][key]) == 1]
            good = sum(e["predict"][key][0] == e["position"] for e in choices)
            score[key] = dict(
                eligible=len(q),
                hits=good,
                miss=len(choices) - good,
                silent=len(q) - len(choices),
                ambiguous=sum(len(e["predict"][key]) > 1 for e in q),
                baseline=poisson(choices, good)
                if desc == "unambiguous" and choices
                else None,
            )
        out[desc] = dict(
            n=len(z),
            by_length=dict(sorted(Counter(e["length"] for e in z).items())),
            scores=score,
        )
    return out


def features(t):
    v = wordsums(t)
    total = sum(v)
    w = address_list(t)
    assert w
    conn = connected(w)
    mean = total == len(v) * v[-2]
    return dict(
        connected=conn,
        path=path(w),
        sum666=total == 666,
        penult=mean,
        member=total in [x * len(v) for x in v],
        both=conn and total == 666,
        joint=conn and mean,
        ordered=all(in_order(w)),
    )


def snap(records):
    stats = {}
    for mode in ("full", "windows"):
        by_length = {}
        for length in (6, 7):
            seen = defaultdict(list)
            for long, uses in records.items():
                if len(long) < length or (mode == "full" and len(long) != length):
                    continue
                for j in range(len(long) + 1 - length):
                    seq = long[j : j + length]
                    if not address_list(seq):
                        continue
                    seen[seq].extend([[k, n, at + j] for k, n, at in uses])
            used = {}
            for seq, sites in seen.items():
                key = digest(seq)
                used[key] = dict(
                    addresses=address_list(seq),
                    loc=sites,
                    same_set=frozenset(seq) in EXPOSED,
                    keep=[
                        z
                        for z in sites
                        if family(z[0]) not in HOLD and frozenset(seq) not in EXPOSED
                    ],
                    tests=features(seq),
                    omit=selection(seq) if length == 7 else {},
                )
            by_length[length] = used
        stats[mode] = by_length
    general = defaultdict(Counter)
    for t, sites in records.items():
        # All maximal runs of at least three words, with unique addresses.
        p = address_list(t)
        if p:
            record = general[len(p)]
            record["types"] += 1
            record["neighbor_steps"] += sum(in_order(p))
            record["steps"] += len(p) - 1
            record["in_order"] += int(all(in_order(p)))
            record["connected"] += int(connected(p))
            record["tokens"] += len(sites)
    return dict(by_mode=stats, general=general)


def smaller(t, idx):
    return t[: idx - 1] + t[idx:]


def seven_check(records, fresh):
    available = {}
    for lab, rr in fresh.items():
        for words, sites in rr.items():
            if len(words) == 6:
                available.setdefault(digest(words), []).extend(sites)
    ans = []
    for lab, snapshot in records.items():
        for k, case in snapshot["by_mode"]["windows"][7].items():
            if not case["keep"]:
                continue
            names = {p: w for w, p in BY_WORD.items()}
            words = tuple(names[i] for i in case["addresses"])
            for rule, idx in case["omit"].items():
                if len(idx) != 1:
                    continue
                loc = {p[0] for p in case["keep"]}
                after = digest(smaller(words, idx[0]))
                hits = [
                    z for z in available.get(after, []) if any(o != z[0] for o in loc)
                ]
                ans.append(
                    dict(
                        lab=lab,
                        key=k,
                        rule=rule,
                        position=idx[0],
                        after=after,
                        hits=hits,
                    )
                )
    return ans


def validate():
    assert selection(SEVEN)["joint"] == [2]
    assert selection(SEVEN)["shape"] == [2]
    assert selection(SEVEN)["penult"] == [2]
    assert address_list(SIX) == TARGET and address_list(SEVEN) == FIRST
    assert not address_list(SIX + SIX[:1])
    left = {SEVEN: [("A", 1, 1)]}
    right = {SIX: [("B", 2, 1)]}
    assert (
        evaluate(observed(left, right))["unambiguous"]["scores"]["joint"]["hits"] == 1
    )
    assert not observed(left, {SIX: [("A", 3, 8)]})
    assert not observed(left, {SEVEN[1:]: [("B", 1, 1)]})
    wrong = {smaller(SEVEN, 3): [("C", 3, 1)]}
    assert (
        evaluate(observed(left, wrong))["unambiguous"]["scores"]["penult"]["miss"] == 1
    )
    assert not evaluate(observed(left, {**wrong, **right}))["unambiguous"]["n"]
    assert not clean(left) and not clean(right)
    assert abs(poisson([{"length": 4}, {"length": 4}], 1)["upper"] - 0.75) < 1e-12


def run(folder, original, related, path):
    validate()
    raw = {
        label: rows_for(rows)
        for label, rows in sets(folder, original, related, path)
        if label in LABELS
    }
    clean_lists = {label: clean(rr) for label, rr in raw.items()}
    groups = {name: snap(d) for name, d in raw.items()}
    links = {
        f"{a}-{b}": observed(clean_lists[a], clean_lists[b])
        for a, b in product(LABELS, repeat=2)
    }
    bb_bh = [
        v
        for key, vs in links.items()
        if set(key.split("-")) <= {"BB", "BH"}
        for v in vs
    ]
    tests = {
        "primary": evaluate([x for x in links["BB-BH"] if x["length"] == 7]),
        "bb_bh": evaluate(bb_bh),
        "other": evaluate(
            [
                v
                for key, vs in links.items()
                if not set(key.split("-")) <= {"BB", "BH"}
                for v in vs
            ]
        ),
        "unrelated": evaluate([x for x in bb_bh if x["distinct_family"]]),
        **{k: evaluate(v) for k, v in links.items()},
    }
    return dict(
        original=dict(interior=selection(SEVEN), every=selection(SEVEN, False)),
        series=groups,
        links=links,
        tests=tests,
        continuations=seven_check(groups, clean_lists),
    )


if __name__ == "__main__":
    save(Path(sys.argv[5]) / "omissions.json.gz", run(*sys.argv[1:5]))
