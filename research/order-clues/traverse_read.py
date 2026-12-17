"""Read masked judgments, preserve every span, then check overlap in the originals."""

from collections import Counter, defaultdict
from pathlib import Path
import sys
import json
from traverse import ROLES, digest, write, records, rawwords, load
from crossing_grade import overlap


def capture(folder, raw):
    packet = json.loads((folder / "traverse-packets.json").read_text())
    votes = defaultdict(dict)
    for i, expected in enumerate(packet["hashes"]):
        assert digest((raw / f"blind{i}.tsv").read_text()) == expected
        for reader in ("ash", "cedar"):
            for line in (raw / f"{reader}{i}.tsv").read_text().splitlines():
                uid, kind, a, b, gloss = line.split("\t", 4)
                assert packet["labels"][uid]["sheet"] == i and reader not in votes[uid]
                votes[uid][reader] = [kind, int(a), int(b), gloss]
    write(votes, folder / "traverse-votes.json")


def grade(original, folder, mode=""):
    text = records(original)
    labels = json.loads((folder / "traverse-packets.json").read_text())["labels"]
    votes = json.loads((folder / "traverse-votes.json").read_text())
    assert set(labels) == set(votes)
    result = {}
    hist = {r: Counter() for r in ROLES}
    passed = {r: Counter() for r in ROLES}
    targets = defaultdict(list)
    scored = load(folder / "traverse-scored.json.gz")
    for uid, label in labels.items():
        v = votes[uid]
        assert set(v) == {"ash", "cedar"}
        for kind, x, y, g in v.values():
            assert (kind in ["F", "P"] and 1 <= x <= y <= 8) or (
                kind in ["L", "N"] and x == y == 0
            ), (uid, kind, x, y)
        a, b = overlap(v)
        ln = b - a + 1 if a else 0
        t = rawwords(text, label["loc"])
        assert digest(" ".join(t)) == label["digest"]
        loc = label["loc"][1][a - 1 : b] if a else []
        role = label["role"]
        hist[role][ln] += 1
        d = result[uid] = dict(
            n=label["n"],
            role=role,
            bounds=[a, b],
            length=ln,
            adjacent=sum(j == i + 1 for i, j in zip(loc, loc[1:])),
        )
        if ln >= 6:
            passed[role][label["method"]] += 1
            if role != "ordinary":
                d["matches"] = []
                targets[t[a - 1 : b]].append(d)
        if mode == "--show" or (mode == "--review" and role != "ordinary" and ln >= 5):
            print(
                uid,
                label["n"],
                label["rule"],
                role,
                " ".join(t),
                d["bounds"],
                v,
                sep="\t",
            )
    if targets:
        initial = {seq[0] for seq in targets}
        widths = sorted({len(seq) for seq in targets})
        for k, w in text.items():
            for i, t in enumerate(w):
                if t in initial:
                    for a in widths:
                        if i + a <= len(w):
                            for d in targets.get(w[i : i + a], []):
                                d["matches"].append([k, i + 1])
    pool = []
    for uid, d in result.items():
        if d["role"] != "linked":
            continue
        lab = labels[uid]
        row = scored[lab["rule"]][lab["index"]]
        pool.append([uid, d["n"], d["length"], len(row["offsets"]), row["score"]])
    pool.sort(key=lambda r: (-r[2], -r[4], r[1]))
    if not mode:
        print("hist", hist, "passed", passed, "ranking", pool[:5])
        write(
            dict(lengths=hist, spans=passed, ranking=pool, items=result),
            folder / "traverse-grade.json",
        )


if __name__ == "__main__":
    folder = Path(sys.argv[2])
    opt = sys.argv[3] if len(sys.argv) > 3 else ""
    if opt and not opt.startswith("--"):
        capture(folder, Path(opt))
        opt = ""
    grade(sys.argv[1], folder, opt)
