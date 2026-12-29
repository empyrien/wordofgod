"""Choose destinations and source addresses before inspecting later words, then read."""

import sys
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from blind import pack, results, shuffled
from edits import expand, key, pairs
from patterns import LABELS, words
from sample_texts import source_map, table, tag, write


def choose(out):
    """Uses only the saved readings and source triples. Never loads a text."""
    grade = {k: v for study in LABELS for k, v in results(out, study).items()}
    select(out, grade, table(out, "targets"), table(out, "sources"), table(out, "matches"))


def select(out, grade, targets, sources, matches, prefix="", distinct_family=False):
    hits = defaultdict(list)
    for site in sources:
        hits[site["pattern"]].append(site)
    by = defaultdict(list)
    for match in matches:
        t, edit = match["target"], match["item"]
        if int(match["hits"]) and grade[edit, "edit"]["pass"]:
            by[t].append((edit, match["edit"]))
    rows = []
    lost = []
    for t in targets:
        target = t["id"]

        def available(pattern):
            return [s for s in hits[pattern] if not distinct_family or t["family"] != s["family"]]

        options = [(e, p) for e, p in by[target] if available(p)]
        if not options:
            lost.append([target, "no approved exact match"])
            continue
        item, pattern = min(options, key=lambda r: tag(f"admit/{r[0]}"))

        def priority(s):
            return tag(f"continue/{item}/{s['pin']}/{s['first']}")

        options_here = available(pattern)
        site = min(options_here, key=priority)
        rows.append(
            [
                target,
                t["pin"],
                item,
                pattern,
                len(options),
                len(options_here),
                site["pin"],
                site["paragraph"],
                site["first"],
                int(t["family"] == site["family"]),
                priority(site),
            ]
        )
    write(
        out,
        prefix + "starts",
        "target pin item pattern choices sources bb paragraph first shared priority",
        rows,
    )
    write(out, prefix + "no-start", "target note", lost)
    print("Selected", len(rows), "of", len(rows) + len(lost), "targets")


def change(steps, label):
    possibles = set(permutations(steps)) - {steps}
    return min(possibles, key=lambda p: tag(f"other/{label}/{key(p)}"), default=steps)


def control_sets(item, opening, extra):
    original = expand(opening)
    alt = ()
    random = ()
    for j in range(0, len(extra), 3):
        alt += change(extra[j : j + 3], item + str(j))
        fresh = expand(opening + extra[: j + 3])[len(expand(opening + extra[:j])) :]
        random += shuffled(fresh, item + str(j))
    full = expand(opening + extra)
    nnew = len(full) - len(original)
    return {
        "main": full,
        "reordered": expand(opening + alt),
        "scrambled": original + random,
        "append": original + tuple(range(original[-1] + 1, original[-1] + nnew + 1)),
        "prose": tuple(range(original[0], original[0] + len(full))),
    }


def run(raw, out, private):
    follow(raw, out, private, words(raw), table(out, "targets"))


def follow(raw, out, private, measured, inventory, prefix="", stage_prefix="further"):
    starts = table(out, prefix + "starts")
    if not starts:
        return
    targets = {q["id"]: q for q in inventory}
    src = source_map(raw, {r[auth] for r in starts for auth in ("pin", "bb")})
    rows = []
    stages = {stage_prefix + duration: [] for duration in ("short", "long")}
    for spec in starts:
        t, p, q, item = spec["target"], spec["pin"], spec["bb"], spec["item"]
        dest = targets[t]
        off = int(dest["offset"])
        n = int(dest["words"])
        ends, stream, _ = src[q]
        j = int(spec["paragraph"])
        k = int(spec["first"]) - 1
        size = len(pairs(spec["pattern"]))
        assert size in (3, 4, 5)
        visible = 38 if size == 3 else 60
        assert (0 if j == 1 else ends[j - 2]) <= k and k + size <= ends[j - 1]
        counts = tuple(measured[w] for w in stream[k : min(k + size + 6, ends[j - 1])])
        original = counts[:size]
        assert original == pairs(spec["pattern"])
        assert min(expand(original)) > 1 and max(expand(original)) <= visible
        for length, stage in ((3, stage_prefix + "short"), (6, stage_prefix + "long")):
            extra = counts[size : length + size]
            reason = "available"
            fresh = last = kept = 0
            if len(extra) < length:
                reason = "source exhausted"
            elif any(min(x) <= 0 for x in extra):
                reason = "missing measurement"
            else:
                pos = expand(original + extra)
                last = pos[-1]
                kept = len(pos)
                fresh = sum(i > visible for i in pos)
                if last > n:
                    reason = "destination exhausted"
            if reason == "available":
                selections = control_sets(item, original, extra)
                for arm, pos in selections.items():
                    assert len(pos) == len(set(pos)) == kept
                    assert min(pos) >= 1 and max(pos) <= n
                    stages[stage].append((t, item, arm, p, tuple(off + i for i in pos)))
            rows.append([t, item, stage, key(extra), kept, last, fresh, reason])
    write(out, prefix + "next", "target item stage extra words final beyond_visible status", rows)
    print(Counter(r[-1] for r in rows))
    for study, trials in stages.items():
        if trials:
            pack(raw, out, private, study, trials, 7, src)


if __name__ == "__main__":
    if sys.argv[1] == "choose":
        choose(Path(sys.argv[2]))
    else:
        run(*map(Path, sys.argv[1:4]))
