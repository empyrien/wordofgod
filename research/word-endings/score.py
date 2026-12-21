"""Tabulate cutoff readings and the exact paired randomization comparison."""

from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import sys
from packets import c, HERE, packets, PLAIN, VERB


def archive(src, out):
    for fname in ("assignment.csv", "eligibility.csv", "full-key.csv"):
        (out / fname).write_bytes((src / fname).read_bytes())
    for paths, output in [
        ([f"W{i:02d}" for i in range(1, 21)], "readings"),
        (["full"], "reference"),
    ]:
        results = []
        for who in paths:
            orders = [
                line.split()[0]
                for line in (src / (who + ".txt")).read_text().splitlines()
            ]
            with (src / (who + ".tsv")).open(encoding="utf-8") as h:
                rows = list(csv.reader(h, delimiter="\t", quoting=csv.QUOTE_NONE))
                assert [r[0] for r in rows] == orders, who
                for label, category, gloss, reason in rows:
                    assert category in ("V", "N", "O", "U") and gloss and reason, who
                    results.append(
                        dict(label=label, category=category, gloss=gloss, reason=reason)
                    )
        c.write(out / (output + ".csv"), results)


def score(data, out):
    assignments = c.read(data / "assignment.csv")
    reader = {r["label"]: r for r in c.read(data / "readings.csv")}
    assert len(reader) == len(assignments) == 182
    gold = {r["label"]: r["category"] for r in c.read(data / "reference.csv")}
    truth = {r["pin"]: gold[r["label"]] for r in c.read(data / "full-key.csv")}
    assert Counter(truth.values()) == Counter(V=30, N=1)
    blocks = defaultdict(Counter)
    kinds = defaultdict(Counter)
    joint = defaultdict(dict)
    scored = []
    readers = defaultdict(set)
    for row in assignments:
        label = row["label"]
        a = int(row["visible"])
        n = int(row["packet"])
        readers[n, a].add(label.split("-")[0])
        rec = reader[label]
        kind = row["kind"]
        v = int(rec["category"] == "V")
        category = rec["category"]
        condition = "marked" if a else "plain"
        kinds[condition + "/" + ("filler" if kind not in ("test", "madda") else kind)][
            category
        ] += 1
        if kind == "test":
            assert row["last"] == (VERB if a else PLAIN)
            assert truth[row["pin"]] == "V" and row["pin"] != "BH00286"
            blocks[n][a] += v
            assert a not in joint[row["pin"]]
            joint[row["pin"]][a] = category
        if kind == "madda":
            assert truth[row["pin"]] == "N"
    assert (
        len(readers) == 20 and len(set(next(iter(x)) for x in readers.values())) == 20
    )
    assert len(joint) == 30 and len(blocks) == 10
    for n, tally in sorted(blocks.items()):
        scored.append(
            dict(packet=n, marked=tally[1], plain=tally[0], delta=tally[1] - tally[0])
        )
    changes = [r["delta"] for r in scored]
    observed = sum(changes)
    ref = Counter(
        sum(x * y for x, y in zip(changes, signs, strict=True))
        for signs in product((1, -1), repeat=len(scored))
    )
    at_least = sum(n for k, n in ref.items() if k >= observed)
    p = at_least / ref.total()
    c.save(
        out / "result.json",
        dict(
            counts=kinds,
            changes=changes,
            difference=observed,
            tail=at_least,
            total=ref.total(),
            p=p,
            criterion_met=bool(observed >= 6 and p <= 0.01),
            cross_tab_marked_then_plain=Counter(r[1] + r[0] for r in joint.values()),
            null={str(k): n for k, n in sorted(ref.items())},
        ),
    )
    print(kinds, changes, observed, at_least, ref.total(), p)
    c.write(out / "blocks.csv", scored)


def verify(base):
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        packets(base, out)
        for f in ("assignment.csv", "full-key.csv", "eligibility.csv"):
            assert (out / f).read_bytes() == (HERE / f).read_bytes(), f
        score(HERE, out)
        for f in ("blocks.csv", "result.json"):
            assert (out / f).read_bytes() == (HERE / f).read_bytes()
        print("Selection, allocation and all scores reproduced.")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
