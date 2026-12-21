"""Recreate every table and cross-check with the second search implementation."""

from collections import Counter
from contextlib import redirect_stdout
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import io
import json
import subprocess
import sys

import prayers
import directions
import opposites
import four_words
import orders
import sky
from prayers import c, HERE


def recount(base, out):
    proc = subprocess.run(
        [sys.executable, "-B", str(HERE / "sequence_check.py"), str(base)],
        check=True,
        capture_output=True,
    )
    independent = json.loads(proc.stdout)
    assert not independent["expected_but_unscanned"]
    assert not independent["scanned_but_not_expected"]
    assert independent["slots"] == prayers.ATTR
    rows = {
        r["pin"]: r for r in c.read(out / "concordance.csv") if int(r["distinct"]) >= 6
    }
    totals = json.loads((out / "both.json").read_text(encoding="utf8"))
    for a, record in independent["authors"].items():
        first = totals[a]["summary"]
        for k, j in [
            ("nonempty_representatives", "nonempty"),
            ("complete_works", "complete"),
            ("short_works", "short_works"),
            ("short_matches", "windows"),
        ]:
            assert record[k] == first[j], (a, k)
    assert {r["pin"] for r in independent["works"]} == rows.keys()
    for work in independent["works"]:
        row = rows[work["pin"]]
        assert work["longest_length"] == int(row["length"])
        assert work["distinct_count"] == int(row["distinct"])
        assert work["first_distinct_slots"] == list(map(int, row["first"].split()))
        assert len(work["hits"]) == int(row["count"])
        assert row["all_hits"].split() == [
            f"{h['paragraph']}.{h['token']}.{h['slots'][0]}" for h in work["hits"]
        ]
    print(
        f"Second search agrees for {len(rows)} eligible representatives and both population counts."
    )


def conditional(out):
    # Enumerate distinct assignments of destination labels by initial from the
    # printed table. Repeated labels are counted with their multiplicity.
    data = json.loads((out / "internal.json").read_text(encoding="utf8"))
    for key, result in data.items():
        rows = [
            r
            for r in c.read(out / "sections.csv")
            if r["run"] == key and int(r["scored"])
        ]
        letters = sorted({r["initial"] for r in rows})
        groups = [[r for r in rows if r["initial"] == letter] for letter in letters]
        hist = Counter()
        for options in product(
            *(tuple(permutations(r["prayer"] for r in group)) for group in groups)
        ):
            n = sum(
                int(r["p" + dest]) > 0
                for group, destinations in zip(groups, options)
                for r, dest in zip(group, destinations)
            )
            hist[str(n)] += 1
        assert hist == result["initial"]["distribution"]
        assert [int(r["slot"]) for r in rows if int(r["target_count"])] == result[
            "hits"
        ]
    print(
        f"Recounted the initial-preserving comparisons for all {len(data)} internal runs."
    )


def check(out):
    expected = {p.name for p in HERE.iterdir() if p.suffix in {".csv", ".json"}}
    assert {p.name for p in out.iterdir()} == expected
    for name in sorted(expected):
        assert (out / name).read_bytes() == (HERE / name).read_bytes(), name
    print(f"{len(expected)} tables and summaries reproduced byte for byte.")


def main(base, later):
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    with TemporaryDirectory() as temp:
        out = Path(temp)
        with redirect_stdout(io.StringIO()):
            prayers.main(base, out)
            orders.main(out, out)
            directions.main(base, out)
            four_words.main(base, out)
            sky.main(base, out, inputs=out)
            literature = opposites.main(base, later, out)
        # Independent full enumeration, before combining implementations.
        heads = literature["heads"]
        for auth, suffix, wide in [
            ("BB", (2, 0, 1), (147, 81, 68)),
            ("BH", (1, 3, 1), (51, 191, 15)),
        ]:
            for kind, expected, broader in zip(("rise", "sun", "start"), suffix, wide):
                assert heads[f"{auth}_{kind}_suffix"]["sites"] == expected
                assert heads[f"{auth}_{kind}_all"]["sites"] == broader
        assert [r["pin"] for r in c.read(out / "opposites.csv") if r["cue"]] == [
            "BB00070",
            "BB00110",
        ]
        assert set(
            (r["pin"], r["p"], r["i"], r["j"]) for r in c.read(out / "solar.csv")
        ) == {
            (r["pin"], r["p"], r["i"], r["j"])
            for r in c.read(out / "opposites.csv")
            if r["kind"] == "sun" and int(r["possessive"])
        }
        check(out)
        conditional(out)
        recount(base, out)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
