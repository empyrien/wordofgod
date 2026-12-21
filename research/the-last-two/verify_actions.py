"""Independently check the two forecasts, clause boundaries and addition of a written ta."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from actions import HERE, run, last_clauses, join

assert join(["و", "لا", "اجل", "الا", "ما", "قد", "اجلت"]) == [
    "ولا",
    "اجل",
    "الا",
    "ما",
    "قد",
    "اجلت",
]
with TemporaryDirectory() as td:
    folder = Path(td)
    hits, rows = run(*map(Path, sys.argv[1:]), folder)
    assert {p.name for p in folder.iterdir()} == {
        "five-actions.csv",
        "whole-clauses.csv",
        "phrase-matches.csv",
        "complement-check.json",
    }
    for p in folder.iterdir():
        assert p.read_bytes() == (HERE / p.name).read_bytes(), p.name
    assert [
        (r["pin"], r["paragraph"]) for r in hits if r["pattern"] in ["bare", "second"]
    ] == [("BB00082", 3), ("BB00298", 8)]
    assert [(r["noun_at"], r["action_at"]) for r in rows] == [
        (i, i + 4) for i in range(42, 85, 7)
    ]
    assert [r["actual"] for r in rows[:5]] == "شاء اراد قدر قضي اذن".split()
    assert [r["exact_frame"] for r in rows] == [0] + 6 * [1]
    assert sum(r["alternative_hit"] for r in rows[:5]) == 0
    assert [r["change"] for r in last_clauses()] == [400, 400]
    assert [r["clause_change"] for r in last_clauses()] == [
        400 - (40 + 50),
        400 - (40 + 50) - (100 + 4),
    ]
    print("Verified five held words, two known verbs, six panels and both sums.")
