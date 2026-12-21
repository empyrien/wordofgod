"""Recompute all six-work paths for all comparison alphabets."""

import sys
import subprocess
from pathlib import Path
from collections import Counter
from materials import documents, family, HERE, load, save
from divisions import prepare, change
from spacing import scan, points, traces, COLS
from volumes import BAGS, W
from refrain_factor import keys


def variants(D, base):
    fa = prepare(D, "fa")
    ar = prepare(D, "ar")
    for label, opt in [
        ("unchanged", []),
        ("fa", [fa]),
        ("ar", [ar]),
        ("both", [fa, ar]),
    ]:
        docs, at, _ = change(D, opt, base)
        for unit in ["letters", "words"] if not opt else ["words"]:
            yield label, unit, docs, at


def anchors(at, unit, A, B, v):
    offset = 3 + 2 * (unit == "words")
    matches = [
        (x, y)
        for y in at[B]
        for x in at[A]
        if x[0] == y[0] and x[offset + 1] + y[offset] == v[x[0]]
    ]
    assert len({x[0] for x, y in matches}) >= 2
    return [
        [W[x[0]], x[1], x[2], y[1], y[2], x[offset + 1], y[offset], v[x[0]]]
        for x, y in matches
    ]


def neighbors(docs, trail, anchors):
    coords = [anchors[0][0][1:3]] + [t[0][3:5] for t in anchors]
    output = {}
    for side, step in [("before", -1), ("after", 1)]:
        output[side] = [
            docs[k].word(p, j - 1 + step) for k, (p, j) in zip(trail, coords)
        ]
    return output


def main(src, folder, temp):
    D = documents(src, folder)
    base = {k: points(d) for k, d in D.items()}
    pins = sorted(
        k for k, d in D.items() if family(k) == k and not d.marked and base[k]
    )
    v = (keys(999, 491930, True) @ BAGS.T).tolist()
    exe = Path(temp).resolve() / "spacing-windows"
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-O3",
            "-DWINDOWS",
            str(HERE / "spacing_scan.cpp"),
            "-o",
            str(exe),
        ],
        check=True,
    )
    main_trials = load("spacing-trials.json.gz")["data"]
    opt_trials = load("divisions-traces.json.gz")
    saveall = {}
    for label, unit, docs, at in variants(D, base):
        seq = [traces(at[k], unit) for k in pins]
        m, paths = scan(exe, seq, [-1] * len(pins), v, windows=True)
        ref = (
            main_trials["global/" + unit]
            if label == "unchanged"
            else opt_trials[label]["scores"]["global"]
        )
        assert m.tolist() == ref
        assert set(paths) == set(
            i for i, n in enumerate(m[COLS.index("longest")]) if n >= 6
        )
        examples = []
        counts = Counter()
        for r, starts in paths.items():
            for j, row in sorted(starts.items()):
                assert len(row) == len(set(row)) == 6 and row[0] == j
                trail = [pins[q] for q in row]
                proof = [
                    anchors(at, unit, a, b, v[r]) for a, b in zip(trail, trail[1:])
                ]
                loc = neighbors(docs, trail, proof)
                examples.append(dict(key=r, trail=trail, witnesses=proof, **loc))
                counts[r] += sum(int(all(w)) for w in loc.values())
        saveall[label + "/" + unit] = examples
        print(
            label,
            unit,
            len(paths),
            len(examples),
            sum(counts.values()),
            counts[0],
            flush=True,
        )
    save("windows.json.gz", saveall)


if __name__ == "__main__":
    main(*sys.argv[1:])
