"""Seven-token template with exchange at positions 5 and 7. See other-words-plan.md."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
from random import Random
import re
from struct import Struct

# Resolve the local exchange before the inventory loader adds its own directories.
from exchange import emit, inv, month
from compare import HERE, SEAS, pearl


@dataclass
class Book:
    w: list
    bounds: list
    long: set
    sources: set
    recipient: str
    m: str
    label: tuple

    def loc(self, i):
        pos = bisect_right(self.bounds, i)
        return f"{pos}.{1 + i - self.bounds[pos - 1]}"

    def windows(self):
        for a, b in zip(self.bounds, self.bounds[1:]):
            yield from range(a, b - 6)


def load(collection):
    docs = {}
    ids = {}
    removed = []
    for k, row, raw in inv.records(collection, "BH"):
        m = month(row)
        if row["Volume"] == "68" or m == "1299-09":
            removed.append(k)
            continue
        w = []
        bounds = [0]
        paras = set()
        for p in inv.paragraphs(raw):
            terms = [ids.setdefault(t, len(ids)) for t in inv.normalize(p).split()]
            if len(terms) >= 20:
                paras.add(tuple(terms))
            w.extend(terms)
            bounds.append(len(w))
        src = set(re.findall(r"BLIB_Or\d+|INBA\d+", row["Manuscripts"]))
        precision = "day" if len(row["Date"].split(" ")[0].split("-")) == 3 else "month"
        label = (m[:4], row["Language"], precision, (len(w) >= 200) + (len(w) >= 500))
        docs[k] = Book(w, bounds, paras, src, row["Recipient"].strip(), m, label)
    assert "BH00849" not in docs and "BH08445" not in docs
    return docs, list(ids), removed


def adjacent(wids, terms):
    # Pack complete token identifiers. There is no lossy hash comparison.
    valid = [len(s) >= 3 for s in terms]
    forbidden = {j for j, s in enumerate(terms) if s in SEAS or pearl(s)}
    pack = Struct(">7I").pack
    for k, x in wids.items():
        w = x.w
        for i in x.windows():
            v, h, y = w[i + 4 : i + 7]
            if v == y or v == h or y == h or not valid[v] or not valid[y]:
                continue
            gram = w[i : i + 7]
            if not forbidden.isdisjoint(gram):
                continue
            if v < y:
                yield pack(*gram), 0, k, i
            else:
                gram[4], gram[6] = gram[6], gram[4]
                yield pack(*gram), 1, k, i


def mates(docs, terms):
    seen = {}
    count = 0
    for key, b, k, i in adjacent(docs, terms):
        count += 1
        seen[key] = seen.get(key, 0) | (1 << b)
    potential = {key: ({}, {}) for key, sides in seen.items() if sides == 3}
    details = dict(
        eligible_positions=count, templates=len(seen), two_orders=len(potential)
    )
    del seen
    for key, b, k, i in adjacent(docs, terms):
        if key in potential:
            potential[key][b].setdefault(k, i)
    groups = []
    for first, second in potential.values():
        if not any(x != y for x in first for y in second):
            continue
        groups.append((first, second))
    details["two_orders_across_records"] = len(groups)
    return groups, details


def edges(groups):
    found = defaultdict(set)
    for first, second in groups:
        for (x, i), (y, j) in product(first.items(), second.items()):
            if x != y:
                a, b = sorted((x, y))
                found[(a, b)].add((i, j) if x == a else (j, i))
    return dict(sorted(found.items()))


def dependence(a, b):
    reasons = []
    if a.w == b.w:
        reasons.append("identical")
    if a.long & b.long:
        reasons.append("paragraph")
    if a.sources & b.sources:
        reasons.append("collection")
    if a.recipient and a.recipient == b.recipient:
        reasons.append("recipient")
    return "+".join(reasons)


def shared_seven(a, b):
    if len(a.w) > len(b.w):
        a, b = b, a
    whole = {tuple(a.w[i : i + 7]) for i in a.windows()}
    return any(tuple(b.w[j : j + 7]) in whole for j in b.windows())


def test_dates(docs, pairs):
    both = [(a, b) for a, b in pairs if docs[a].m and docs[b].m]
    within = [(a, b) for a, b in both if docs[a].m[:4] == docs[b].m[:4]]
    matches = [(a, b) for a, b in within if docs[a].m == docs[b].m]
    result = dict(
        both=len(both),
        within_year=len(within),
        matches=matches,
        count=len(matches),
        different_months=len({docs[a].m for a, b in matches}),
    )
    if not within:
        return result
    all_months = defaultdict(list)
    active = defaultdict(list)
    nodes = {k for a, b in within for k in (a, b)}
    for k, d in sorted(docs.items()):
        if d.m:
            all_months[d.label].append(d.m)
        if k in nodes:
            active[d.label].append(k)
    g = Random(20261220)
    simulated = Counter()
    for _ in range(9999):
        new = {}
        for label, entries in active.items():
            new.update(zip(entries, g.sample(all_months[label], len(entries))))
        simulated[sum(new[a] == new[b] for a, b in within)] += 1
    result.update(
        null=dict(sorted(simulated.items())),
        mean=sum(j * v for j, v in simulated.items()) / 9999,
        high_plus_one=1 + sum(v for j, v in simulated.items() if j >= len(matches)),
    )
    return result


def specificity(docs, groups, strict):
    obs = defaultdict(list)
    for g in groups:
        for forward, back in (g, g[::-1]):
            for k in forward:
                a = docs[k]
                if not a.m:
                    continue

                def rate(mates):
                    scored = [
                        a.m == docs[t].m
                        for t in mates
                        if t != k
                        and a.m[:4] == docs[t].m[:4]
                        and (not strict or not dependence(a, docs[t]))
                    ]
                    return Fraction(sum(scored), len(scored)) if scored else None

                same = rate(forward.keys() - back.keys())
                rev = rate(back.keys() - forward.keys())
                if None not in (same, rev):
                    obs[k].append(rev - same)
    delta = {k: float(sum(arr) / len(arr)) for k, arr in obs.items()}
    return dict(
        n=len(delta),
        values=delta,
        mean=sum(delta.values()) / len(delta) if delta else None,
    )


def components(pairs):
    adj = defaultdict(set)
    for a, b in pairs:
        adj[a].add(b)
        adj[b].add(a)
    ids = {}
    for k in sorted(adj):
        if k in ids:
            continue
        stack = [k]
        while stack:
            j = stack.pop()
            if j not in ids:
                ids[j] = k
                stack.extend(sorted(adj[j] - ids.keys()))
    return ids


def token_score(items):
    if not items:
        return None
    actual = sum(items)
    if len(items) <= 16:
        totals = (
            sum(v * s for v, s in zip(items, sign))
            for sign in product((-1, 1), repeat=len(items))
        )
        return dict(
            tail=sum(v >= actual for v in totals),
            denominator=2 ** len(items),
            exact=True,
        )
    rnd = Random(20261221)
    extreme = 0
    for _ in range(9999):
        x = sum(v if rnd.getrandbits(1) else -v for v in items)
        extreme += x >= actual
    return dict(tail=extreme + 1, denominator=10000, exact=False)


def predict(docs, terms, pairs):
    needed = set()
    queries = []
    for (a, b), coords in pairs.items():
        for x, y in ((a, b), (b, a)):
            i, j = min(coords if x == a else ((q, p) for p, q in coords))
            needed.add(docs[x].w[i + 6])
            queries.append((x, y, i, j))
    total = defaultdict(Counter)
    local = defaultdict(Counter)
    for k, d in docs.items():
        for t, n in zip(d.w, d.w[1:]):
            if t in needed:
                total[t][n] += 1
                local[k, t][n] += 1
    rows = []
    target = defaultdict(list)
    for a, b, i, j in sorted(queries):
        x, y = docs[a], docs[b]
        last = x.w[i + 6]
        counts = total[last] - local[a, last] - local[b, last]
        base = min(counts, key=lambda t: (-counts[t], terms[t])) if counts else None
        ans = x.w[i + 7 : i + 9]
        proposed = y.w[j + 7 : j + 9]
        reason = (
            "end"
            if min(len(ans), len(proposed)) < 2
            else "baseline"
            if base is None
            else ""
        )
        out = dict(
            target=a,
            source=b,
            start=x.loc(i),
            mate=y.loc(j),
            omission=reason,
            actual=" ".join(terms[t] for t in ans),
            predicted=" ".join(terms[t] for t in proposed),
            baseline=terms[base] if base is not None else "",
            base_hits=counts.get(base, 0),
            base_n=sum(counts.values()),
            copy_one="",
            copy_two="",
            base_one="",
        )
        if not reason:
            hit = int(ans[0] == proposed[0])
            control = int(ans[0] == base)
            out.update(copy_one=hit, base_one=control, copy_two=int(ans == proposed))
            target[a].append((hit, control, int(ans == proposed)))
        rows.append(out)
    labels = components(pairs)
    net = Counter()
    avgs = []
    for k, vals in sorted(target.items()):
        one, two, three = [Fraction(sum(v), len(v)) for v in zip(*vals)]
        net[labels[k]] += one - two
        avgs.append((one, two, three))
    res = dict(
        ordered=len(rows),
        exclusions=dict(Counter(r["omission"] for r in rows if r["omission"])),
        scored=sum(map(len, target.values())),
        targets=len(target),
        components=len(net),
        nonzero_components=sum(x != 0 for x in net.values()),
        scores=[float(sum(vals) / len(vals)) for vals in zip(*avgs)],
        per_component={k: str(v) for k, v in net.items()},
        sign=token_score(list(net.values())),
    )
    return res, rows


def run(collection, out):
    docs, terms, removed = load(collection)
    groups, details = mates(docs, terms)
    pairs = edges(groups)
    details.update(
        records=len(docs),
        held_out=sorted(removed),
        words=sum(len(d.w) for d in docs.values()),
        dated=sum(bool(d.m) for d in docs.values()),
        pairs=len(pairs),
    )
    output = {"coverage": details}
    rows = []
    strict = {}
    no_seven = {}
    for (a, b), locs in pairs.items():
        x, y = docs[a], docs[b]
        reason = dependence(x, y)
        shared = shared_seven(x, y)
        if not reason:
            strict[(a, b)] = locs
        if not shared:
            no_seven[(a, b)] = locs
        for i, j in sorted(locs):
            q = x.w[i : i + 7]
            assert q[:4] + [q[6], q[5], q[4]] == y.w[j : j + 7]
            rows.append(
                dict(
                    left=a,
                    right=b,
                    first=x.loc(i),
                    second=y.loc(j),
                    common=" ".join(terms[t] for t in q[:4]),
                    x=terms[q[4]],
                    e=terms[q[5]],
                    y=terms[q[6]],
                    first_month=x.m,
                    second_month=y.m,
                    exclude=reason,
                    seven=int(shared),
                )
            )
    out.mkdir(exist_ok=True, parents=True)
    if rows:
        emit(out, "other-pairs", rows)
    for key, data in (("all", pairs), ("strict", strict), ("no_seven", no_seven)):
        dt = test_dates(docs, data)
        if key != "no_seven":
            dt["specificity"] = specificity(docs, groups, key == "strict")
        lang, tests = predict(docs, terms, data)
        output[key] = dict(pairs=len(data), dates=dt, language=lang)
        if key == "all" and tests:
            emit(out, "other-followers", tests)
        print(
            key,
            len(data),
            dt.get("within_year"),
            dt.get("count"),
            dt.get("high_plus_one"),
            "contrast",
            dt.get("specificity", {}).get("n"),
            "scored",
            lang["scored"],
            lang["targets"],
            lang["components"],
            lang["scores"],
            lang["sign"],
        )
    print(
        "Coverage",
        {k: v for k, v in details.items() if k != "held_out"},
        "excluded",
        len(removed),
    )
    (out / "other-words.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    p = argparse.ArgumentParser()
    p.add_argument("collection", type=Path)
    p.add_argument("--out", type=Path, default=HERE)
    o = p.parse_args()
    run(o.collection, o.out)
