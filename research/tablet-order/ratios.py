"""Exact ratios on title ordinals. Separate ordering constraints and words."""

from materials import LEX, save, load, val, family, documents, stable, holm
from profiles import groups
from language import nearby, packet
from refrain_factor import keys
from refrain_exact import vector
from collections import defaultdict, Counter
from fractions import Fraction
from math import gcd, lcm
from random import Random
from itertools import combinations
from functools import reduce
from pathlib import Path
import numpy as np
import sys

WORDS = sorted(LEX)
WID = {t: i for i, t in enumerate(WORDS)}
BAGS = [tuple(vector(t)) for t in WORDS]
VALUES = list(map(val, WORDS))
RULES = ["two", "hybrid", "three", "separate"]
POS = [
    (
        i,
        j,
        (i + 1) // gcd(i + 1, j + 1),
        (j + 1) // gcd(i + 1, j + 1),
        gcd(i + 1, j + 1),
    )
    for i, j in combinations(range(11), 2)
]
# Prefix by number of slots. Preserve ordinals when ignoring later recurrences.
INDEX = [[(i, j, a, b, d) for i, j, a, b, d in POS if j < n] for n in range(12)]


def inventory(info):
    return {
        k: (r["code"], tuple(tuple(WID[t] for t in run[4]) for run in r["runs"]))
        for k, r in sorted(info.items())
        if r["runs"] and r["code"] in ("Ara", "Per", "mixed")
    }


def substitutions(nums):
    d = defaultdict(list)
    for i, n in enumerate(nums):
        d[n].append(i)
    return tuple(
        tuple(j for j in d[n] if BAGS[i] != BAGS[j]) for i, n in enumerate(nums)
    )


def slots(rows, pooled=False, rand=None, extra=False):
    index = {}
    apart = {}
    seq = {}
    for k, (lang, runs) in rows.items():
        if rand and len(runs) > 1:
            runs = rand.sample(runs, len(runs))
        t = tuple(v for r in runs for v in r)[:11]
        code = "*" if pooled else lang
        if extra:
            run = tuple(n for n, r in enumerate(runs) for _ in r)[:11]
            seq[k] = (t, run)
        for i, j, a, b, d in INDEX[len(t)]:
            u = t[i]
            v = t[j]
            if u == v:
                continue
            key = code, a, b, u, v
            index.setdefault(key, {}).setdefault(d, []).append(k)
            if extra and run[i] != run[j] and t.index(u) == i and t.index(v) == j:
                apart.setdefault(key, {}).setdefault(d, []).append(k)
    return index, apart, seq


def cells(rows):
    for (a, ids), (b, others) in combinations(rows.items(), 2):
        g = gcd(a, b)
        p, q = a // g, b // g
        for x in ids:
            for y in others:
                if x < y:
                    yield (x, y, p, q)
                elif y < x:
                    yield (y, x, q, p)


def identical(index):
    out = set()
    for r in index.values():
        if len(r) > 1:
            out.update(cells(r))
    return out


def changed(index, extensions):
    out = set()
    for (c, i, j, u, v), rows in index.items():
        variants = [(s, v) for s in extensions[u] if s > u and s != v] + [
            (u, s) for s in extensions[v] if s > v and s != u
        ]
        for f, h in variants:
            other = index.get((c, i, j, f, h))
            if not other:
                continue
            for a, ids in rows.items():
                for b, others in other.items():
                    if a == b:
                        continue
                    g = gcd(a, b)
                    p, q = a // g, b // g
                    for x in ids:
                        for y in others:
                            if x < y:
                                out.add((x, y, p, q))
                            if x > y:
                                out.add((y, x, q, p))
    return out


def evidence(seq, e, method):
    x, y, p, q = e
    a, u = seq[x]
    b, v = seq[y]
    matches = []
    for m in range(1, min(len(a) // p, len(b) // q) + 1):
        i, j = p * m - 1, q * m - 1
        if a[i] == b[j] or (
            method == "hybrid"
            and VALUES[a[i]] == VALUES[b[j]]
            and BAGS[a[i]] != BAGS[b[j]]
        ):
            if method != "separate" or (a.index(a[i]) == i and b.index(b[j]) == j):
                matches.append((i + 1, j + 1, WORDS[a[i]], WORDS[b[j]]))
    if method in ("two", "three"):
        n = 3 if method == "three" else 2
        return matches if len({r[2] for r in matches}) >= n else []
    use = set()
    for z, w in combinations(matches, 2):
        i, j, x1, y1 = z
        l1, m, x2, y2 = w
        if x1 == x2 or y1 == y2:
            continue
        if (
            method == "separate" and u[i - 1] != u[l1 - 1] and v[j - 1] != v[m - 1]
        ) or (method == "hybrid" and (x1 == y1) != (x2 == y2)):
            use.update((z, w))
    return sorted(use)


def details(rows, pooled=False):
    idx, apart, seq = slots(rows, pooled, extra=True)
    base = identical(idx)
    edges = dict(
        two=base,
        hybrid=changed(idx, substitutions(VALUES)),
        three={e for e in base if evidence(seq, e, "three")},
        separate=identical(apart),
    )
    return edges, seq


def primitive(values):
    common = reduce(lcm, (v.denominator for v in values.values()))
    nums = {k: int(v * common) for k, v in values.items()}
    step = reduce(gcd, nums.values())
    return {k: v // step for k, v in nums.items()}


def scan(edges, full=False):
    # Columns p:q are the positions of the shared names in x:y, in lowest terms.
    # Hence s_y = s_x * p/q. Contradictory edges stay in the component.
    graph = defaultdict(list)
    for x, y, p, q in sorted(edges) if full else edges:
        graph[x].append((y, p, q))
        graph[y].append((x, q, p))
    seen = set()
    report = []
    longest = 0
    eligible = 0
    for root in graph:
        if root in seen:
            continue
        scale = {root: Fraction(1)}
        stack = [root]
        bad = None
        seen.add(root)
        while stack:
            x = stack.pop()
            for y, p, q in graph[x]:
                if y in seen:
                    if bad is None and scale[y] * q != scale[x] * p:
                        bad = [x, y, p, q]
                    continue
                seen.add(y)
                stack.append(y)
                if bad is None:
                    scale[y] = scale[x] * p / q
                else:
                    scale[y] = None
        n = len(scale)
        ok = bad is None and len(set(scale.values())) == n
        if ok:
            longest = max(longest, n)
            eligible += int(n >= 6)
        if not full:
            continue
        h = None if bad else primitive(scale)
        status = "inconsistent" if bad else "ordered" if ok else "tied"
        report.append(
            dict(
                n=n,
                status=status,
                first_conflict=bad,
                works=sorted(scale) if bad else sorted(scale, key=lambda k: (h[k], k)),
                integer_scale=h,
            )
        )
    if not full:
        return longest, eligible
    counts = Counter((x, y) for x, y, p, q in edges)
    result = dict(
        links=len(counts),
        constraints=len(edges),
        unique=sum(n == 1 for n in counts.values()),
        involved=len(graph),
        components=len(report),
        kinds=Counter(r["status"] for r in report),
        largest=max((r["n"] for r in report), default=0),
        longest=longest,
        six=eligible,
        fit19=sum(
            r["status"] == "ordered"
            and r["n"] >= 6
            and max(r["integer_scale"].values()) <= 19
            for r in report
        ),
    )
    return result, report


def audit(rows, pooled):
    edges, seq = details(rows, pooled)
    answer = {}
    ledger = {}
    for rule, E in edges.items():
        s, r = scan(E, True)
        assert (s["longest"], s["six"]) == scan(E)
        for e in E:
            assert evidence(seq, e, rule)
        answer[rule] = s
        ledger[rule] = dict(edges=sorted(E), components=r)
    return answer, ledger, seq


def tests(rows, n, seed, path, part):
    rng = Random(seed)
    xs = []
    substitutions1 = substitutions(VALUES)
    for t in range(n):
        idx, _, _ = slots(rows, rand=rng)
        a = scan(identical(idx))
        b = scan(changed(idx, substitutions1))
        xs.append([*a, *b])
        if t % 100 == 0:
            print(part, t, flush=True)
    alpha = keys(n, seed, True)
    v = alpha @ np.array(BAGS, dtype=np.int32).T
    assert v[0].tolist() == VALUES
    idx, _, _ = slots(rows)
    # Only names present in the index can affect a relation.
    used = {w for c, i, j, u, z in idx for w in (u, z)}
    saved = {}
    y = []
    for nums in v[1:]:
        use = substitutions(nums)
        tag = tuple((i, j) for i in used for j in use[i] if j in used and i < j)
        if tag not in saved:
            saved[tag] = scan(changed(idx, use))
        y.append(saved[tag])
    save(Path(path, f"proportions-{part}.json"), dict(order=xs, alphabet=y))


def calibrate(info):
    for part in ["explore", "reserve"]:
        rows = inventory({k: x for k, x in info.items() if x["part"] == part})
        for name, pooled in [("main", False), ("pooled", True)]:
            result, ledger, seq = audit(rows, pooled)
            if part == "explore" and pooled:
                pilot = load("pilot.json")["ratios"]
                assert (result["two"]["links"], result["two"]["unique"]) == (
                    pilot["matched"],
                    pilot["unique"],
                )
            print(
                part,
                name,
                [
                    (k, x["links"], x["largest"], x["longest"], x["six"])
                    for k, x in result.items()
                ],
                flush=True,
            )


def reading(D, seq, rule, component, edges, label):
    pin = component["works"]
    cursor = defaultdict(set)
    connections = []
    for e in edges:
        if e[0] not in pin:
            continue
        x, y, p, q = e
        assert y in pin
        hits = evidence(seq, e, rule)
        for i, j, u, v in hits:
            cursor[x].add(i)
            cursor[y].add(j)
            assert (
                component["integer_scale"][x] * i == component["integer_scale"][y] * j
            )
        connections.append([*e, hits])
    pos = {k: seq[k][1][min(cursor[k]) - 1] for k in pin}
    entry = dict(
        **component, connections=connections, run={k: i + 1 for k, i in pos.items()}
    )
    choices = []
    for direction in [1, -1]:
        z = []
        for k in pin:
            r = D[k].at(pos[k], direction)
            if r is None:
                break
            z.append(r)
        name = stable("/".join(pin + [str(direction)]))
        entry[str(direction)] = dict(
            prefix=len(z),
            id=name,
            loci=[loc[:-1] for loc in z],
            missing=[k for k in pin if not D[k].at(pos[k], direction)],
        )
        if len(z) < 6:
            continue
        size = 12 if len(z) >= 12 else 6
        x = z[:size]
        alt = [
            D[k].at(pos[k], 2 * direction) or D[k].at(pos[k], -direction)
            for k in pin[:size]
        ]
        role = "neighbor"
        if not all(alt):
            alt = x[::-1]
            role = "reversed"
        mix = [x[j + i - 1] for j in range(0, size, 6) for i in (3, 1, 5, 2, 6, 4)]
        trials = [
            (label + "/" + name, tag, loc)
            for tag, loc in [
                ("ordered", x),
                ("shuffled", mix),
                (role, alt),
                ("prose", nearby(D, x, size)),
            ]
        ]
        choices.append((-len(z), name, trials))
    return entry, choices


def compare(n, trial):
    series = [r[0] for r in trial]
    return dict(
        observed=n,
        mean=float(np.mean(series)),
        p=(1 + sum(x >= n for x in series)) / (1 + len(series)),
        ties=series.count(n),
        distribution=Counter(series),
        eligible=Counter(r[1] for r in trial),
    )


def finish(info, work, src, folder):
    D = documents(src, folder)
    summary = {}
    traces = {}
    store = {}
    p = {}
    q = {}
    examples = []
    for part in ("explore", "reserve", "full"):
        pop = inventory(
            {
                k: x
                for k, x in info.items()
                if (
                    x["part"] == part
                    if part != "full"
                    else k == family(k) and not x["extract"]
                )
            }
        )
        for mode, pooled in [("main", False), ("pooled", True)]:
            label = part + "/" + mode
            if part == "full" and pooled:
                continue
            metrics, ledger, seq = audit(pop, pooled)
            for rule, s in metrics.items():
                t = ledger[rule]
                choices = []
                out = []
                for r in t["components"]:
                    if r["status"] != "ordered" or r["n"] < 6:
                        continue
                    case, v = reading(D, seq, rule, r, t["edges"], label + "/" + rule)
                    out.append(case)
                    choices += v
                s["cases"] = out
                if choices:
                    _, name, sheets = min(choices)
                    s["chosen"] = name
                    examples.extend(sheets)
                if part == "full":
                    for split in ("explore", "reserve"):
                        for case in summary[split + "/main"][rule]["cases"]:
                            r = next(
                                item
                                for item in t["components"]
                                if case["works"][0] in item["works"]
                            )
                            assert set(case["works"]) <= set(r["works"])
                            case["full"] = dict(
                                size=r["n"],
                                status=r["status"],
                                same=r["works"] == case["works"],
                                conflict=r["first_conflict"],
                            )
                print(
                    label,
                    rule,
                    s["longest"],
                    [(c["1"]["prefix"], c["-1"]["prefix"]) for c in out],
                )
            summary[label] = metrics
            traces[label] = ledger
        if part == "full":
            continue
        trials = load(Path(work, f"proportions-{part}.json"))
        store[part] = trials
        assert len(trials["order"]) == len(trials["alphabet"]) == 999
        for method, i in [("two", 0), ("hybrid", 2)]:
            s = summary[part + "/main"][method]
            s["permuted"] = compare(s["longest"], [r[i:] for r in trials["order"]])
            p[part + "/" + method] = s["permuted"]["p"]
            if i == 2:
                s["letters"] = compare(s["longest"], trials["alphabet"])
                q[part] = s["letters"]["p"]
    summary["holm"] = holm(p)
    summary["holm_alphabets"] = holm(q)
    summary["blind"] = packet(work, "ratio", examples, 411281)
    print(p, q, len(examples))
    save("ratios.json", summary)
    save("ratios-trials.json.gz", store)
    save("ratios-ledger.json.gz", traces)


def verify():
    # Compare the indexed generator with all pairs of small profiles. Include
    # differently spelled words from known 176 and 196 classes and repeated titles.
    rng = Random(731054)
    alphabet = [
        WID[x]
        for x in ("المهيمن", "الاقدم", "الاقدس", "العطوف", "العليم", "الحكيم", "العزيز")
    ]
    for _ in range(8):
        data = {
            str(i): (
                "Ara",
                tuple(
                    tuple(rng.choices(alphabet, k=rng.randint(2, 4)))
                    for _ in range(rng.randint(1, 4))
                ),
            )
            for i in range(15)
        }
        edges, seq = details(data)
        for method in RULES:
            expect = {
                (x, y, p, q)
                for x, y in combinations(sorted(seq), 2)
                for p in range(1, 6)
                for q in range(1, 6)
                if p != q and gcd(p, q) == 1 and evidence(seq, (x, y, p, q), method)
            }
            assert expect == edges[method], (method, expect ^ edges[method])
    samples = [("a", "b", 2, 3), ("b", "c", 3, 4), ("a", "c", 1, 2)]
    s, r = scan(samples, True)
    assert s["longest"] == 3 and r[0]["integer_scale"] == {"a": 6, "b": 4, "c": 3}
    assert scan(samples + [("a", "c", 1, 3)], True)[0]["kinds"] == {"inconsistent": 1}
    assert scan([("a", "b", 2, 3), ("a", "c", 2, 3)], True)[0]["kinds"] == {"tied": 1}
    print(
        "Exhaustive checks on four relation types and exact scale consistency passed."
    )


def main():
    mode, stage, work, *args = sys.argv[1:]
    _, info = groups(stage)
    if mode == "calibrate":
        calibrate(info)
    elif mode in ("reserve", "explore"):
        rows = inventory({k: x for k, x in info.items() if x["part"] == mode})
        tests(rows, int(args[0]) if args else 999, 181976, work, mode)
    else:
        finish(info, work, *args)


if __name__ == "__main__":
    main()
