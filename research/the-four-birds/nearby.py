"""Descriptive follow-up only. Include two passages at the SAME end of a work."""

from collections import defaultdict
from itertools import combinations
from pathlib import Path
import sys

from ends import c, HERE


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    for r in c.read(HERE / "literal.csv"):
        groups[r["pin"], r["source"]].append(r)
    rows = []
    for (pin, source), hits in sorted(groups.items()):
        ds = defaultdict(list)
        for a, b in combinations(hits, 2):
            later = int(b["word"]) - int(a["word"])
            earlier = int(b["position"]) - int(a["position"])
            if 6 <= later <= 250 and abs(earlier) >= 6:
                order = "forward" if earlier > 0 else "reversed"
                ds[a["side"], b["side"], order].append((later, earlier, a, b))
        for (start, end, order), opps in sorted(ds.items()):
            later, earlier, a, b = min(opps, key=lambda t: t[:2])
            rows.append(
                dict(
                    pin=pin,
                    source=source,
                    start=start,
                    end=end,
                    order=order,
                    pairs=len(opps),
                    later_gap=later,
                    source_shift=earlier,
                    first_word=a["word"],
                    second_word=b["word"],
                    source_a=a["position"],
                    source_b=b["position"],
                    phrase_a=a["phrase"],
                    phrase_b=b["phrase"],
                )
            )
    c.write(out / "nearby.csv", rows)
    return rows


if __name__ == "__main__":
    main(Path(sys.argv[1]))
