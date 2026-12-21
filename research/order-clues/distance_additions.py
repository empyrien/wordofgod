"""Carry the old-score benchmark into the reading set. Include all tied starts."""

from pathlib import Path
import sys
import numpy as np
from distance_old import transitions, sliding_sums, Background
from distance_windows import regions, uniform
from distance_joins import arrays
from stride_model import LANG, Model, study, AR, FA
from read_streams import family
from read_screen import load
from number_lookup import write


def run(paths, folder):
    model = Model(paths)
    old = [Background() for _ in LANG]
    for b in study(paths[0]):
        if len(b.w) < 309:
            continue
        s = sliding_sums(transitions(model, b.w), 45)
        cum = [np.r_[0, np.cumsum([w in g for w in b.w])] for g in (AR, FA)]
        tags = regions(cum, 308)
        for c, m in enumerate(old):
            idx = np.flatnonzero(tags == c)
            m.add(b.k, family(b.k), s[idx], idx)
    rank = {l: m.summary() for l, m in zip(LANG, old)}
    baseline = load(Path(__file__).with_name("distance-old.json"))["background"]["45"]
    assert sum(v["starts"] for v in rank.values()) == baseline["starts"]
    assert max(v["peak_sum_micro"] for v in rank.values()) == baseline["peak_sum_micro"]
    screen = load(Path(__file__).with_name("distance-windows.json"))
    _, meta, values, reg = arrays(folder)
    # All planned choices other than the BB eighth-step tie have a unique location.
    tie = [t for t in screen["chosen"] if t["ties"] > 1]
    assert len(tie) == 1
    t = tie[0]
    assert t["author"] == "BB" and t["method"] == "total"
    d = t["step"]
    hits = []
    for k, _, n, i in meta:
        if not k.startswith("BB") or n <= d * 44:
            continue
        v = uniform(values[i : i + n, d - 2], d, 45)
        if max(v) < t["score"]:
            continue
        tags = regions([np.r_[0, np.cumsum(reg[i : i + n, c])] for c in range(2)], d * 44)
        hits.extend(
            [
                [k, int(z + 1)]
                for z in np.flatnonzero((v == t["score"]) & (tags == LANG.index(t["language"])))
            ]
        )
    assert sorted(hits)[0] == [t["pin"], t["position"]] and len(hits) == t["ties"]
    # If a global sustained peak ties, enumerate the same list of positions independently.
    extras = []
    for q in screen["statistics"]:
        a = q["peak"]
        if q["method"] != "sustained" or a["step"] not in (6, 7, 8):
            continue
        if a["ties"] == 1:
            extra = [[a["pin"], a["position"]]]
        else:
            assert q["author"] == "BB" and a["step"] == 8
            extra = []
            for k, _, n, i in meta:
                if not k.startswith("BB") or n <= 352:
                    continue
                v = uniform(values[i : i + n, 6], 8, 15)
                r = np.minimum.reduce([v[b : b + n - 352] for b in (0, 120, 240)])
                extra.extend([[k, int(z + 1)] for z in np.flatnonzero(r == a["score"])])
            assert len(extra) == a["ties"]
        extras.append(
            dict(author=q["author"], gap=a["step"], score=a["score"], locations=sorted(extra))
        )
    return dict(old=rank, total_ties=sorted(hits), sustained=extras)


if __name__ == "__main__":
    write(run(sys.argv[1:3], sys.argv[3]), sys.argv[4])
