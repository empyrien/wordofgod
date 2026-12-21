"""Independently count distinct shorter starts and check the reported spacing bound."""

import csv
import json
from pathlib import Path

HERE = Path(__file__).parent
data = json.loads((HERE / "counts.json").read_text(encoding="utf8"))
rows = []
for item in data["surviving_relaxed_pairs"]:
    hits = item["all_matches"]
    positions = sorted(set(x["center"] for x in hits))
    starts = sorted(set(i for h in hits for i in h["shorter_sixgram_starts"]))
    best = []
    for j, p in enumerate(positions):
        best.append(
            1 + max((best[i] for i in range(j) if positions[i] + 9 <= p), default=0)
        )
    assert max(best) == item["maximum_dispersed_sites"]
    rows.append(
        dict(
            longer="{pin}.{paragraph}".format(**item["longer"]),
            shorter="{pin}.{paragraph}".format(**item["shorter"]),
            max_dispersed=max(best),
            distinct_starts=len(starts),
            starts=" ".join(map(str, starts)),
        )
    )
assert sorted(r["distinct_starts"] for r in rows) == [1] * 6 + [3]
with (HERE / "relaxed.csv").open("w", encoding="utf8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
