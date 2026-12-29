"""Mix exact, displaced and continuous selections without exposing their labels to the readers."""

import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-openings"))

from across import source_map, tag, write
from quotations import make as quotations
from temple import make as addresses


def extended(raw, rows):
    texts = source_map(raw, {triple[0] for q in rows.values() for triple in q.values()})
    for g, v in sorted(rows.items()):
        p, z, k = v["main"]
        a = min(z[0], len(texts[p][2]) - len(z) + 1)
        assert a > 0
        v["prose"] = (p, list(range(a, a + len(z))), k)
        order = [
            q for j, q in sorted(enumerate(z), key=lambda b: (b[0] >= k, tag(f"perm/{g}/{b[0]}")))
        ]
        v.setdefault("random", (p, order, k))
    return texts


def prepare(raw, rows, out, private, name, min_packets=1):
    texts = extended(raw, rows)
    n = max(min_packets, max(len(a) for a in rows.values()))
    # One alternative of a given trial per packet. Deal shorter trials to the least loaded packets.
    groups = defaultdict(list)
    for g, v in sorted(rows.items(), key=lambda r: (-len(r[1]), tag("group/" + r[0]))):
        available = sorted(range(1, n + 1), key=lambda k: (len(groups[k]), tag(g + str(k))))
        for arm, k in zip(sorted(v, key=lambda t: tag("order/" + g + "/" + t)), available):
            p, z, cut = v[arm]
            assert sorted(set(z)) == sorted(z)
            assert all(1 <= i <= len(texts[p][2]) for i in z)
            assert 0 < cut < len(z)
            if arm != "random":
                assert z == sorted(z)
            groups[k].append((g, arm, p, z, cut))
    for stage, opening in [(name + "Start", True), (name + "Long", False)]:
        entries = []
        local = []
        for k in range(1, n + 1):
            items = []
            for g, arm, p, z, cut in groups[k]:
                idx = z[:cut] if opening else z
                words = " ".join(texts[p][2][j - 1] for j in idx)
                code = tag(f"{stage}/{g}/{arm}")[:8]
                entries.append([code, k, g, arm, p, " ".join(map(str, idx)), tag(words)])
                items.append((code, words))
            for panel in (1, 2):
                mixed = sorted(items, key=lambda r: tag(f"read/{stage}/{panel}/{r[0]}"))
                (private / f"{stage}-{k}-{panel}.txt").write_text(
                    "".join(q + " " + w + "\n" for q, w in mixed)
                )
            local += items
        assert len(set(q[0] for q in entries)) == len(entries)
        write(out, stage + "-key", "id packet group kind work positions sha256", sorted(entries))
        write(private, stage + "-all", "id text", sorted(local))
    print(
        name,
        len(rows),
        len(local),
        n,
        "packets per panel",
        [len(groups[k]) for k in range(1, n + 1)],
    )


def run(raw, out, private, quran):
    results = addresses(raw, out)
    results.update(quotations(raw, out, quran))
    prepare(raw, results, out, private, "places")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
