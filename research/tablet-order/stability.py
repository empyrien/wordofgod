"""Test if sampling itself isolates this component. Since each link is a pairwise
statement, a subset's graph is exactly the subgraph induced by its works."""

from materials import save, load, documents, family, val
from ratios import inventory, scan, slots, changed, substitutions, VALUES, evidence
from collections import Counter
from random import Random
from profiles import groups
import sys


def induced(E, pins):
    return [e for e in E if e[0] in pins and e[1] in pins]


def seed_component(E, seed):
    g = {v: [] for v in seed}
    for e in E:
        x, y, *_ = e
        g.setdefault(x, []).append((y, e))
        g.setdefault(y, []).append((x, e))
    q = [next(iter(seed))]
    seen = set(q)
    arcs = set()
    while q:
        x = q.pop()
        for y, e in g[x]:
            arcs.add(e)
            if y not in seen:
                seen.add(y)
                q.append(y)
    assert set(seed) <= seen
    return scan(arcs, True)[1][0]


def subsets(rows, E, baseline, seed, n):
    rng = Random(616019)
    stratum = {
        lang: sorted(k for k, (tag, x) in rows.items() if tag == lang)
        for lang in sorted(baseline)
    }
    free = {
        lang: [k for k in items if k not in seed] for lang, items in stratum.items()
    }
    planted = Counter(rows[k][0] for k in seed)
    table = []
    for i in range(n):
        picked = {
            k
            for lang, items in stratum.items()
            for k in rng.sample(items, baseline[lang])
        }
        if i < 2:
            idx = slots({k: v for k, v in rows.items() if k in picked})[0]
            assert set(induced(E, picked)) == changed(idx, substitutions(VALUES))
        high, six = scan(induced(E, picked))
        forced = {
            k
            for lang, items in free.items()
            for k in rng.sample(items, baseline[lang] - planted[lang])
        } | set(seed)
        assert len(forced) == len(picked)
        r = seed_component(induced(E, forced), seed)
        table.append([high, six, r["n"], r["status"]])
    return table


def main(src, folder, stage):
    D = documents(src, folder)
    _, info = groups(stage)
    case = load("ratios.json")["reserve/main"]["hybrid"]["cases"][0]
    allrows = inventory(
        {k: r for k, r in info.items() if k == family(k) and not r["extract"]}
    )
    # Include works with no name runs when sampling, as in the original reserve partition.
    rows = {
        k: (d.code, allrows.get(k, (None, ()))[1])
        for k, d in D.items()
        if k == family(k) and not d.marked
    }
    target = Counter(d.code for d in D.values() if d.part == "reserve")
    seed = case["works"]
    nodes = set(seed)
    all_edges = {
        tuple(e) for e in load("ratios-ledger.json.gz")["full/main"]["hybrid"]["edges"]
    }
    _, _, seq = slots(allrows, extra=True)
    single = induced(all_edges, nodes)
    assert len(single) == 5
    R = {}
    for edge in sorted(single):
        srcid, dest, p, q = edge
        r = []
        for i, j, a, b in evidence(seq, edge, "hybrid"):
            pa = D[srcid].runs[seq[srcid][1][i - 1]].p
            pb = D[dest].runs[seq[dest][1][j - 1]].p
            r.append([i, pa, a, j, pb, b, val(a), i * case["integer_scale"][srcid]])
        R[srcid + "/" + dest] = r
    omit = {}
    for v in [172, 196]:
        rem = [
            e
            for e in single
            if not any(
                a != b and val(a) == v for i, j, a, b in evidence(seq, e, "hybrid")
            )
        ]
        omit[str(v)] = dict(remaining=sorted(rem), longest=max(1, scan(rem)[0]))
    touched = {e for e in all_edges if nodes & set(e[:2])}
    neighbors = {q for e in touched for q in e[:2]} - nodes
    instances = {}
    counts = Counter()
    for q in sorted(neighbors):
        sel = induced(touched, nodes | {q})
        x = seed_component(sel, seed)
        counts[x["status"]] += 1
        instances[q] = dict(
            state=x["status"],
            connections=sorted(set(sel) - set(single)),
            conflict=x["first_conflict"],
        )
    shuffles = subsets(rows, sorted(all_edges), target, seed, 999)
    extras = Counter(x[-1] for x in shuffles)
    lengths = Counter(x[0] for x in shuffles)
    exact = sum(r[2] == 6 and r[3] == "ordered" for r in shuffles)
    totals = Counter(
        k
        for d in D.values()
        if d.k in seed
        for k in ["end_of_quote"]
        if any(z[0] == "انتهي" for p in d.paragraphs.values() for z in p)
    )
    removed = {
        k
        for k, d in D.items()
        if k in rows and any(w[0] == "انتهي" for p in d.paragraphs.values() for w in p)
    }
    result = dict(
        eligible=len(rows),
        sample=target,
        orders=lengths,
        at_least_six=sum(i >= 6 for i, n, x, y in shuffles),
        unchanged=exact,
        forced=extras,
        counts=counts,
        new_incident=len(touched) - 5,
        neighbors=instances,
        support=R,
        omit=omit,
        quotation_marker=dict(
            totals=totals, works=sorted(removed & nodes), all=len(removed)
        ),
    )
    save("stability.json", result)
    save("stability-trials.json.gz", shuffles)
    print(lengths, exact, extras, counts, len(touched) - 5, totals)
    print([k for k, v in instances.items() if v["state"] == "inconsistent"][:5])


if __name__ == "__main__":
    main(*sys.argv[1:])
