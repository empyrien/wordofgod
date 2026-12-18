"""Sensitivity of the two fixed joins to the visible bounds in NLAI BH1."""

from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import json
import sys
from trace_paths import index, texts, NAMES

A, B, C = "BH07576 BH11278 BH02122".split()


def local(k, dest, left, right):
    found = defaultdict(set)
    witnesses = []
    for name, tail, here in left[k]:
        head = NAMES[name] - tail
        for j, there in right.get((name, head), ()):
            if k == j:
                continue
            found[j].add(name)
            if j == dest:
                witnesses.append([name, tail, head, *here[:2], *there[:2]])
    scores = Counter(len(t) for t in found.values())
    top = max(scores, default=0)
    leaders = sorted(j for j, t in found.items() if len(t) == top)
    return dict(
        pair=[k, dest],
        proofs=witnesses,
        distinct=len(found.get(dest, ())),
        scores=dict(sorted(scores.items())),
        leaders=leaders,
        qualifies=top >= 2 and leaders == [dest],
    )


def audit(original, folder, edition):
    pi, extra = texts(original, folder, edition)
    output = {}
    for source, full, limit in [("inventory", pi, 49), ("official", pi | extra, 14)]:
        doc = full[B]
        assert len(doc[1].split()) == 10 and doc[1].endswith("فاستمعون")
        assert doc[2].startswith("بسم الله الحي") and doc[limit].endswith("ساجدون")
        assert doc[limit + 1].startswith("كذلك جعل الله")
        # The same work is the destination on one edge and source on the next.
        # Index all other works once and never let it vote for itself.
        left, right = index({k: v for k, v in full.items() if k != B}, True)
        for first, final in product([True, False], repeat=2):
            pages = {
                n: s
                for n, s in doc.items()
                if (first or n > 1) and (final or n <= limit)
            }
            a, b = index({B: pages}, True)
            offsets = {
                loc: before for (_, before), hits in b.items() for _, loc in hits
            }
            lengths = {tail + offsets[loc] for _, tail, loc in a[B]}
            (n,) = lengths
            combined = right.copy()
            for pair, extra_hits in b.items():
                combined[pair] = right.get(pair, []) + extra_hits
            incoming = local(A, B, left, combined)
            outgoing = local(B, C, a, right)
            tag = f"{source}/prefix-{int(first)}/suffix-{int(final)}"
            output[tag] = dict(words=n, incoming=incoming, outgoing=outgoing)
            print(
                tag,
                n,
                [
                    (v["distinct"], len(v["leaders"]), v["qualifies"])
                    for v in [incoming, outgoing]
                ],
            )
    Path("boundary-witness.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    audit(*sys.argv[1:])
