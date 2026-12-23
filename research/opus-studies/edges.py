"""Draw 40 tested joins by digest and show the words around both label edges, for an audit of the labels.

From the repository root: python3 -B research/opus-studies/edges.py .work/collection
Written after the result. No record in the reading pack is drawn, so no withheld piece is shown.
The bar marks the edge the labels gave. Spelling is the project's normalized form.
"""

import csv
from pathlib import Path
import sys

import study
from study import HERE

DRAWN, AROUND = 40, 6


def table(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    packed = {row["record"] for row in table("key/items.csv")}
    tested = [j for j in table("joins.csv") if j["status"] == "tested" and j["record"] not in packed]
    tested.sort(key=lambda j: study.digest(f"opus-studies/edge/{j['record']}/{j['last_at']}"))
    drawn = tested[:DRAWN]
    raw = study.paragraphs_of(sys.argv[1], {j["record"] for j in drawn})
    rows = []
    for n, join in enumerate(drawn, 1):
        words, where = [], {}
        for p, paragraph in enumerate(raw[join["record"]], 1):
            for w, word in enumerate(study.spell(paragraph), 1):
                where[f"{p}.{w}"] = len(words)
                words.append(word)
        a, b = where[join["last_at"]], where[join["first_at"]]
        rows.append((n, join["record"], join["last_at"], join["first_at"], join["gap"],
                     " ".join(words[max(0, a - AROUND + 1):a + 1] + ["|"] + words[a + 1:a + 1 + AROUND]),
                     " ".join(words[b - AROUND:b] + ["|"] + words[b:b + AROUND])))
    study.write_rows(HERE / "edges.csv", "item record last_at first_at gap end_of_piece start_of_next", rows)
    print(Path(HERE / "edges.csv").read_text(encoding="utf-8"))
