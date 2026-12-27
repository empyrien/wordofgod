"""python3 -B prior_compare.py OUT PRIOR_CSV"""

import csv
import sys
from collections import defaultdict
from pathlib import Path


def main():
    out, prior = map(Path, sys.argv[1:])
    with (out / "hits.csv").open() as f:
        hits = defaultdict(list)
        for r in csv.DictReader(f):
            hits[r["pin"], r["paragraph"], r["qa_paragraph"]].append(r)
    with prior.open() as f:
        old = [r for r in csv.DictReader(f) if r["bab_id"] == "BB00002"]
    with (out / "prior-comparison.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ["pin", "paragraph", "qa_paragraph", "prior_words", "current_longest", "candidate_rows"]
        )
        for r in old:
            k = r["bahaullah_id"], r["bahaullah_paragraph"], r["bab_paragraph"]
            h = hits[k]
            w.writerow(
                [*k, r["words_shared"], max([int(x["matched"]) for x in h], default=0), len(h)]
            )


if __name__ == "__main__":
    main()
