"""Compare ordered six-letter words with equal three-letter beginnings."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

from nine_frame import books
from read_streams import family

MODES = {
    "exact_6": ((6,), False),
    "range_2_to_6": (tuple(range(2, 7)), False),
    "exact_6_final_8": ((6,), True),
    "range_2_to_6_final_8": (tuple(range(2, 7)), True),
}
PREFIX = "است"
PIN = "BH00181"


def component_paths(positions, gaps, final_eight):
    """Return weak components and their maximal paths in the terminal-edge DAG."""
    present = set(positions)
    outgoing = {}
    incoming = set()
    links = defaultdict(list)
    for i in positions:
        ordinary = [i + gap for gap in gaps if i + gap in present]
        endpoint = i + 8 if final_eight and i + 8 in present else None
        outgoing[i] = ordinary, endpoint
        incoming.update(ordinary)
        for target in ordinary + ([] if endpoint is None else [endpoint]):
            links[i].append(target)
            links[target].append(i)

    seen = set()
    for first in positions:
        if first in seen:
            continue
        pending = [first]
        seen.add(first)
        component = []
        while pending:
            i = pending.pop()
            component.append(i)
            for neighbor in links[i]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    pending.append(neighbor)
        component.sort()
        counts = {}
        longest = {}
        final_eights = {}
        for i in reversed(component):
            ordinary, endpoint = outgoing[i]
            counts[i] = sum(counts[j] for j in ordinary) + int(
                endpoint is not None or not ordinary
            )
            final_eights[i] = sum(final_eights[j] for j in ordinary) + int(endpoint is not None)
            longest[i] = max(
                [1 + longest[j] for j in ordinary] + [2 if endpoint is not None else 1]
            )
        sources = [i for i in component if i not in incoming]
        yield (
            component,
            sum(counts[i] for i in sources),
            max(longest[i] for i in sources),
            sum(final_eights[i] for i in sources),
            paths_from(sources, outgoing),
        )


def paths_from(sources, outgoing):
    stack = [(i,) for i in reversed(sources)]
    while stack:
        path = stack.pop()
        ordinary, endpoint = outgoing[path[-1]]
        if endpoint is not None:
            yield (*path, endpoint)
        elif not ordinary:
            yield path
        stack.extend((*path, j) for j in reversed(ordinary))


def anonymous_path(path, words, at):
    types = {}
    return dict(
        length=len(path),
        distinct=len({words[i] for i in path}),
        positions=[i + 1 for i in path],
        locations=[at(i) for i in path],
        distances=[j - i for i, j in zip(path, path[1:])],
        forms=[types.setdefault(words[i], len(types) + 1) for i in path],
    )


def run(paths):
    records = defaultdict(list)
    census = {mode: defaultdict(Counter) for mode in MODES}
    est_census = {mode: defaultdict(Counter) for mode in MODES}
    for k, words, at in books(paths):
        by_prefix = defaultdict(list)
        for i, word in enumerate(words):
            if len(word) == 6:
                by_prefix[word[:3]].append(i)
        for mode, (gaps, final_eight) in MODES.items():
            counts = census[mode][k[:2]]
            counts.update(works=1, words=len(words))
            prefixes = (PREFIX,) if final_eight else by_prefix
            for prefix in prefixes:
                positions = by_prefix.get(prefix, ())
                if not positions:
                    continue
                tallies = [counts]
                if prefix == PREFIX:
                    tallies.append(est_census[mode][k[:2]])
                for tally in tallies:
                    tally.update(record_prefixes=1, hits=len(positions))
                for component, number, length, eight_count, candidates in component_paths(
                    positions, gaps, final_eight
                ):
                    for tally in tallies:
                        tally.update(
                            components=1, maximal_paths=number, maximal_final_8=eight_count
                        )
                        tally[
                            "singleton_components" if length == 1 else "multiword_components"
                        ] += 1
                    if length == 1:
                        continue
                    best = ()
                    best_distinct = 0
                    longest_count = 0
                    best_count = 0
                    diverse = {}
                    digest = sha256()
                    enumerated = 0
                    for path in candidates:
                        enumerated += 1
                        distinct = len({words[i] for i in path})
                        if len(path) == length:
                            longest_count += 1
                            if distinct > best_distinct:
                                best, best_distinct, best_count = path, distinct, 1
                            elif distinct == best_distinct:
                                best = min(best, path)
                                best_count += 1
                        if distinct >= 6:
                            terminal = int(len(path) >= 2 and path[-1] - path[-2] == 8)
                            signature = (len(path), distinct, terminal)
                            count, representative = diverse.get(signature, (0, path))
                            diverse[signature] = count + 1, min(representative, path)
                            digest.update((",".join(str(i + 1) for i in path) + "\n").encode())
                    assert enumerated == number and best
                    records[mode].append(
                        dict(
                            pin=k,
                            family=family(k),
                            prefix=prefix,
                            first=component[0] + 1,
                            last=component[-1] + 1,
                            component_size=len(component),
                            maximal_paths=number,
                            maximal_final_8=eight_count,
                            longest_paths=longest_count,
                            optimal_longest_paths=best_count,
                            longest=anonymous_path(best, words, at),
                            diverse_classes=[
                                dict(
                                    count=count,
                                    final_8=bool(signature[2]),
                                    representative=anonymous_path(path, words, at),
                                )
                                for signature, (count, path) in sorted(diverse.items())
                            ],
                            diverse_sha256=digest.hexdigest() if diverse else None,
                        )
                    )
    summary = {}
    for mode in MODES:
        summary[mode] = {}
        for collection in ("BB", "BH", "AB", "IT", "all"):
            total = (
                sum(census[mode].values(), Counter())
                if collection == "all"
                else census[mode][collection].copy()
            )
            rows = [
                r for r in records[mode] if collection == "all" or r["pin"].startswith(collection)
            ]
            for key, selected in (
                ("all_hits", rows),
                ("elsewhere", [r for r in rows if r["family"] != family(PIN)]),
                ("est", [r for r in rows if r["prefix"] == PREFIX]),
                (
                    "est_elsewhere",
                    [r for r in rows if r["prefix"] == PREFIX and r["family"] != family(PIN)],
                ),
            ):
                qualified = []
                for row in selected:
                    qualified.extend((row, c) for c in row["diverse_classes"])
                total[key] = dict(
                    max_length=max((r["longest"]["length"] for r in selected), default=0),
                    diverse_paths=sum(c["count"] for _, c in qualified),
                    diverse_final_8=sum(c["count"] for _, c in qualified if c["final_8"]),
                    diverse_components=len(
                        {(r["pin"], r["prefix"], r["first"]) for r, _ in qualified}
                    ),
                    diverse_works=len({r["pin"] for r, _ in qualified}),
                    diverse_families=len({r["family"] for r, _ in qualified}),
                    diverse_max_length=max(
                        (c["representative"]["length"] for _, c in qualified), default=0
                    ),
                    diverse_max_forms=max(
                        (c["representative"]["distinct"] for _, c in qualified), default=0
                    ),
                )
            total["est"].update(
                sum(est_census[mode].values(), Counter())
                if collection == "all"
                else est_census[mode][collection]
            )
            summary[mode][collection] = total
    compact = {}
    detailed = {}
    for mode, rows in records.items():
        detailed[mode] = [r for r in rows if r["diverse_classes"] or r["longest"]["length"] >= 6]
        compact[mode] = [
            [
                r["pin"],
                r["prefix"],
                r["first"],
                r["last"],
                r["component_size"],
                r["maximal_paths"],
                r["maximal_final_8"],
                r["longest_paths"],
                r["optimal_longest_paths"],
                r["longest"]["positions"],
                r["longest"]["forms"],
            ]
            for r in rows
        ]
    return dict(
        note=(
            "Distances are differences in 1-based word positions. Ordinary edges stay "
            "within one work and prefix. An optional distance 8 enters a terminal copy "
            "of the target. Maximal paths start at a vertex with no ordinary predecessor "
            "and end with a terminal edge or at a vertex with no allowed outgoing edge. "
            "Components group positions linked by either type of edge. Exact counts include "
            "singletons, which are omitted from component detail. Representative paths "
            "maximize length, then distinct normalized forms, then use earliest positions. "
            "Forms are equality labels local to each path. Qualifying paths in each "
            "component are grouped by length, distinct form count and use of final 8. "
            "Each group keeps the earliest representative and its exact path count. "
            "The digest covers all qualifying position sequences in traversal order, "
            "using comma-separated 1-based indices followed by a newline per path."
        ),
        tests=verify(),
        summary=summary,
        detailed=detailed,
        component_columns=[
            "pin",
            "prefix",
            "first",
            "last",
            "component_size",
            "maximal_paths",
            "maximal_final_8",
            "longest_paths",
            "optimal_longest_paths",
            "positions",
            "forms",
        ],
        components=compact,
    )


def verify():
    rng = Random(0)
    explicit = {0: "A", 2: "B", 4: "B", 6: "C", 8: "D", 14: "A", 20: "E"}
    cases = [explicit]
    for _ in range(180):
        hits = sorted(rng.sample(range(28), rng.randint(1, 9)))
        cases.append({i: rng.randrange(7) for i in hits})
    from itertools import combinations

    for forms in cases:
        hits = sorted(forms)
        for gaps, final_eight in MODES.values():
            expected = set()
            for size in range(1, len(hits) + 1):
                for path in combinations(hits, size):
                    distances = [j - i for i, j in zip(path, path[1:])]
                    terminal = bool(final_eight and distances and distances[-1] == 8)
                    ordinary = distances[:-1] if terminal else distances
                    if any(gap not in gaps for gap in ordinary):
                        continue
                    if any(path[0] - i in gaps for i in hits):
                        continue
                    endings = gaps + ((8,) if final_eight else ())
                    if not terminal and any(i - path[-1] in endings for i in hits):
                        continue
                    expected.add(path)
            got = set()
            for component, number, length, eight_count, candidates in component_paths(
                hits, gaps, final_eight
            ):
                paths = list(candidates)
                assert len(paths) == number == len(set(paths))
                assert max(map(len, paths)) == length
                assert eight_count == sum(len(p) > 1 and p[-1] - p[-2] == 8 for p in paths)
                relevant = [path for path in expected if path[0] in component]
                rank = lambda path: (-len(path), -len({forms[i] for i in path}), path)
                assert min(paths, key=rank) == min(relevant, key=rank)
                got.update(paths)
            assert got == expected
    return len(cases) * len(MODES)


if __name__ == "__main__":
    result = run(sys.argv[1:4])
    Path(sys.argv[4]).write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf8",
    )
