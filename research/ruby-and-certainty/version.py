"""Unclustered collation in the second inventory, with no change to the original score."""

from collections import Counter
from pathlib import Path
from hashlib import sha256
import sys
import census
from census import c

KEEP = "BB00003 BH00006 BH00073 BH00376 BH05197".split()


def collect(base, spec):
    before = c.inv.SNAPSHOT
    digests = {}
    links = []
    stats = Counter()
    try:
        c.inv.SNAPSHOT = spec
        for k, _, raw in c.inv.records(base):
            digests[k] = sha256(raw).hexdigest()
            group = k[:2]
            stats[group + "_records"] += 1
            total = 0
            for p, paragraph in enumerate(c.inv.paragraphs(raw), 1):
                w = c.inv.normalize(paragraph).split()
                total += len(w)
                records = list(census.targets(group, k, k, p, w))
                letters = {r["code"] for r in records}
                if census.FOUR <= letters:
                    stats[group + "_complete"] += 1
                if {"I", "Y"} <= letters:
                    links.extend(
                        [k, p, r["i"], r["code"], r["token"]]
                        for r in records
                        if r["code"] in "IY"
                    )
            stats[group + "_nonempty"] += int(total > 0)
    finally:
        c.inv.SNAPSHOT = before
    return dict(totals=dict(stats), ruby_certitude=sorted(links)), digests


def main(old, new, out):
    a, x = collect(old, c.OLD)
    b, y = collect(new, c.NEW)
    out.mkdir(exist_ok=True, parents=True)
    c.save(
        out / "versions.json",
        dict(
            before=c.OLD["commit"],
            after=c.NEW["commit"],
            original=a,
            updated=b,
            added=sorted(y.keys() - x.keys()),
            removed=sorted(x.keys() - y.keys()),
            byte_changes=sorted(k for k in x.keys() & y.keys() if x[k] != y[k]),
            source_checks={k: dict(before=x[k], after=y[k]) for k in KEEP},
        ),
    )
    print(a, b)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
