"""Make blinded reading trials. Only IDs, locations and hashes leave the private directory."""

import random
import sys
from hashlib import sha256
from pathlib import Path

from asr_words import read
from numeral_advice import alphabet, records, write


def h(s):
    return sha256(s.encode()).hexdigest()


def make(raw, out, d):
    d.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(103108)
    sources = []
    for r in read("asr-runs"):
        if r["eligible"] == "1":
            seq = r["unedited"].split()
            assert len(seq) == int(r["words"]) >= 8
            sources.append((r["rule"] + "-" + r["first"], "-", 0, 0, seq))
    counts = [len(r[-1]) for r in sources]
    assert len(counts) == 4
    _, v = alphabet(raw)
    # A uniformly chosen work among those having a sufficiently long paragraph.
    works = {"ar": [], "fa": []}
    for p, f, l, b, t in records(raw, ("BH", "BB")):
        if (
            l in works
            and p not in ("BB00007", "BB00010")
            and max(y - x for x, y in zip([0] + b, b)) >= 2 * max(counts)
        ):
            works[l].append(p)
    req = {}
    for l, pool in works.items():
        for p, n in zip(rng.sample(pool, len(counts)), counts, strict=True):
            req[p] = (l, n)
    for p, f, l, b, t in records(raw, ("BH", "BB")):
        if p not in req:
            continue
        ll, n = req.pop(p)
        assert l == ll
        i, lo, hi = rng.choice(
            [(i, x, y) for i, (x, y) in enumerate(zip([0] + b, b), 1) if y - x >= 2 * n]
        )
        x = rng.randint(lo, hi - n)
        seq = [v[k] for k in t[x : x + n]]
        sources.append((l, p, i, x - lo + 1, seq))
    assert not req and len(sources) == 12
    rng.shuffle(sources)
    truth = []
    for j, (label, p, par, first, seq) in enumerate(sources, 1):
        assert len(set(seq)) >= 4
        lines = [tuple(seq)]
        while len(lines) < 20:
            vals = tuple(rng.sample(seq, len(seq)))
            if vals not in lines:
                lines.append(vals)
        rng.shuffle(lines)
        key = 1 + lines.index(tuple(seq))
        body = "\n".join(f"{i:02d} {' '.join(t)}" for i, t in enumerate(lines, 1))
        slug = f"J{j:02d}"
        (d / (slug + ".txt")).write_text(body + "\n")
        truth.append([slug, label, p, par, first, len(seq), key, h(" ".join(seq)), h(body)])
    write(
        out,
        "asr-language-key",
        "set source work paragraph first_word words correct line_sha256 packet_stripped_sha256",
        truth,
    )


if __name__ == "__main__":
    make(*map(Path, sys.argv[1:]))
