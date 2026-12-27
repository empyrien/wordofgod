"""Make a context packet, taking 40 words on either side of the requested forms.
python3 -B ruby_contexts.py RAW OLDER OUT PRIVATE
"""

import csv
import sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from random import Random

from four_given import books
from numeral_advice import write


def run(raw, older, o, d):
    o.mkdir(exist_ok=True, parents=True)
    d.mkdir(exist_ok=True, parents=True)
    entries = defaultdict(list)
    for r in csv.DictReader((o / "ruby-cases.csv").open()):
        q = r["group"]
        if q in ("ruby-wet-red", "ruby-wet-moving") or (
            r["work"][:2] in ("AB", "BH", "BB") and q in ("ruby-red", "wet-red")
        ):
            entries[r["work"]].append(r)
    res = []
    for p, f, l, w, ref in books(raw, older):
        if p not in entries:
            continue
        for z in entries[p]:
            j = int(z["at"]) - 1
            if z["group"] == "wet-red" and any(
                r["group"] == "ruby-wet-red" and int(r["at"]) == j for r in entries[p]
            ):
                continue
            assert int(z["paragraph"]) == ref(j)
            u = j + z["group"].count("-") + 1
            a = max(0, j - 40)
            b = min(len(w), u + 40)
            sent = " ".join(w[a:j] + ["⟦"] + w[j:u] + ["⟧"] + w[u:b])
            res.append(
                (
                    p,
                    int(z["paragraph"]),
                    j + 1,
                    z["group"],
                    a + 1,
                    b,
                    sha256(sent.encode()).hexdigest(),
                    sent,
                )
            )
    Random(6481284).shuffle(res)
    assert len(set(x[-2] for x in res)) == len(res)
    ids = [f"R{n:02}" for n in range(1, len(res) + 1)]
    write(
        o,
        "ruby-images",
        "id work para at group left right sha256",
        [[i, *r[:-1]] for i, r in zip(ids, res)],
    )
    write(
        d,
        "ruby-images-review",
        "id work para at group left right sha256 text",
        [[i, *r] for i, r in zip(ids, res)],
    )
    for r, i in zip(res, ids):
        (d / (i + ".txt")).write_text(r[-1] + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
