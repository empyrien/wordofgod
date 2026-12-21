"""Re-run both programs. Compare every eligible location, reading interval and score."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from scan import HERE, c
import reading
import scan
import scores


def rows(folder, name, cols):
    return Counter(
        tuple(row[x] for x in cols.split())
        for row in c.read(folder / name)
        if row["author"] in ("BB", "BH")
    )


def scorekey(assignment):
    return tuple(sorted("".join(sorted(t)) for t in assignment.split()))


def ranks(folder, alt=False):
    result = {}
    for r in c.read(folder / "ranks.csv"):
        if r["author"] not in ("BB", "BH"):
            continue
        if alt:
            scope = {
                ("primary", "near_minus_far"): "primary",
                ("exclude_cooccurrence", "near_minus_far"): "outside",
                ("primary", "remove_four"): "other_letters",
            }.get((r["scope"], r["test"]))
            if not scope:
                continue
            field = "assignment"
            q = "score_"
        else:
            scope = r["scope"]
            field = "matching"
            q = ""
        k = r["author"], scope, scorekey(r[field])
        assert k not in result
        result[k] = (
            int(r["near_hits"]),
            int(r["far_hits"]),
            Fraction(int(r[q + "numerator"]), int(r[q + "denominator"])),
        )
    return result


def compare(folder, other):
    sites = rows(
        folder,
        "sites.csv",
        "pin section first second word other place1 place2 match dual",
    )
    assert sites == rows(
        other,
        "eligible.csv",
        "pin paragraph first second form_first form_second slot_1 slot_2 abjad_match cooccurrence_any_member",
    )
    coords = rows(
        folder, "positions.csv", "pin number section first second take1 take2"
    )
    assert coords == rows(
        other,
        "bridges.csv",
        "pin order paragraph first second token_position_1 token_position_2",
    )
    bench = ranks(folder)
    assert bench == ranks(other, True)
    assert (sites.total(), coords.total(), len(bench)) == (8128, 25, 3810)
    print(
        f"Agreement on {sites.total()} sites, {coords.total()} two-token spans, and {len(bench)} exact scores."
    )


def main(base, school, history):
    assert __debug__, "Run with assertions"
    with TemporaryDirectory() as temp:
        root = Path(temp)
        first, second = root / "primary", root / "alternate"
        scan.run(base, school, history, first)
        scores.main(first)
        subprocess.run(
            [sys.executable, "-B", str(HERE / "alternate.py"), str(base), str(second)],
            check=True,
        )
        compare(first, second)
        reading.main(history, root / "mask", first / "positions.csv")
        assert (root / "mask/reading-key.csv").read_bytes() == (
            HERE / "reading-key.csv"
        ).read_bytes()
        for f in sorted(first.iterdir()):
            if f.name == "sites.csv":
                assert (
                    sha256(f.read_bytes()).hexdigest()
                    == (HERE / "sites.sha256").read_text().split()[0]
                )
            else:
                assert f.read_bytes() == (HERE / f.name).read_bytes(), f.name
        print(
            "Locations, selected pairs, coverage, all ranks, summaries and mask key reproduced."
        )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
