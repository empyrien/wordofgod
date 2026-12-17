"""Score shared spans. Do not expose the held-back half during this step."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
from bridge import ROLES, digest, write, records, load
from crossing_grade import overlap


def capture(out, raw):
    packet = json.loads((out / "bridge-packets.json").read_text())
    votes = defaultdict(dict)
    for j in range(4):
        assert digest((raw / f"blind{j}.tsv").read_text()) == packet["hashes"][j]
        for r in ("reed", "pine"):
            for s in (raw / f"{r}{j}.tsv").read_text().splitlines():
                uid, kind, a, b, gloss = s.split("\t", 4)
                assert packet["labels"][uid]["sheet"] == j and r not in votes[uid]
                a, b = int(a), int(b)
                assert (kind in ("P", "F") and 1 <= a <= b <= 8) or (
                    kind in ("L", "N") and a == b == 0
                ), (r, j, uid, kind, a, b)
                votes[uid][r] = [kind, a, b, gloss]
    write(votes, out / "bridge-votes.json")


def check(text, out, mode=""):
    packet = json.loads((out / "bridge-packets.json").read_text())
    votes = json.loads((out / "bridge-votes.json").read_text())
    selection = json.loads((out / "bridge-selection.json").read_text())["sample"]
    runs = load(out / "bridge-ledger.json.gz")["runs"]
    assert set(packet["labels"]) == set(votes)
    counts = {role: Counter() for role in ROLES}
    passes = defaultdict(dict)
    targets = defaultdict(list)
    for uid, row in packet["labels"].items():
        role = row["role"]
        n = row["number"]
        assert set(votes[uid]) == {"reed", "pine"}
        a, b = overlap(votes[uid])
        t = tuple(text[k][i - 1] for k, i in row["words"])
        assert digest(" ".join(t)) == row["digest"]
        ln = b - a + 1 if a else 0
        counts[role][ln] += 1
        if mode == "--show" or (mode == "--review" and ln >= 6):
            print(uid, role, n, " ".join(t), [a, b], votes[uid], sep="\t")
        if ln >= 6:
            d = passes[role][uid] = dict(number=n, bounds=[a, b])
            if role in ["linked", "other"]:
                src, slot, dest, ctrl = selection[n - 1]
                d["exclusive"] = []
                for h in (src, dest if role == "linked" else ctrl):
                    k, i, j = runs[h]
                    d["exclusive"].append(
                        sum(t[r] != text[k][j + r] for r in range(a - 1, b))
                    )
                d["exclusive"].reverse()
                d["matches"] = []
                targets[t[a - 1 : b]].append(d)
    if targets:
        first = {t[0] for t in targets}
        lengths = {len(t) for t in targets}
        for k, w in text.items():
            for i, s in enumerate(w):
                if s in first:
                    for n in lengths:
                        if i + n <= len(w):
                            for d in targets.get(w[i : i + n], []):
                                d["matches"].append([k, i + 1])
    return dict(lengths=counts, span_pass={r: passes[r] for r in ROLES})


if __name__ == "__main__":
    out = Path(sys.argv[2])
    if len(sys.argv) > 3 and not sys.argv[3].startswith("--"):
        capture(out, Path(sys.argv[3]))
    grade = check(records(sys.argv[1]), out, sys.argv[-1])
    if not sys.argv[-1].startswith("--"):
        write(grade, out / "bridge-grade.json")
        print(grade["lengths"])
        print({r: len(v) for r, v in grade["span_pass"].items()})
