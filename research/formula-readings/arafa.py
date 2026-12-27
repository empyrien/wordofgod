"""Collate three ordered tahlil sequences using the recorded page readings.
python3 -B arafa.py RAW QURAN_JSON SIMPLE OUT
"""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

from moon_limits import source
from numeral_advice import alphabet, records, write

HERE = Path(__file__).resolve().parent
FC = HERE.parent / "friday-counts"
sys.path.insert(0, str(FC))
from counts import ref, tahlil, tokens


def parse(s, k, u):
    if s == "-":
        return None

    def coord(code):
        if code == "e":
            return (k, len(u[k]))
        v, _, i = code.rpartition(".")
        if not v:
            v = k
        assert 1 <= int(i) <= len(u[v])
        return (v, int(i))

    a, b = ("1:e" if s == "=" else s).split(":")
    w, h = coord(a), coord(b)
    order = lambda z: tuple(map(int, z[0].split("."))) + (z[1],)
    assert order(w) <= order(h)
    return w, h


def endpoint(z):
    return f"{z[0]}.{z[1]}"


def shared(x, y):
    c = 0
    for a, b in zip(reversed(x), reversed(y)):
        if a != b:
            break
        c += 1
    return c


def run(r, j, t, o):
    o.mkdir(exist_ok=True, parents=True)
    src = source(j, t)
    q = src["simple"]
    u = {ref(k): tokens(" ".join(v)) for k, v in q.items()}
    assert all(len(u[ref(k)]) == len(w) for k, w in q.items())
    sites = {key: tuple(tahlil(w)) for key, w in u.items() if tuple(tahlil(w))}
    assert len(sites) == 36 and sum(map(len, sites.values())) == 37
    # Independently verify the source list against the Friday collation.
    coll = list(csv.DictReader((HERE / "data/arafa-collation.csv").open()))
    assert [x["verse"] for x in coll] == list(sites)
    litany = json.loads((FC / "align.json").read_text())["litany"]
    anchors = [
        (a["verse"], int(row["paragraph"]), a["ending"])
        for row in litany["rows"]
        for a in row["anchors"]
    ]
    assert [
        (row["verse"], int(row["B_para"]), u[row["verse"]][p + 3])
        for row in coll
        for p in sites[row["verse"]]
    ] == anchors
    _, v = alphabet(r)
    pb, bw = next((b, [v[i] for i in w]) for p, _, _, b, w in records(r, ("BB",)) if p == "BB00041")
    for row in litany["rows"]:
        para = row["paragraph"]
        w = bw[pb[para - 2] : pb[para - 1]]
        assert (
            sum(1 for i in range(len(w) - 2) if w[i : i + 3] == ["لا", "اله", "الا"])
            == row["strict"]
        ), para
    counts = Counter()
    loc = []
    ends = []
    comp = []
    prev = None
    linecounts = Counter()
    for x in coll:
        k = x["verse"]
        ix = sites[k]
        n = len(ix)
        line = x["A_lines"].split()
        assert len(line) == (n if x["A"] != "-" else 0)
        for a in line:
            linecounts[a] += 1
        assert bool(x["M_page"]) == (x["M"] != "-")
        for tag in "AMB":
            b = parse(x[tag], k, u)
            if b is None:
                continue
            (w, a), (h, z) = b
            assert w.split(".")[0] == h.split(".")[0] == k.split(".")[0]
            assert int(w.split(".")[1]) <= int(k.split(".")[1]) <= int(h.split(".")[1])
            if w == k:
                assert a <= ix[0] + 1
            if h == k:
                assert z >= ix[-1] + 4
            counts[tag, "locations"] += 1
            counts[tag, "recited"] += n
            counts[tag, "written"] += n - int(k == "3.18" and tag == "M")
            counts[tag, "extended"] += x[tag] != "="
            loc.append(
                [
                    tag,
                    k,
                    n,
                    endpoint(b[0]),
                    endpoint(b[1]),
                    int(x[tag] != "="),
                    int(k == "3.18" and tag == "M"),
                ]
            )
        a, m, b = (parse(x[s], k, u) for s in "AMB")
        if a and m and b:
            common = a == m
            win = "both" if a == m == b else "A" if a == b else "M" if m == b else "neither"
            comp.append(
                [
                    k,
                    int(not common),
                    win,
                    int(x["B"] == "="),
                    int(b[0] == a[0]),
                    int(b[0] == m[0]),
                    int(b[1] == a[1]),
                    int(b[1] == m[1]),
                ]
            )
        c, d = map(int, k.split("."))
        for name, p in [("list", prev), ("chapter", f"{c}.{d - 1}")]:
            if p in u:
                ends.append([name, p, k, shared(u[p], u[k]), int(a is None), int(m is None)])
        prev = k
    assert sum(linecounts.values()) == 35
    assert [a for a, w in u.items() if w[-4:] == ["تبارك", "الله", "رب", "العالمين"]] == ["7.54"]
    assert ["فتبارك", "الله", "رب", "العالمين"] == u["40.64"][-4:]
    w = bw[pb[36] : pb[37]]
    assert "تبارك الله رب العالمين هو الحي" in " ".join(w)
    assert "هو فاني تؤفكون تبارك الله" in " ".join(w)
    results = [
        [s, *(counts[s, k] for k in ("locations", "written", "recited", "extended"))] for s in "AMB"
    ]
    print("sites formulas expanded nondefault", results)
    print("contested", [(k, j, default) for k, h, j, default, *_ in comp if h])
    print("shared special", [k for k, h, j, default, *_ in comp if j == "both" and not default])
    print("candidate endings", [x for x in ends if x[3] >= 2])
    print("lines", linecounts)
    write(
        o,
        "arafa-counts",
        "source locations formulas_visible_by_identification expanded_formulas nondefault_boundaries",
        results,
    )
    write(o, "arafa-ranges", "source verse expanded start stop nondefault second_implicit", loc)
    write(
        o, "arafa-pairs", "verse disputed matches default_B begins_A begins_M ends_A ends_M", comp
    )
    write(o, "arafa-suffix", "rule before verse words absent_A absent_M", ends)
    write(
        o, "arafa-lines", "page line formulas", [[*a.split("."), c] for a, c in linecounts.items()]
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
