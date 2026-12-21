"""Commit a dictionary of forecasts indexed by the exact locations of source windows.
Reading the candidate book lexicon here does not look for the answer positions.
"""

from collections import defaultdict
from hashlib import sha256
import sys
from pathlib import Path
import json
from stage import normalize, read
from circle_text import quran, printlist, ALT, conjunctions, BASMALA
from nine_frame import form
from three_inserts import OMIT
from positions import val
from number_lookup import table


def dump(data, path):
    Path(path).write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf8"
    )


def sources(cache, simple, prior):
    items = defaultdict(list)

    def add(t, ref, kind):
        if len(t) != 4:
            return
        for cut in range(2):
            if cut and (not t[0].startswith("و") or len(t[0]) == 1):
                continue
            w = (t[0][cut:], *t[1:])
            if sum(map(len, w)) == 19:
                items[w].append((kind, ref, cut))

    for j, t in printlist(cache).items():
        add(t.split(), "pi" + str(j), "listed")
    for j, t in ALT.items():
        add(t.split(), "alt" + str(j), "listed")
    for j, _, t in table(prior):
        add(conjunctions(normalize(t)).split(), "list" + str(j), "listed")
    for r, w in quran(simple, "simple").items():
        start = 4 if r.endswith(".1") and r != "1.1" and w[:4] == BASMALA.split() else 0
        for j in range(start, len(w) - 3):
            add(w[j : j + 4], f"{r}@{j + 1}", "verse" if len(w) - start == 4 else "part")
    return items


def vocabulary(cache):
    d = {"BB": set(), "BH": set()}
    for k, i, t in read(cache):
        if k in OMIT:
            continue
        for w in conjunctions(t).split():
            if form(w) and val(w[1:]) > 0:
                d[k[:2]].add(w)
    assert len(d["BB"]) == 498 and len(d["BH"]) == 625
    return d


def ident(w):
    return sha256(" ".join(w).encode()).hexdigest()[:24]


def run(cache, simple, prior):
    data = sources(cache, simple, prior)
    d = vocabulary(cache)
    index = {"BB": defaultdict(set), "BH": defaultdict(set)}
    for key, words in d.items():
        for t in words:
            index[key][val(t[1:])].add(t)
    assert index["BB"][209] == index["BH"][209] == {"نرجو"}
    calls = []
    stats = {}
    for w, refs in sorted(data.items()):
        weight = val("".join(w))
        assert weight > 0
        x = weight // 4 if weight % 4 == 0 else None
        bb = sorted(index["BB"].get(x, []))
        bh = sorted(index["BH"].get(x, []))
        calls.append([ident(w), weight, x, bb, bh, sorted(refs)])
    assert len({v[0] for v in calls}) == len(calls)
    for label in ["listed", "verse", "part", "any"]:
        group = [v for v in calls if label == "any" or any(r[0] == label for r in v[-1])]
        stats[label] = dict(
            all=len(group),
            strict=sum(
                any(not r[-1] and (r[0] == label or label == "any") for r in v[-1]) for v in group
            ),
            divisible=sum(bool(v[2]) for v in group),
            unique_bb=sum(len(v[3]) == 1 for v in group),
            unique_bh=sum(len(v[4]) == 1 for v in group),
            union=sum(len(set(v[3] + v[4])) == 1 for v in group),
            same=sum(len(v[3]) == 1 and v[3] == v[4] for v in group),
        )
    return data, dict(
        fields=[
            "hash96",
            "sum",
            "mean_if_whole",
            "BB_options",
            "BH_options",
            "sources_group_reference_waw_removed",
        ],
        vocabulary={k: len(v) for k, v in d.items()},
        summaries=stats,
        calls=calls,
    )


if __name__ == "__main__":
    _, data = run(*sys.argv[1:4])
    dump(data, sys.argv[4])
    print(data["summaries"])
    print(sha256(Path(sys.argv[4]).read_bytes()).hexdigest())
