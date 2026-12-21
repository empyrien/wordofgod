"""Follow-up explicitly includes mixed-language and low-ranked pairs."""

from collections import defaultdict
import json
from pathlib import Path
import sys
from crossing import HASHES, build, write, sha256
from crossing_read import digest, SHUFFLE
import crossing_grade as grade

NAMES = [("oak", "ash"), ("pine", "elm"), ("cedar", "lime"), ("maple", "birch")]


def sheets(original, out, dest):
    assert sha256(Path(original).read_bytes()).hexdigest() == HASHES[0]
    corpus, _ = build(original)
    pool = json.loads((dest / "crossing-selection.json").read_text())[0]
    cases = sorted(
        [c for c in pool if "rank" not in c],
        key=lambda c: digest(c["pin"] + "." + str(c["n"])),
    )
    labels, rows, prose = {}, defaultdict(list), set()
    out.mkdir(exist_ok=True)
    for j, c in enumerate(cases):
        k, n = c["pin"], c["n"]
        root = f"{k}.{n}"
        family_side = int(digest("side/" + k), 16) % 2
        side = 2 * (j % 2) + family_side
        pos = [(n, i) for i in c["left"]] + [(n + 1, i) for i in c["right"]]

        def add(packet, role, loc):
            key = digest("all/" + role + root)[:8]
            text = " ".join(corpus[k, i][p - 1] for i, p in loc)
            assert key not in labels
            labels[key] = dict(
                pin=k,
                n=n,
                sheet=packet,
                remainder=0,
                role=role,
                lang=c["language"],
                source=loc,
                sha256=digest(text),
            )
            rows[packet].append(key + "\t" + text)

        add(side, "original", pos)
        add(side ^ 1, "exchange", [pos[i - 1] for i in SHUFFLE])
        if len(prose) < 12 and k not in prose:
            add(len(prose) % 4, "prose", [(n, i) for i in range(1, 9)])
            prose.add(k)
    hashes = []
    for sheet in range(4):
        s = (
            "\n".join(sorted(rows[sheet], key=lambda line: digest("rows/" + line[:8])))
            + "\n"
        )
        (out / f"blind-{sheet}.tsv").write_text(s, encoding="utf8")
        hashes.append(digest(s))
    write(dict(labels=labels, hashes=hashes), dest / "crossing-all-packets.json")


def assess(dest, raw=None):
    grade.READERS = NAMES
    packet = json.loads((dest / "crossing-all-packets.json").read_text())
    labels = packet["labels"]
    if raw:
        for i, h in enumerate(packet["hashes"]):
            assert sha256((raw / f"blind-{i}.tsv").read_bytes()).hexdigest() == h
        ratings = {}
        for key, sheet, reader, value in grade.votes(raw):
            assert labels[key]["sheet"] == sheet
            row = ratings.setdefault(key, {})
            assert reader not in row
            row[reader] = value
        write(ratings, dest / "crossing-all-votes.json")
    ratings = json.loads((dest / "crossing-all-votes.json").read_text())
    for group, outcomes in grade.evaluate(labels, ratings).items():
        print(
            group, len(outcomes), [k for k, v in outcomes.items() if v["passes_length"]]
        )


if __name__ == "__main__":
    if sys.argv[1] == "grade":
        assess(Path(sys.argv[2]), Path(sys.argv[3]) if len(sys.argv) > 3 else None)
    else:
        sheets(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
