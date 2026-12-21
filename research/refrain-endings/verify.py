"""Reproduce the study from pinned local originals, blinded decisions and witness windows."""

from collections import Counter, defaultdict
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import agree
import longer
import prepare
import replay
import reuse
import score
import second
from choose import HERE, c, digest, select


def same(folder, local, reference=None):
    path = HERE / (reference or local)
    assert (folder / local).read_bytes() == path.read_bytes(), (
        f"{local} differs from {path.name}"
    )


def agreement(folder, n):
    data = second.index(HERE / f"agreement{n}.csv")
    assert data.keys() == second.index(folder / f"assessment{n}.csv").keys()
    assert all(
        x["agree"] in ("yes", "no") and x["reason"].strip() for x in data.values()
    )
    return data


def continuations(folder):
    data, first, second_reader = second.collect(folder)
    decision = agreement(folder, "16")
    openings = second.index(HERE / "results.csv")
    key = second.index(folder / "long-key.csv")
    assert len(data) == len(key) == 25 and key.keys() == data.keys()
    rows = []
    for case, row in key.items():
        prior = openings[row["previous"]]
        assert (prior["pin"], prior["version"]) == (row["pin"], row["arm"])
        joint = first[case]["complete"] == second_reader[case]["complete"] == "yes"
        assert joint == (case in decision)
        rows.append(
            dict(
                case=case,
                pin=row["pin"],
                arm=row["arm"],
                language=prior["language"],
                opening_agreed=prior["agreed"],
                T1=first[case]["complete"],
                T2=second_reader[case]["complete"],
                both=int(joint),
                compatible=decision.get(case, {}).get("agree", ""),
                repeated_T1=first[case]["repeated"],
                repeated_T2=second_reader[case]["repeated"],
            )
        )
    c.write(folder / "scores16.csv", rows)
    for arm in (*prepare.ARMS, "plain"):
        g = [x for x in rows if x["arm"] == arm]
        print(
            arm,
            "n, both, secondary agreement",
            len(g),
            sum(x["both"] for x in g),
            sum(x["compatible"] == "yes" for x in g),
        )
    for r in ("T1", "T2"):
        print(
            r,
            Counter(row[r] for row in rows),
            "flagged",
            sum(row["repeated_" + r] == "yes" for row in rows),
        )


def readings(folder):
    keys = second.index(folder / "replay-key.csv")
    summary = defaultdict(Counter)
    table = []
    for i in range(1, 7):
        r = f"V{i}"
        expected = {k for k, v in keys.items() if v["reader"] == r}
        source = second.index(folder / (r + ".csv"))
        votes = second.index(HERE / "votes" / (r + ".csv"))
        assert len(expected) == 9 and source.keys() == votes.keys() == expected
        for k, vote in votes.items():
            key = keys[k]
            assert digest(source[k]["text"]) == key["digest"]
            assert vote["complete"] in ("yes", "no") and vote["repeated"] in (
                "yes",
                "no",
            )
            assert None not in vote and vote["bridge"] and vote["rest"]
            assert vote["gloss"] or vote["complete"] == "no"
            group = (
                key["arm"]
                if key["pin"] == replay.WORK or key["arm"] == "plain"
                else "other"
            )
            summary[group][vote["complete"]] += 1
            table.append(
                {k: key[k] for k in ("reader", "case", "pin", "arm")}
                | dict(complete=vote["complete"], repeated=vote["repeated"])
            )
    c.write(
        folder / "replay-scores.csv",
        sorted(table, key=lambda r: (r["reader"], r["case"])),
    )
    print("manuscript and calibration votes", dict(summary))


def build(collection, folder):
    c.write(folder / "families.csv", select())
    same(folder, "families.csv")
    prepare.generate(collection, folder)
    same(folder, "key.csv")
    for i in range(1, 7):
        label = f"L{i}"
        packets = c.read(folder / (label + ".csv"))
        seals = {k["code"]: k for k in c.read(HERE / "key.csv") if k["reader"] == label}
        assert len({k["id"] for k in seals.values()}) == len(packets) == len(seals)
        assert all(digest(p["text"]) == seals[p["code"]]["digest"] for p in packets)
    agree.blind(agree.items(), folder)
    agreement(folder, "")
    same(folder, "unmasked.csv", "openings.csv")
    detail, counts = score.make()
    c.save(folder / "scores.json", counts)
    c.write(folder / "results.csv", detail)
    same(folder, "scores.json")
    same(folder, "results.csv")
    longer.make(folder)
    same(folder, "long-key.csv", "continuations.csv")
    second.build(folder)
    continuations(folder)
    replay.make(folder)
    same(folder, "replay-key.csv")
    same(folder, "replays.csv")
    readings(folder)
    c.write(folder / "reuse.csv", reuse.trace(collection))
    same(folder, "reuse.csv")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run with assertions enabled")
    with TemporaryDirectory() as d:
        tmp = Path(d)
        build(Path(sys.argv[1]), tmp)
        for name in ("scores16.csv", "replay-scores.csv"):
            same(tmp, name)
        print(
            "All assignment keys, placements, votes, cohorts and result files checked."
        )
