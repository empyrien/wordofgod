"""Create the independent masked prefix task from the locked first code and sample.
python3 -B research/formula-readings/closing_match.py RAW OUTPUT PRIVATE
"""

import sys
from collections import Counter
from pathlib import Path
from random import Random

from closing import HERE, SEED, data, fingerprint, read
from numeral_advice import write


def make(sample, votes):
    assert len(votes) == len({v["id"] for v in votes})
    scored = {x["id"]: x for x in votes}
    assert scored.keys() == {q["id"] for q in sample if q["coder"] == "1"}
    change = [q for q in sample if scored.get(q["id"], {}).get("primary") == "C"]
    pool = [q for q in sample if scored.get(q["id"], {}).get("primary") != "C"]
    chooser = Random(SEED)
    output = []
    for q in sorted(change, key=lambda x: (-int(x["k"]), x["id"])):
        k = int(q["k"])
        options = [r for r in pool if int(r["k"]) > k]
        c = chooser.choice(options) if options else None
        if c:
            pool.remove(c)
        output.append((q, c, k, scored[q["id"]]["second"] == "C", len(options)))
    print(
        "C",
        len(output),
        "eligible",
        sum(c is not None for _, c, *_ in output),
        "both",
        sum(both for q, c, k, both, n in output if c),
    )
    return output


def prefix(source, t, k):
    assert int(t["k"]) >= k

    def get(j):
        i = int(t["start" + j]) - 1
        return source[t["work" + j]][2][i : i + 4 + k]

    a, b = get("1"), get("2")
    assert len(a) == 4 + k and a[:-1] == b[:-1] and fingerprint(a[:4]) == t["phrase_sha256"]
    assert (a[-1] != b[-1]) == (k == int(t["k"]))
    return a[:-1]


def run(r, o, private):
    sample = read(HERE / "data" / "closing-sample.csv")
    votes = read(HERE / "data" / "closing-first.csv")
    chosen = make(sample, votes)
    source, _ = data(r)
    assigns = []
    for n, (q, c, k, both, count) in enumerate(chosen, 1):
        if not c:
            continue
        for role, t in [("change", q), ("control", c)]:
            words = prefix(source, t, k)
            assigns.append([n, t["id"], k, role, int(both), count, fingerprint(words), words])
    Random(SEED).shuffle(assigns)
    codes = []
    prompts = []
    identical = Counter()
    for i, r in enumerate(assigns, 1):
        label = f"P{i:04d}"
        identical[r[-2]] += 1
        codes.append([label, *r[:-1]])
        prompts.append(label + "  " + " ".join(r[-1]))
    print(
        "prefixes",
        len(prompts),
        "unique",
        len(identical),
        "max per",
        max(identical.values(), default=0),
    )
    o.mkdir(exist_ok=True, parents=True)
    private.mkdir(exist_ok=True, parents=True)
    write(o, "closing-key", "label pair sample k role both eligible prefix_sha256", codes)
    (private / "prefixes.txt").write_text("\n".join(prompts) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
