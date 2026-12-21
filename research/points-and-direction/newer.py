"""Test the fixed rules on the second snapshot, without cross-release pooling."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from sources import HERE, inv, pack, table, save
from connector import verb_rows
from chain import hits, series
from directions import motion, cue


def texts(path, manifest):
    # Reuse the exact same read-only inventory checker, changing only
    # the manifest during this iterator. Do not read withheld items.
    previous = inv.SNAPSHOT
    try:
        inv.SNAPSHOT = manifest
        yield from inv.records(Path(path))
    finally:
        inv.SNAPSHOT = previous


def check(x):
    for row in verb_rows(x):
        if row[3] == "name" or row[6:8] != ["و", "ثم"]:
            continue
        yield (row[2], row[3], row[4], row[5], row[10], row[12])


def work(k, raw):
    return pack(k, ((n, inv.normalize(p)) for n, p in enumerate(inv.paragraphs(raw), 1)))


def main(old, new):
    second = json.loads((HERE / "newer.json").read_text())
    original = dict(inv.SNAPSHOT)
    available = {k for k, _, _ in texts(new, second)}
    previous, kept, sites = {}, {}, {}
    stats = Counter()
    for k, _, raw in texts(old, original):
        if k not in available:
            stats[k[:2] + ".no_longer_in_scope"] += 1
            continue
        previous[k] = sha256(raw).digest()
        x = work(k, raw)
        kept[k] = sha256(" ".join(x.w).encode()).digest()
        sites[k] = list(check(x))
    old_contexts = {r[-1] for s in sites.values() for r in s}
    added, events, elements = [], [], []
    for k, _, raw in texts(new, second):
        a = k[:2]
        stats[a + ".all"] += 1
        if sha256(raw).digest() == previous.get(k):
            stats[a + ".unchanged"] += 1
            stats[a + ".unchanged_openings"] += len(sites[k])
            continue
        x = work(k, raw)
        status = (
            "added"
            if k not in previous
            else "surface"
            if sha256(" ".join(x.w).encode()).digest() == kept[k]
            else "edited"
        )
        stats[a + "." + status] += 1
        updates = list(check(x))
        added.append([k, status, len(x.w), len(sites.get(k, [])), len(updates)])
        for phase, data in (("before", sites.get(k, [])), ("after", updates)):
            for r in data:
                events.append([k, status, phase, *r, int(r[-1] in old_contexts)])
        if a == "BH":
            for order, positions in series(hits(x.w)):
                markers = {i: cue(t) for i, t in enumerate(x.w) if cue(t)}
                elements.append(
                    [
                        k,
                        status,
                        order,
                        x.refs(positions),
                        *motion(x, positions[0], positions[-1], markers),
                    ]
                )
    assert sum(v for k, v in stats.items() if k.endswith(".all")) == len(available)
    save(
        "delta.json",
        dict(
            counts=stats,
            BH07160_unchanged=("BH07160" in previous and all(s[0] != "BH07160" for s in added)),
        ),
    )
    table("changed.csv", "id delta words n_before n_after", added)
    table("retest.csv", "id delta phase loc person order short exact prefix12 seen", events)
    table("new-elements.csv", "id delta order positions nearest before inside after", elements)
    print(dict(stats), len(events), len(elements))


if __name__ == "__main__":
    main(*sys.argv[1:])
