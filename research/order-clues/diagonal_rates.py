"""Compare the four candidate subject associations under masked ordering."""

from collections import Counter
from pathlib import Path
from hashlib import sha256
import sys
from diagonal_packet import SLOPES, LETTERS, N
from read_screen import load
from number_lookup import write


def tally(items):
    out = {}
    for s in SLOPES:
        records = [[r["readers"][a] for a in "ab"] for r in items]
        for v in items:
            assert all(
                set(t["points"]) == {str(j) for j in SLOPES} for t in v["readers"].values()
            )
        unique = [[r["best"] == [s] for r in row] for row in records]
        plausible = [[r["points"][str(s)] >= 1 for r in row] for row in records]
        strong = [[r["points"][str(s)] == 2 for r in row] for row in records]

        def count(table):
            totals = [sum(v) for v in zip(*table)]
            return dict(
                a=totals[0],
                b=totals[1],
                joint=sum(map(all, table)),
                both_rows=[i for i, w in enumerate(table, 1) if all(w)],
            )

        out[str(s)] = dict(unique=count(unique), plausible=count(plausible), strong=count(strong))
    return out


def convert(folder, packet, previous=None):
    folder = Path(folder)
    d = load(packet)
    ret = [dict(subject=j + 1, readers={}) for j in range(N)]
    raw = {}
    for reader, form in d["packets"].items():
        src = (folder / f"{reader}-questions.tsv").read_bytes()
        assert sha256(src).hexdigest() == form["sha256"]
        ix = {r["uid"]: r for r in form["rows"]}
        assert len(ix) == N and set(x["row"] for x in ix.values()) == set(range(1, N + 1))
        if previous is not None:
            lines = previous["raw"][reader]
        else:
            lines = (folder / f"{reader}-votes.tsv").read_text(encoding="utf8").splitlines()
        raw[reader] = lines
        assert len(lines) == N
        for line in lines:
            uid, ratings, pick, gloss, issue = line.split("\t")
            assert len(ratings) == 4 and set(ratings) <= set("012")
            picked = "" if pick == "?" else pick
            assert set(picked) <= set(LETTERS) and len(set(picked)) == len(picked)
            entry = ix[uid]
            rec = ret[entry["row"] - 1]["readers"]
            assert reader not in rec
            choices = dict(zip(LETTERS, entry["slopes"]))
            assert sorted(choices.values()) == sorted(SLOPES)
            pts = {str(s): int(y) for s, y in zip(entry["slopes"], ratings)}
            best = sorted(choices[v] for v in picked)
            rec[reader] = dict(uid=uid, points=pts, best=best)
    assert all(set(r["readers"]) == set("ab") for r in ret)
    broken = []
    for r in ret:
        for reader, m in r["readers"].items():
            if any(m["points"][str(t)] < max(m["points"].values()) for t in m["best"]):
                broken.append([reader, m["uid"]])
    obj = dict(
        note="Same AI model (gpt-6.2-sol) in separate masked sessions, no human review. Each session chose from four shuffled options for each subject. Zero denotes opaque or incompatible, one plausible, two particularly apt. Preserve reader preference independently of ratings and leave errors unchanged. Wrapping to row one is a control. Slopes 0, 1, -1 and 2 correspond to gaps 1, 7, -5 and 13.",
        table=tally(ret),
        n_best={
            a: dict(sorted(Counter(str(len(r["readers"][a]["best"])) for r in ret).items()))
            for a in "ab"
        },
        preferred_below_max=broken,
        rows=ret,
        raw=raw,
    )
    if previous is not None:
        assert obj == previous
    return obj


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--check":
        convert(*sys.argv[2:4], load(sys.argv[4]))
    else:
        write(convert(*sys.argv[1:3]), sys.argv[3])
