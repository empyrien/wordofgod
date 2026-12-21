"""Coverage of unique language under five ways of retaining record representatives."""

from collections import defaultdict, deque
import sys
from pathlib import Path
import numpy as np
from inclusion import GROUPS, HERE, read, write

OLD = HERE.parent / "text-families"
sys.path.insert(0, str(OLD))
from families import corpus, index  # noqa: E402


def sets(data):
    """Assign exact ranks to seven-grams and explicitly remove every crossing."""
    ranks, ends = index(data)
    return {
        k: np.unique(ranks[ends[i] : ends[i] + max(0, len(words) - 6)])
        for i, (k, _, words) in enumerate(data)
    }


def choices():
    for rule in ("main", "strict", "symmetric"):
        yield rule, {k for k, r in GROUPS.items() if k == r[rule]}
    for rule in ("longest", "longest_by_author"):
        pool = defaultdict(list)
        for k, r in GROUPS.items():
            pool[r["main"], k[:2] if rule.endswith("author") else ""].append(k)
        yield (
            rule,
            {
                min(entries, key=lambda k: (-int(GROUPS[k]["words"]), k))
                for entries in pool.values()
            },
        )


def paths():
    adj = defaultdict(set)
    for r in read(OLD / "links.csv"):
        a, b = r["first"], r["second"]
        adj[a].add(b)
        adj[b].add(a)
    found = {}
    for group in sorted(set(r["main"] for r in GROUPS.values())):
        todo = deque([(group, (group,))])
        while todo:
            k, path = todo.popleft()
            if k in found:
                continue
            assert GROUPS[k]["main"] == group
            found[k] = path
            for other in sorted(adj[k]):
                todo.append((other, (*path, other)))
    assert len(found) == len(GROUPS)
    return found


def coverage(data, out):
    reads = sets(data)
    words = {k: len(seq) for k, _, seq in data}
    assert len(data) == len(GROUPS) == len(reads)
    assert all(
        int(GROUPS[k]["words"]) == words[k]
        and int(GROUPS[k]["distinct_sevens"]) == len(reads[k])
        for k in reads
    )
    limit = 1 + max(int(v[-1]) for v in reads.values() if len(v))
    routes = paths()
    summary = []
    details = []
    for rule, keep in choices():
        retained = np.zeros(limit, dtype=bool)
        for k in keep:
            retained[reads[k]] = True
        for author in ("BB", "BH", "both"):
            allkeys = sorted(
                k for k in reads if author == "both" or k.startswith(author)
            )
            lost = [k for k in allkeys if k not in keep]
            orig = np.zeros(limit, dtype=bool)
            in_panel = np.zeros(limit, dtype=bool)
            for k in allkeys:
                orig[reads[k]] = True
                if k in keep:
                    in_panel[reads[k]] = True
            for k in lost if author != "both" else []:
                r = reads[k]
                f = GROUPS[k]["main"]
                details.append(
                    dict(
                        rule=rule,
                        record=k,
                        author=author,
                        group=f,
                        words=words[k],
                        distinct=len(r),
                        missing_anywhere=int((~retained[r]).sum()),
                        missing_in_panel=int((~in_panel[r]).sum()),
                        shared_with_main_label=len(
                            np.intersect1d(r, reads[f], assume_unique=True)
                        ),
                        path_to_main=" ".join(routes[k][::-1]),
                    )
                )
            summary.append(
                dict(
                    rule=rule,
                    panel=author,
                    records=len(allkeys),
                    skipped=len(lost),
                    words=sum(words[k] for k in allkeys),
                    skipped_words=sum(words[k] for k in lost),
                    all_distinct=int(orig.sum()),
                    absent_from_retained=int((orig & ~retained).sum()),
                    absent_from_same_panel=int((orig & ~in_panel).sum()),
                )
            )
    write(out / "coverage.csv", summary)
    write(out / "omissions.csv", details)
    return summary, details


if __name__ == "__main__":
    coverage(corpus(Path(sys.argv[1])), HERE)
