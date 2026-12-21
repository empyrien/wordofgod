"""Post-selection sensitivity and intact-clause comparisons in BH00181."""

from collections import Counter
from pathlib import Path
import sys
import numpy as np

from crossing import HASHES, read, tokens, structure, val, sha256, write

PIN = "BH00181"


def joint(w, omit=False):
    indices = set(structure(w))
    total, result = 0, []
    for j, x in enumerate(w, 1):
        total += val(x) - (x.count("ء") if omit else 0)
        if j in indices and total % 19 == 0:
            result.append((j, x, total))
    return result


def shuffle(w):
    assert w[104] == "طاووس" and w[165] == "الحزن" and w[59] == "استزين"
    assert [j for j, x, v in joint(w)] == [52, 60, 105, 166]
    rows = [w[i : i + 6] for i in range(0, 138, 6)]
    assert all(
        r[:2] == ("الا", "ان") and r[4] == "قد" and r[5].startswith("است") for r in rows
    )
    rng = np.random.default_rng(230019)
    counts = Counter()
    examples = []
    for _ in range(10000):
        p = rng.permutation(23)
        u = sum((rows[i] for i in p), ()) + w[138:]
        seq = joint(u)
        counts["all"] += 1
        if len(seq) < 4:
            continue
        counts["qualify"] += 1
        counts["exactly_four"] += len(seq) == 4
        (a, x, _), (b, y, _), (c, z, _) = seq[-3:]
        frame = a <= 138 and a % 6 == 0 and b <= 138 and b % 6 == 3 and c == 166
        if frame and len(examples) < 3:
            examples.append(
                dict(order=(p + 1).tolist(), locations=[j for j, x, v in seq])
            )
        counts["same_slots"] += frame
        counts["same_three"] += [x, y, z] == ["استزين", "طاووس", "الحزن"]
    return dict(counts=counts, examples=examples)


def report(paths):
    assert tuple(sha256(Path(p).read_bytes()).hexdigest() for p in paths) == HASHES
    queries = [
        "استزين طاووس الحزن",
        "طاووس الحزن",
        "استزين طاوس الحزن",
        "طاوس الحزن",
        "جل اسم قلم ادراك",
        "قبل كل كفر افتي",
        "چگونه بودم",
    ]
    found = {s: [] for s in queries}
    sermon = {}
    for p in paths:
        for k, n, t in read(p):
            if k == PIN and n in (22, 23):
                sermon[n] = tokens(t)
            if not any(s in t for s in queries):
                continue
            source = tokens(t)
            for s in queries:
                frag = tuple(s.split())
                for j, x in enumerate(source):
                    if x == frag[0] and source[j : j + len(frag)] == frag:
                        found[s].append([k, n, j + 1])
    w = sermon[22]
    tests = {}
    for key, change in [
        ("inventory", {}),
        ("single_waw", {105: "طاوس"}),
        ("hidden", {82: "الخفاء"}),
        ("both", {82: "الخفاء", 105: "طاوس"}),
        ("no_final_hamza_on_name", {142: "الثا"}),
        ("omit_standalone_hamza_value", {}),
    ]:
        assert w[81] == "الخفي" and w[141] == "الثاء"
        u = tuple(change.get(j, x) for j, x in enumerate(w, 1))
        omit = key == "omit_standalone_hamza_value"
        tests[key] = [joint(u, omit), joint(sermon[23], omit)]
    return dict(variants=tests, clause_control=shuffle(w), occurrence_positions=found)


if __name__ == "__main__":
    write(report(sys.argv[1:3]), Path(sys.argv[3]) / "crossing-sermon.json")
