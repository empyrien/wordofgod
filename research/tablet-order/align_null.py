"""Parallel numerical sequences against alternative alphabets and keys keeping 176."""

from pathlib import Path
import subprocess
from itertools import combinations
from random import Random
import sys
import numpy as np
from materials import documents, family, save, load, holm, HERE
from volumes import TO, BAGS
from key176 import AA, MM
from refrain_factor import keys
from refrain_exact import vector
from crossing import alpha
from aligned import sequences, SORTED
from volume_test import metric

TAGS = [
    "present",
    "types",
    "cases",
    "max",
    "present176",
    "types176",
    "cases176",
    "max176",
]


def execute(out, m, rows, group, labels, focus):
    pins = {k: i for i, k in enumerate(sorted({k for k, z in rows}))}
    data = [[m, len(group), *focus, len(rows), len(labels)], group]
    data.extend([pins[pin], len(row), *row] for pin, row in rows)
    payload = "".join(" ".join(map(str, line)) + "\n" for line in data)
    payload += "".join(" ".join(map(str, line)) + "\n" for line in labels.tolist())
    v = subprocess.run(
        [str(out)], input=payload, text=True, capture_output=True, check=True
    )
    return np.fromstring(v.stdout, dtype=np.int64, sep=" ").reshape(len(labels), 8)


def brute(m, rows, classes, labels, focus):
    count = [0, 0]
    types = [set(), set()]
    last = [0, 0]
    for (k, u), (h, v) in combinations(rows, 2):
        if k == h:
            continue
        for i in range(len(u) - m + 1):
            for j in range(len(v) - m + 1):
                same = False
                hit = False
                changes = set()
                for a, b in enumerate(zip(u[i:], v[j:])):
                    p, q = b
                    if labels[p] != labels[q]:
                        break
                    same |= p == q
                    hit |= {p, q} == set(focus)
                    if classes[p] != classes[q]:
                        changes.add(labels[p])
                    w = a + 1
                    if w >= m and same and len(changes) >= 2:
                        for t in range(int(hit) + 1):
                            count[t] += 1
                            last[t] = max(last[t], w)
                            types[t].add(
                                tuple(
                                    sorted((tuple(u[i : i + w]), tuple(v[j : j + w])))
                                )
                            )
    return sum(([int(c > 0), len(r), c, y] for c, r, y in zip(count, types, last)), [])


def reference(out):
    rng = Random(176492)
    cases = 0
    for m in (3, 4, 5, 6):
        for rep in range(5):
            rows = [(j // 2, [rng.randrange(9) for _ in range(10)]) for j in range(8)]
            rows += [
                (101, [0, 8, 4, 2, 7, 1, 3, 6, 2, 1]),
                (102, [0, 8, 4, 5, 7, 0, 3, 6, 2, 1]),
            ]
            classes = [0, 1, 2, 3, 4, 5, 6, 7, 7]
            test = np.array(
                [[1, 1, 2, 3, 4, 2, 6, 7, 7]]
                + [[rng.randrange(1, 4) for _ in range(8)] + [0] for i in range(9)]
            )
            test[:, 8] = test[:, 7]
            got = execute(out, m, rows, classes, test, (2, 5))
            for key, q in zip(test, got):
                expected = brute(m, rows, classes, key, (2, 5))
                assert expected == q.tolist(), (q, expected)
                cases += 1
    return cases


def restricted(n):
    # With alif and lam fixed the written form الاقدم forces ق=100, د=4,
    # م=40. المهيمن then forces ه=5 and {ي, ن}={10, 50}.
    base = keys(0, 176033, True)[0]
    rng = np.random.default_rng(176033)
    z = np.tile(base, (n + 1, 1))
    for b in ["بجوزحط", "ين", "كسعفص", "رشتثخذضظ"]:
        ix = [alpha.index(t) for t in b]
        z[1:, ix] = rng.permuted(z[1:, ix], axis=1)
    assert np.all(z @ vector(AA) == 176) and np.all(z @ vector(MM) == 176)
    return z


def main(src, folder, work):
    out = Path(work) / "align-scan"
    subprocess.run(
        ["c++", "-O3", "-std=c++17", str(HERE / "align_scan.cpp"), "-o", str(out)],
        check=True,
    )
    summary = dict(reference=reference(out))
    print("validated", summary, flush=True)
    D = {
        k: d
        for k, d in documents(src, folder).items()
        if k == family(k) and not d.marked
    }
    group = [SORTED.index(t) for t in SORTED]
    observed = load("aligned.json")
    examples = load("aligned-records.json.gz")
    saved = {}
    p = {}
    for method, n in [("pronoun", 5), ("all", 4)]:
        style = method + "/bounded"
        old = observed[style]
        tally = sum(
            c.get("eligible", 0) for k, c in old.items() if k.isdigit() and int(k) >= n
        )
        distinct = sum(len(rows) for k, rows in examples[style].items() if int(k) >= n)
        x = [
            (k, [i for i, p, j in z])
            for k, z in sequences(D, method, True)
            if len(z) >= n
        ]
        for lab, key in [
            ("standard", keys(9999, 176491, True)),
            ("conditioned", restricted(9999)),
        ]:
            tag = method + "/" + lab
            vals = key @ BAGS.T
            trials = execute(out, n, x, group, vals, (TO[AA], TO[MM]))
            assert trials[0, :4].tolist() == [
                int(tally > 0),
                distinct,
                tally,
                max(0, old["longest_eligible"]),
            ], (trials[0], tally, distinct)
            saved[tag] = trials.tolist()
            result = {k: metric(w) for k, w in zip(TAGS, trials.T)}
            if lab == "standard":
                p[tag] = result["present"]["p"]
            summary[tag] = dict(
                metrics=result,
                second_172=float(
                    np.mean(vals[1:, TO["المنان"]] == vals[1:, TO["العلام"]])
                ),
            )
            print(
                tag,
                [(u["observed"], round(u["null"], 3), u["p"]) for u in result.values()],
                flush=True,
            )
    summary["holm"] = holm(p)
    save("align-null.json", summary)
    save("align-null-trials.json.gz", saved)


if __name__ == "__main__":
    main(*sys.argv[1:])
