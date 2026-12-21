"""Check the isolation rules and regenerate the sensitivity outputs from the inputs."""

import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from isolate import OUTPUTS, donors, isolated_match, run, sign_flip
from quotations import Candidate, Span
from scores import DRAW_COUNT, Side


HERE = Path(__file__).resolve().parent


def fixture(context, target, omitted, direction=1):
    contexts = list((tuple("far" for _ in range(24)),) * 2)
    contexts[direction] = tuple(context)
    omissions = [(), ()]
    omissions[direction] = tuple(omitted)
    item = Candidate(
        "BH00001",
        1,
        Span(0, 0, 5, 30, 35),
        {5},
        False,
        0,
        0,
        len(omitted),
        (),
        tuple(omissions),
        tuple(contexts),
        "",
    )
    return Side(item, direction, dict.fromkeys(target, 1), "literal3")


def test_vetoes():
    filler = ["far"] * 24
    eligible = ("hit", "other")
    omission = ["s", "t", "hit", "other"]
    isolated = filler.copy()
    isolated[8] = "hit"
    isolated[18] = "hit"
    assert isolated_match(fixture(isolated, eligible, omission), "local") == "hit"
    too_near = isolated.copy()
    too_near[7] = "hit"
    assert not isolated_match(fixture(too_near, eligible, omission), "local")
    multiple = isolated.copy()
    multiple[16] = "other"
    assert not isolated_match(fixture(multiple, eligible, omission), "local")
    consecutive = isolated.copy()
    consecutive[19:21] = ["s", "t"]
    assert not isolated_match(fixture(consecutive, eligible, omission), "local")
    # The source side is before the citation, but its opposite window runs forward.
    opposite_omission = ("hit", "t", "s")
    side = fixture(filler, eligible, opposite_omission, 0)
    side.item.contexts = tuple(filler), tuple(consecutive)
    assert not isolated_match(side, "opposite")
    reversed_pair = consecutive.copy()
    reversed_pair[19:21] = ["t", "s"]
    side.item.contexts = tuple(filler), tuple(reversed_pair)
    assert isolated_match(side, "opposite") == "hit"
    rows = [
        fixture(window, eligible, omission)
        for window in (isolated, too_near, multiple, consecutive, reversed_pair)
    ]
    assert donors(rows, "local") == (2, 8)
    assert sign_flip({"a": 0, "b": 0}) == (1.0, DRAW_COUNT)


def verify_results(directory):
    with (directory / "isolated-tests.csv").open(
        newline="", encoding="utf-8"
    ) as stream:
        results = list(csv.DictReader(stream))
    assert len(results) == 40
    primary = sorted((r for r in results if r["holm"]), key=lambda r: float(r["p"]))
    assert len(primary) == 10
    for i, row in enumerate(primary):
        assert row["variant"] == "reach72"
        assert row["tested"] == row["distant_n"] and row["short_reach"] == "0"
        if row["exceedances"]:
            assert float(row["p"]) == (1 + int(row["exceedances"])) / (1 + DRAW_COUNT)
        else:
            assert float(row["p"]) == 1.0
        want = min(
            1.0,
            max(
                float(prior["p"]) * (10 - j) for j, prior in enumerate(primary[: i + 1])
            ),
        )
        assert abs(float(row["holm"]) - want) < 1e-14
    with (directory / "isolated-positive.csv").open(
        newline="", encoding="utf-8"
    ) as stream:
        for row in csv.DictReader(stream):
            distances = [
                int(value.split("@")[1]) for value in row["context_positions"].split()
            ]
            assert distances
            interval = range(57, 73) if row["control"] == "distant" else range(9, 25)
            assert all(distance in interval for distance in distances)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("collection", "school_docx", "quran_json", "bible_usfm_zip"):
        parser.add_argument(name, type=Path)
    options = parser.parse_args()
    test_vetoes()
    with TemporaryDirectory(prefix="isolated-quotation-") as tmp:
        result = Path(tmp)
        run(*vars(options).values(), result)
        for name in OUTPUTS:
            assert (result / name).read_bytes() == (HERE / name).read_bytes(), name
        verify_results(result)
    print(f"Verified {len(OUTPUTS)} isolation outputs and all ten primary adjustments.")


if __name__ == "__main__":
    main()
