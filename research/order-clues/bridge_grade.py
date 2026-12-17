"""Frozen extension votes and direct replay of the masked span test."""

import json
import sys
from pathlib import Path
from collections import Counter
from bridge import write, digest, ROLES
from crossing_grade import overlap
from bridge_scores import sign


def main(out, raw=None):
    packet = json.loads((out / "bridge-extension.json").read_text())
    labels = packet["labels"]
    votes = {k: {} for k in labels}
    if raw is not None:
        assert digest((raw / "continuation.tsv").read_text()) == packet["sha256"]
        for reader in ("opal", "jasper"):
            for s in (raw / (reader + ".tsv")).read_text().splitlines():
                uid, kind, a, b, gloss = s.split("\t", 4)
                assert reader not in votes[uid]
                votes[uid][reader] = [kind, int(a), int(b), gloss]
        write(votes, out / "bridge-extension-votes.json")
    votes = json.loads((out / "bridge-extension-votes.json").read_text())
    assert set(votes) == set(labels)
    counts = Counter()
    spans = {}
    for uid, row in labels.items():
        assert set(votes[uid]) == {"opal", "jasper"}
        for kind, a, b, gloss in votes[uid].values():
            assert (kind in ("L", "N") and a == b == 0) or (
                kind in ("P", "F") and 1 <= a <= 8 < b <= 16
            ), (uid, kind, a, b)
        a, b = overlap(votes[uid])
        qualifies = 1 <= a <= 5 and b >= 12
        spans[uid] = [row["number"], row["role"], a, b, qualifies]
        counts[row["role"]] += int(qualifies)
    base = json.loads((out / "bridge-grade.json").read_text())["span_pass"]
    groups = {r: {row["number"] for row in base[r].values()} for r in ROLES}
    true = groups["linked"]
    nominal = {}
    for role in ("other", "order"):
        win = len(true - groups[role])
        loss = len(groups[role] - true)
        nominal[role] = [win, loss, sign(win, loss)]
    print(counts, nominal)
    write(
        dict(first_span_only=nominal, extended=counts, details=spans),
        out / "bridge-extension-score.json",
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
