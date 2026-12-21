"""A recurrence test for agreement of name spelling and numerical distance."""

import sys
from pathlib import Path
import subprocess
import numpy as np
from collections import Counter
from materials import load, save, documents, family, stable, HERE
from segmentation import official
from archive import pages
from volumes import incidence, dice, BAGS
from recover import groups, scorer
from spacing import points, traces, proofs, scan, COLS
from volume_test import metric
from refrain_factor import keys
from spacing_read import spell
from interior import walk, scramble
from language import packet, nearby


def exclusions(D):
    seen = {k for u in groups()[0].values() for run in u for k in run}

    def digest(k):
        return stable(" ".join(w[0] for row in D[k].paragraphs.values() for w in row))

    names = {family(k) for k in seen}
    full = {digest(k) for k in seen}

    def keep(r):
        if not r:
            return None
        k = r["pin"]
        families = set(r.get("families", [family(k)]))
        if names & families or digest(k) in full:
            return None
        return r

    return keep


def do(rows, words, vv, exe, exe2):
    active = [(i, r) for i, (s, r) in enumerate(rows) if r]
    totals = np.zeros((3, len(vv)), dtype=np.int64)
    n = len(active)
    stats = Counter(works=n, unlinked=sum(r.get("families") == [] for i, r in active))
    if n < 2:
        return stats, totals, {}
    terms = [r for i, r in active]
    pins = [r["pin"] for r in terms]
    slots = {i: z for z, (i, r) in enumerate(active)}
    gold = [slots.get(i + 1, -1) for i, r in active]
    m, den = dice(incidence(terms), None)
    prefer = scorer(m, den)[0]
    positions = [traces(words[k], "words") for k in pins]
    assert all(positions)
    measures, event = scan(exe, positions, gold, vv, events=True)
    repeat, (multi, winner) = scan(exe2, positions, gold, vv[:1])
    assert np.array_equal(repeat[:, 0], measures[:, 0])
    for r, f in event.items():
        assert len(f) == measures[COLS.index("correct"), r]
        totals[0, r] = sum(prefer[i] == gold[i] for i in f)
    totals[1] = measures[COLS.index("correct")]
    totals[2] = measures[COLS.index("equations")]
    edges = {i: j for (i, j) in winner}
    together = {i: j for i, j in edges.items() if prefer[i] == j}
    picks = {pins[i]: pins[j] for i, j in together.items()}
    actual = {pins[i]: pins[j] for i, j in enumerate(gold) if j >= 0}
    success = {k: v for k, v in picks.items() if actual.get(k) == v}
    assert len(success) == totals[0, 0]
    stats["eligible"] = len(actual)
    stats["joint"] = len(picks)
    stats["joint_with_target"] = sum(k in actual for k in picks)
    stats["joint_hit"] = len(success)
    stats["spell_hit"] = sum(int(j >= 0 and prefer[i] == j) for i, j in enumerate(gold))
    stats["distance_hit"] = int(totals[1, 0])
    stats["equations"] = int(totals[2, 0])
    proof = {x + "-" + y: proofs(x, y, words, "words") for x, y in picks.items()}
    sequences = [walk(k, picks)[0] for k in picks]
    longest = max(map(len, sequences), default=0)
    tr = dict(
        pins=pins,
        actual=actual,
        joint=picks,
        confirmed=success,
        equations=proof,
        distance={pins[i]: pins[j] for i, j in edges.items()},
        spelling={pins[i]: pins[j] for i, j in enumerate(prefer) if j >= 0},
        longest=longest,
        paths=[v for v in sequences if len(v) >= 6],
    )
    return stats, totals, tr


def comparison(vals):
    return {n: metric(x) for n, x in zip(["joint", "distance", "equations"], vals)}


def main(src, folder, xhtml, temp):
    exes = []
    for tag in ("joint", "standard"):
        exe = Path(temp).resolve() / ("recur-" + tag)
        cmd = (
            ["c++", "-std=c++17", "-O3"]
            + (["-DCONVERGENCE"] if tag == "joint" else [])
            + [str(HERE / "spacing_scan.cpp"), "-o", str(exe)]
        )
        subprocess.run(cmd, check=True)
        exes.append(exe)
    D = documents(src, folder)
    D.update(official(xhtml))
    keep = exclusions(D)
    books = load("volumes-records.json.gz")
    books["archive"] = pages(load("archive-records.json.gz"), 4)
    vv = (keys(9999, 491936, True) @ BAGS.T).tolist()
    raw = {}
    stats = {}
    results = {}
    paths = {}
    packets = []
    signals = []
    for group, block in books.items():
        total = np.zeros((3, len(vv)), dtype=np.int64)
        count = Counter()
        longest = 0
        book_stats = {}
        for k, tr in block.items():
            rows = [(p, keep(r)) for p, r in tr]
            at = {r["pin"]: points(D[r["pin"]]) for _, r in rows if r}
            counts, scores, detail = do(rows, at, vv, *exes)
            book_stats[k] = counts
            total += scores
            count.update(counts)
            longest = max(longest, detail.get("longest", 0))
            print(
                group,
                k,
                counts["works"],
                counts["eligible"],
                counts["joint"],
                counts["joint_hit"],
                flush=True,
            )
            for route in detail.get("paths", []):
                for side in (-1, 1):
                    label = k + "/" + route[0] + "/" + str(side)
                    passage = spell(D, route, detail["equations"], side)
                    paths[label] = passage
                    if passage["prefix"] < 6:
                        continue
                    loc = passage["locations"][: min(12, passage["prefix"])]
                    stream = [x for x, y in loc]
                    alt = [y for x, y in loc]
                    for role, z in [
                        ("ordered", stream),
                        ("shuffled", scramble(stream)),
                        (
                            "neighbor" if all(alt) else "reversed",
                            alt if all(alt) else stream[::-1],
                        ),
                        ("prose", nearby(D, stream, len(stream))),
                    ]:
                        packets.append((label, role, z))
            raw[k] = detail
        stats[group] = total.tolist()
        signals.append(total)
        results[group] = dict(
            count=count, by_book=book_stats, longest=longest, tests=comparison(total)
        )
    count = sum((x["count"] for x in results.values()), Counter())
    results["pooled"] = dict(count=count, tests=comparison(sum(signals)))
    results["reading"] = packet(temp, "external", packets, 491937)
    print(results["pooled"], len(packets), flush=True)
    save("external.json", results)
    save("external-trials.json.gz", stats)
    save("external-details.json.gz", dict(books=raw, reading=paths))


if __name__ == "__main__":
    main(*sys.argv[1:])
