"""Count ordered chains directly in pairs of records. Equal-length ties are retained."""

from collections import defaultdict, Counter
from itertools import combinations, product
from pathlib import Path
import sys
from bridge import catalogue, records, val, save, write


def compare(text, runs, strict):
    slots = defaultdict(lambda: defaultdict(list))
    for h, (k, i, j) in enumerate(runs):
        w = text[k]
        for s in range(i + 1, j):
            x = w[s]
            f = w[i:s] + ("_",) + w[s + 1 : j] if strict else (w[i], j - i, s - i)
            slots[f, val(x)][x].append(h)
    result = defaultdict(dict)
    for dd in slots.values():
        for a, b in combinations(sorted(dd), 2):
            for u, v in product(dd[a], dd[b]):
                x, y = runs[u][0], runs[v][0]
                if x == y:
                    continue
                pair = (x, y) if x < y else (y, x)
                loc = (u, v) if x < y else (v, u)
                result[pair].setdefault(loc, []).append((a, b))
    return result


def longest(edges):
    # IDs increase with source position within each work. Count paths by last edge.
    dp = []
    for x, y in sorted(edges):
        prior = [t for t in dp if t[2][-1][0] < x and t[2][-1][1] < y]
        length = max((t[0] for t in prior), default=0)
        candidates = [t for t in prior if t[0] == length]
        count = sum(t[1] for t in candidates) if candidates else 1
        path = candidates[0][2] if candidates else []
        dp.append((length + 1, count, path + [(x, y)]))
    longest = max((t[0] for t in dp), default=0)
    best = [t for t in dp if t[0] == longest]
    n = sum(t[1] for t in best)
    return longest, n, best[0][2] if n == 1 else []


def summarize(graph, has):
    groups = Counter()
    for pair, edges in graph.items():
        for x in edges:
            groups[x] += 1
    assert max(groups.values()) == 1
    summary = Counter()
    sequences = []
    lens = Counter()
    unique = Counter()
    top = []
    maximum = 0
    for (k, m), edges in sorted(graph.items()):
        summary["pairs"] += 1
        summary["links"] += len(edges)
        summary["multiple_links"] += len(edges) > 1
        summary["multiple_substitutions"] += (
            len({p for pp in edges.values() for p in pp}) > 1
        )
        kept = {e: pp for e, pp in edges.items() if all(has[z] for z in e)}
        length, n, path = longest(kept)
        lens[length] += 1
        types = len({p for e in path for p in kept[e]})
        if n == 1:
            unique[length] += 1
        else:
            summary["tied"] += n > 1
        summary["with_successors"] += bool(kept)
        summary["readable_length"] += length >= 8 and n == 1 and types >= 2
        summary["multiple_substitutions_ordered"] += (
            any(
                x < u and y < v and len(set(kept[x, y] + kept[u, v])) >= 2
                for x, y in kept
                for u, v in kept
            )
            if len(kept) > 1
            else 0
        )
        if length > maximum:
            maximum = length
            top = []
        if length == maximum:
            top.append([k, m, n, types, path])
        sequences.append(
            [
                k,
                m,
                [[x, y, pairs] for (x, y), pairs in sorted(edges.items())],
                length,
                n,
                path,
            ]
        )
    summary["maximum"] = maximum
    return dict(counts=summary, all_lengths=lens, unique=unique, top=top), sequences


def main(original, out):
    text = records(original)
    runs, _ = catalogue(text)
    has = [len(text[k]) > j for k, i, j in runs]
    result = {}
    for name in ["strict", "ordinal"]:
        graph = compare(text, runs, name == "strict")
        info, rows = summarize(graph, has)
        if name == "strict":
            from bridge import load

            count = sum(
                b
                for h, a, b, s, t, c in load(out / "bridge-ledger.json.gz")["links"][
                    "0"
                ]
            )
            assert count == 2 * info["counts"]["links"]
        save(rows, out / ("bridge-order-" + name + ".json.gz"))
        del graph, rows
        result[name] = info
        print(
            name,
            info["counts"],
            info["all_lengths"],
            info["unique"],
            len(info["top"]),
            flush=True,
        )
    write(result, out / "bridge-order.json")


if __name__ == "__main__":
    assert longest([(1, 2), (1, 3), (2, 4)]) == (2, 2, [])
    assert longest([(1, 1), (2, 2), (3, 3)]) == (3, 1, [(1, 1), (2, 2), (3, 3)])
    main(sys.argv[1], Path(sys.argv[2]))
