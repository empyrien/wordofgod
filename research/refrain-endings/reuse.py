"""Find the longest continuous stretches across the new joins in the pinned originals."""

from collections import defaultdict
from pathlib import Path
import re
import sys

from choose import c, HERE
from prepare import tokens


def trace(collection):
    output = []
    streams = []
    trigrams = defaultdict(list)
    for row in c.read(HERE / "continuations.csv"):
        if row["arm"] == "plain":
            continue
        w = row["derived"].replace(" · ", " ").split()
        assert len(w) == 16
        i = len(streams)
        streams.append(w)
        output.append(
            dict(
                pin=row["pin"],
                arm=row["arm"],
                longest_across_joins=0,
                first_word="",
                occurrences=0,
                example="",
                paragraph="",
            )
        )
        for j in range(len(w) - 2):
            trigrams[tuple(w[j : j + 3])].append((i, j))
    count = 0
    for pin, _, raw in c.inv.records(collection):
        count += 1
        text = c.inv.paragraphs(raw)
        parts = [c.inv.normalize(p).split() for p in text]
        full = re.sub(
            r"(?<!\S)و ", "و", " ".join(w for group in parts for w in group)
        ).split()
        for k, abc in enumerate(zip(full, full[1:], full[2:])):
            if abc not in trigrams:
                continue
            for i, j in trigrams[abc]:
                n = 3
                while (
                    j + n < len(streams[i])
                    and k + n < len(full)
                    and streams[i][j + n] == full[k + n]
                ):
                    n += 1
                row = output[i]
                if n > row["longest_across_joins"]:
                    # Report the paragraph containing the start of the first observed example.
                    joined, refs, _ = tokens(raw)
                    assert joined == full
                    a = int(refs[k].split(".", 1)[0])
                    row.update(
                        longest_across_joins=n,
                        first_word=j + 1,
                        occurrences=0,
                        example=pin,
                        paragraph=a,
                    )
                if n == row["longest_across_joins"]:
                    row["occurrences"] += 1
    assert count == 12312
    return output


if __name__ == "__main__":
    result = trace(Path(sys.argv[1]))
    c.write(Path(sys.argv[2]), result)
