"""Carry every four-step prefix forward at its actual address. Separate from the five-step result."""

import sys
from collections import Counter, defaultdict
from pathlib import Path

from edits import pairs, key
from extend import follow
from patterns import codes, paragraphs, words
from sample_texts import table, write


def run(raw, out, private):
    targets = table(out, "five-targets")
    books = {r["id"]: r["pin"] for r in targets}
    search = defaultdict(list)
    for row in table(out, "five-choices"):
        for arm in ("edit", "comparison"):
            spec = pairs(row[arm])
            search[bytes(codes(spec[:4]))].append((row["target"], row["item"], arm, spec))
    observed = Counter()
    results = []
    measured = words(raw)
    for pin, family, j, offset, tokens, seq in paragraphs(raw, measured):
        buf = bytes(seq)
        for i in range(len(buf) - 3):
            for target, item, arm, spec in search.get(buf[i : i + 4], ()):
                observed[item, arm] += 1
                case = item + ("e" if arm == "edit" else "c") + str(observed[item, arm])
                supplied = measured[tokens[i + 4]] if i + 4 < len(tokens) else ("", "")
                results.append(
                    [
                        target,
                        books[target],
                        case,
                        item,
                        arm,
                        key(spec[:4]),
                        pin,
                        family,
                        j,
                        i + 1,
                        offset + i + 1,
                        *spec[-1],
                        *supplied,
                    ]
                )
    for r in table(out, "five-prefixes"):
        if r["k"] == "4":
            assert observed[r["item"], "edit"] == int(r["edit_hits"])
            assert observed[r["item"], "comparison"] == int(r["other_hits"])
    assert len(results) == 5
    write(
        out,
        "prefix-starts",
        "target pin item parent type pattern bb family paragraph at first last_gap last_width new_gap new_width",
        sorted(results),
    )
    follow(raw, out, private, measured, targets, "prefix-", "prefix")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
