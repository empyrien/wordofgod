"""Extend the two separately optimized selections per cell with the actual following words."""

import sys
from collections import Counter, defaultdict
from pathlib import Path
from blind import pack, shuffled
from edits import expand, key, pairs
from patterns import words
from sample_texts import source_map, table, write


def run(raw, out, private):
    choices = table(out, "address-best")
    if not choices:
        return
    targets = {r["id"]: r for r in table(out, "targets")}
    measured = words(raw)
    src = source_map(raw, {r[n] for r in choices for n in ("pin", "bb")})
    entries = defaultdict(list)
    audit = []
    for r in choices:
        cell = r["cell"]
        t = targets[r["target"]]
        p = t["pin"]
        assert r["pin"] == p
        q = r["bb"]
        k = int(r["first"]) - 1
        j = int(r["paragraph"])
        base = int(t["offset"])
        ends, stream, _ = src[q]
        chosen = tuple(measured[w] for w in stream[k : min(k + 12, ends[j - 1])])
        assert chosen[:3] == pairs(r["pattern"]) and chosen[3:6] == pairs(r["following"])
        if r["arm"] == "rival":
            chosen = chosen[:3] + chosen[3:6][::-1] + chosen[6:]
        for label, size in (("bestshort", 6), ("bestlong", 12)):
            part = chosen[:size]
            n = final = fresh = 0
            reason = "available"
            if len(part) < size:
                reason = "source exhausted"
            elif any(min(x) <= 0 for x in part):
                reason = "missing measurement"
            else:
                original = expand(part)
                n = len(original)
                fresh = sum(i > 38 for i in original)
                final = original[-1]
                if final > int(t["words"]):
                    reason = "destination exhausted"
            audit.append([cell, r["arm"], label, r["item"], key(part), n, final, fresh, reason])
            if reason != "available":
                continue
            seq = tuple(base + x for x in original)
            entries[label].append((cell, cell, r["arm"], p, seq))
            if r["arm"] == "main":
                mix = seq[: len(expand(part[:3]))]
                for a in range(3, size, 3):
                    group = seq[len(mix) : len(expand(part[: a + 3]))]
                    mix += shuffled(group, cell + str(a))
                assert sorted(mix) == list(seq)
                entries[label].append((cell, cell, "random", p, mix))
                entries[label].append((cell, cell, "prose", p, tuple(range(seq[0], seq[0] + n))))
    write(out, "address-next", "cell arm stage item instructions n final beyond38 status", audit)
    print(Counter(r[-1] for r in audit))
    for label, trials in sorted(entries.items()):
        pack(raw, out, private, label, trials, 5, src)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
