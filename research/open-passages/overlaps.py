"""Find the longest contiguous runs (whole and across each new join).
python3 -B overlaps.py RAW DATA
"""

import csv
import sys
from pathlib import Path

from strips import records, source_map, tag, write


def candidates(raw, data):
    rows = []
    for part in (
        "open",
        "next",
        "persian",
        "extra",
        "actions",
        "after",
        "bridge",
        "full",
        "spacing",
        "extended",
    ):
        f = data / (part + "-key.csv")
        if not f.exists():
            continue
        rows.extend([(part, k) for k in csv.DictReader(f.open())])
    assert len({r["id"] for _, r in rows}) == len(rows)
    sources = source_map(raw, {r["work"] for _, r in rows})
    for part, r in rows:
        _, w, display = sources[r["work"]]
        idx = [int(i) - 1 for i in r["positions"].split()]
        text = " ".join(display[i] for i in idx)
        assert tag(text) == r["sha256"]
        joins = [k for k in range(1, len(idx)) if idx[k - 1] + 1 != idx[k]]
        yield (part, r["id"], r["kind"], r["work"]), tuple(w[i] for i in idx), joins


def coverage(raw, data):
    measure(raw, data, list(candidates(raw, data)))


def measure(raw, data, targets):
    # All contiguous subspans of the selected fragments. A joined span must contain both sides.
    needed = set()
    for _, w, _ in targets:
        for i in range(len(w) - 1):
            for j in range(i + 2, len(w) + 1):
                needed.add(w[i:j])
    hits = {}
    for p, f, l, b, w in records(raw):
        for i, bc in enumerate(zip(w, w[1:])):
            if bc not in needed:
                continue
            k = 2
            while True:
                gram = w[i : i + k]
                if gram not in needed:
                    break
                hits.setdefault(gram, (p, i + 1))
                if i + k == len(w):
                    break
                k += 1
    allrows = []
    edges = []
    for key, w, joins in targets:
        best = (1, 0)
        result = {k: (0, 0) for k in joins}
        for i in range(len(w)):
            for j in range(i + 2, len(w) + 1):
                if w[i:j] not in hits:
                    break
                candidate = (j - i, -i)
                best = max(best, candidate)
                for k in joins:
                    if i < k < j:
                        result[k] = max(result[k], candidate)

        def span(score):
            length, x = score
            start = -x
            p, t = hits.get(w[start : start + length], ("", 0))
            return [length, start + 1 if length else 0, p, t]

        allrows.append(
            [
                *key,
                len(w),
                len(joins),
                *span(best),
                sum(v[0] == 0 for v in result.values()),
                max([v[0] for v in result.values()], default=0),
            ]
        )
        for k, v in result.items():
            edges.append([*key, k, *span(v)])
    write(
        data,
        "overlap",
        "stage id kind work words joins longest from_word example at unseen_pairs longest_across",
        allrows,
    )
    write(data, "joins", "stage id kind work after length from_word example at", edges)


if __name__ == "__main__":
    coverage(*map(Path, sys.argv[1:]))
