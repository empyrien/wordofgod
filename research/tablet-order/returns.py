"""How often are numeric nearest neighbors adjacent? Whole text placement controls."""

from collections import Counter, defaultdict
from itertools import permutations
import numpy as np
import sys
from volumes import (
    W,
    V,
    mark,
    load,
    save,
    documents,
    official,
    incidence,
    dice,
    collision_groups,
)
from archive import pages
from context import subpanel
from volume_test import design, metric
from return_probe import M, A

N = 10000


def cells():
    return np.zeros(N, dtype=np.int32)


def pairs():
    return [
        (W[i], W[j])
        for cl in collision_groups(V)
        for i, j in permutations(cl, 2)
        if sorted(W[i]) != sorted(W[j])
    ]


def labels(x, y):
    a, b = set(x["titles"]), set(y["titles"])
    return [(u, v) for u, v in pairs() if u in a - b and v in b - a]


def census(D, panel, links):
    out = {}
    for b, trace in panel.items():
        work = [r for _, r in trace if r]
        if not work:
            continue
        k = {r["pin"]: r for r in work}
        c = Counter(works=len(k), ordered_pairs=len(k) * (len(k) - 1))
        for r in work:
            h = Counter(
                mark(z[0]) for row in D[r["pin"]].paragraphs.values() for z in row
            )
            c["has_m"] += int(h[M] > 0)
            c["has_a"] += int(h[A] > 0)
            c["m"] += h[M]
            c["a"] += h[A]
            c["both"] += int(h[M] > 0 and h[A] > 0)
        c["possible_m_to_a"] = (c["has_m"] - c["both"]) * (c["has_a"] - c["both"])
        P = incidence(work)
        m0, _ = dice(P, None)
        m1, _ = dice(P, V)
        c["extra_pairs"] = int((m1 > m0).sum())
        c["extra_points"] = int((m1 - m0).sum())
        c["has_eligible_next"] = sum(
            1 for (_, x), (_, y) in zip(trace, trace[1:]) if x and y
        )
        a = {x: y for x, y, *_ in links[b]["literal"]}
        c["uniq_literal"] = len(a)
        c["uniq_number"] = len(links[b]["number"])
        z = 0
        for x, y, *_ in links[b]["number"]:
            c["changed"] += int(a.get(x) != y)
            c["different_from_tie_or_none"] += int(x not in a)
            c["from_unique_rival"] += int(x in a and a[x] != y)
            ux, uy = set(k[x]["titles"]), set(k[y]["titles"])
            if M in ux - uy and A in uy - ux:
                z += 1
                c["new_176"] += int(a.get(x) != y)
        c["unique_176"] = z
        out[b] = c
    return dict(books=out, total=sum(out.values(), Counter()))


def count(panel, links, rng, local):
    stats = defaultdict(cells)
    labels_by_name = defaultdict(cells)
    records = []
    for b, trace in panel.items():
        q = subpanel(None, trace, "full", local)
        if len(q) < 2:
            continue
        pos, rows = zip(*q)
        tags = {w["pin"]: i for i, w in enumerate(rows)}
        _, groups, _, _ = design(rows, pos, False, False)
        # Map each work to its new position, not the work occupying a given slot.
        loc = np.tile(np.array(pos, dtype=np.int32), (N, 1))
        for ids in groups.values():
            if len(ids) > 1:
                loc[1:, ids] = rng.permuted(loc[1:, ids], axis=1)
        assert np.array_equal(np.sort(loc[1]), np.array(pos))
        edges = {
            tag: {(tags[x], tags[y]) for x, y, *_ in a} for tag, a in links[b].items()
        }
        m = np.array(
            [M in set(v["titles"]) and A not in set(v["titles"]) for v in rows]
        )
        a = np.array(
            [A in set(v["titles"]) and M not in set(v["titles"]) for v in rows]
        )
        # Raw 176 abundance in either direction, prior to any nearest-neighbor choice.
        # In each trial, pos[] is fixed and every row is a permutation of its members.
        which = np.empty((N, max(pos) + 2), dtype=np.int8)
        which.fill(0)
        which[np.arange(N)[:, None], loc] = m.astype(np.int8) - a.astype(np.int8)
        stats["raw_176_back"] += ((which[:, 1:] == 1) & (which[:, :-1] == -1)).sum(
            axis=1, dtype=np.int32
        )
        stats["raw_176_forward"] += ((which[:, 1:] == -1) & (which[:, :-1] == 1)).sum(
            axis=1, dtype=np.int32
        )
        for i, j in sorted(edges["number"] | edges["literal"]):
            d = loc[:, j] - loc[:, i]
            diff = int((i, j) in edges["number"]) - int((i, j) in edges["literal"])
            hits = np.abs(d) == 1
            for tag, arcs in edges.items():
                if (i, j) in arcs:
                    stats[tag + "_either"] += hits
                    stats[tag + "_forward"] += d == 1
            if diff != 0:
                tag = "gain" if diff > 0 else "loss"
                stats[tag + "_either"] += hits
                stats[tag + "_forward"] += d == 1
                choices = labels(rows[i], rows[j])
                if hits[0]:
                    records.append(
                        dict(
                            book=b,
                            x=rows[i]["pin"],
                            y=rows[j]["pin"],
                            direction=int(d[0]),
                            change=tag,
                            labels=choices,
                        )
                    )
                if diff > 0:
                    back = d == -1
                    for u, v in choices:
                        labels_by_name[u + ">" + v] += back
                    if (M, A) in choices:
                        stats["gain_176_backward"] += back
                        stats["gain_176_either"] += hits
                        stats["gain_176_forward"] += d == 1
    for tag in ("either", "forward"):
        stats["net_" + tag] = stats["number_" + tag] - stats["literal_" + tag]
        assert np.array_equal(
            stats["net_" + tag], stats["gain_" + tag] - stats["loss_" + tag]
        )
    for tag in ("gain_176_backward", "gain_176_either", "gain_176_forward"):
        stats[tag]
    return stats, labels_by_name, records


def report(stats, tags):
    key = M + ">" + A
    assert np.array_equal(tags[key], stats["gain_176_backward"])
    stats["max_back"] = np.maximum.reduce(list(tags.values()))
    # Also allow either orientation of any non-anagram pairing.
    both = defaultdict(cells)
    for tag, z in sorted(tags.items()):
        both["/".join(sorted(tag.split(">")))] += z
    stats["max_unoriented"] = np.maximum.reduce(list(both.values()))
    return dict(
        metrics={k: metric(x) for k, x in stats.items()},
        as_many_as_176={
            k: float(np.mean(stats[k] >= stats["gain_176_backward"][0]))
            for k in ("max_back", "max_unoriented")
        },
        by_class={k: metric(x) for k, x in tags.items() if x.max() or k == key},
    )


def main(src, folder, xhtml):
    D = documents(src, folder)
    D.update(official(xhtml))
    panels = load("volumes-records.json.gz")
    links = load("volume-links.json.gz")
    for tag, stem in [("archive", "archive"), ("fresh", "lhkm")]:
        panels[tag] = pages(load(stem + "-records.json.gz"), 4)
        links[tag] = load(stem + "-links.json.gz")
    res = dict(candidates=pairs())
    trials = {}
    for local in (False, True):
        rng = np.random.default_rng(176330)
        code = "local" if local else "whole"
        total = defaultdict(cells)
        alltags = defaultdict(cells)
        for label, panel in panels.items():
            if not local:
                res[label] = census(D, panel, links[label])
            s, t, c = count(panel, links[label], rng, local)
            if label != "fresh":
                for k, v in s.items():
                    total[k] += v
                for k, v in t.items():
                    alltags[k] += v
            res[label][code] = report(s, t)
            if not local:
                res[label]["changes"] = c
                print(label, res[label]["total"], c[:6], flush=True)
            trials[label + "/" + code] = {k: v.tolist() for k, v in s.items()}
        res.setdefault("all_four", {})[code] = report(total, alltags)
        trials["all_four/" + code] = {k: v.tolist() for k, v in total.items()}
        print(code, res["all_four"][code]["metrics"], flush=True)
    save("returns.json", res)
    save("returns-trials.json.gz", trials)


if __name__ == "__main__":
    main(*sys.argv[1:])
