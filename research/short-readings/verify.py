"""Verify row text, source order, control words, prompt digests and paired scores."""

import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-openings"))

from audit import verify_grades, verify_positions, write
from exchange import read


def run(raw, out, private, names=("places",), grades=True):
    stages = [p + n for p in names for n in ("Start", "Long")]
    rows = verify_positions(raw, out, private, stages)
    groups = defaultdict(dict)
    for key, (stage, row, idx) in rows.items():
        group = row["group"]
        kind = row["kind"]
        if kind != "random":
            assert idx == sorted(set(idx))
        role = "long" if stage.endswith("Long") else "first"
        assert (kind, role) not in groups[group]
        groups[group][kind, role] = (key, idx)
    for g, items in groups.items():
        for k, side in items:
            code, seq = items[k, side]
            if side == "first":
                assert seq == items[k, "long"][1][: len(seq)]
            if k == "random":
                assert seq != items["main", side][1] and sorted(seq) == items["main", side][1]
            if k == "prose":
                assert seq == [(seq[0][0], seq[0][1] + i) for i in range(len(seq))]
    same = defaultdict(list)
    for key, (stage, row, idx) in rows.items():
        same[stage.endswith("Long"), row["sha256"]].append((key, row["group"], row["kind"]))
    repeated = []
    for (long, sha), matches in sorted(same.items()):
        if len(matches) < 2:
            continue
        for key, group, kind in sorted(matches):
            repeated.append(["full" if long else "opening", sha, len(matches), key, group, kind])
    write(out, "repeated-displays", "stage sha256 copies id group arm", repeated)
    if not grades:
        return
    labels = verify_grades(out, private, rows, stages)
    ol = {r["id"]: r for r in read(out, "overlap")}
    counts = Counter()
    data = []
    for g, items in sorted(groups.items()):
        for k, side in sorted(items):
            if side != "first":
                continue
            a = items[k, "first"][0]
            b = items[k, "long"][0]
            row = [g, k]
            passed = []
            for i in (a, b):
                grades_ = labels[i]
                hit = min(grades_.values()) == 3
                row.extend(
                    [
                        i,
                        grades_[1],
                        grades_[2],
                        int(hit),
                        ol[i]["words"],
                        ol[i]["joins"],
                        ol[i]["longest"],
                        ol[i]["longest_across"],
                        ol[i]["unseen_pairs"],
                    ]
                )
                passed.append(hit)
            verdict = int(all(passed))
            data.append(row + [verdict])
            counts[k, "n"] += 1
            counts[k, "both"] += verdict
    write(
        out,
        "outcomes",
        "group arm "
        + " ".join(
            f"{s}_{c}"
            for s in ("start", "full")
            for c in "id panel1 panel2 joint words gaps longest across unseen".split()
        )
        + " both",
        data,
    )
    print("Both lengths", [(k, n, counts[k, "both"]) for (k, a), n in counts.items() if a == "n"])


if __name__ == "__main__":
    run(
        *map(Path, sys.argv[1:4]),
        tuple(n for n in sys.argv[4:] if not n.startswith("-")) or ("places",),
        "--positions" not in sys.argv,
    )
