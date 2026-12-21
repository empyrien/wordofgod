"""Verify the comparisons and regenerate all machine outputs from pinned inputs."""

import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from quotations import Index, Span, continuation, extend
from scores import DRAW_COUNT, expectation, holm, readings
from sources import Verse, tokens
from study import run


HERE = Path(__file__).resolve().parent
OUTPUTS = (
    "ambiguous.csv.gz",
    "candidates.csv.gz",
    "common-forms.csv",
    "controls.csv",
    "coverage.json",
    "known.csv",
    "scored-sides.csv.gz",
    "strata.csv",
    "tests.csv",
    "top.csv",
)


def checks():
    assert tokens("وَ ٱلْعِلْمُ فَ برّي") == ("والعلم", "فبري")
    assert "بر" not in readings("بري", "stripped3")
    assert "بر" in readings("بري", "stripped2")
    assert "عليم" in readings("فالعليمها", "stripped3")
    assert "علم" not in readings("بالعلم", "stripped3")
    assert readings("بري", "literal3") == ("بري",)

    index = Index(
        [
            Verse("T", 1, i, tuple(words.split()))
            for i, words in enumerate(
                ("a b c d e", "f g h i j", "k l m n", "z f g h v"), 1
            )
        ]
    )
    assert index.seeds[3][("f", "g", "h")] == [(1, 0), (3, 1)]
    words = tuple("z c d e f g h i j k l m p".split())
    span = extend(words, 5, index, (1, 1), 4)
    assert span == Span(1, 0, 5, 4, 9)
    assert continuation(index, words, span) == (1, 12)
    assert continuation(index, words[2:-2], Span(1, 0, 5, 2, 7)) == (2, 7)

    scores = np.array([[4.0, 0.0, 2.0], [0.0, 0.0, 3.0], [1.0, 1.0, 6.0]])
    np.testing.assert_allclose(expectation(scores), [1.0, 1.5, 1.0])
    assert holm({0: 0.001, 1: 0.01, 2: 0.02, 3: 1.0}) == {
        0: 0.004,
        1: 0.03,
        2: 0.04,
        3: 1.0,
    }


def verify_primary_adjustment(path):
    with path.open(newline="", encoding="utf-8") as handle:
        tests = list(csv.DictReader(handle))
    assert len(tests) == 90
    primary = [row for row in tests if row["holm"]]
    assert len(primary) == 10
    ordered = sorted(primary, key=lambda row: float(row["p"]))
    for i, row in enumerate(ordered):
        assert row["seed"] == "5" and row["mode"] == "stripped3"
        if int(row["n"]):
            successes = int(row["exceedances"])
            assert 0 <= successes <= DRAW_COUNT
            assert float(row["p"]) == (1 + successes) / (1 + DRAW_COUNT)
        else:
            assert float(row["p"]) == 1
        target = min(
            1.0,
            max(
                float(prior["p"]) * (10 - j) for j, prior in enumerate(ordered[: i + 1])
            ),
        )
        assert abs(float(row["holm"]) - target) < 1e-14


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("school_docx", type=Path)
    parser.add_argument("quran_json", type=Path)
    parser.add_argument("bible_usfm_zip", type=Path)
    options = parser.parse_args()
    checks()
    with TemporaryDirectory(prefix="quotation-study-") as temporary:
        out = Path(temporary)
        run(
            options.collection,
            options.school_docx,
            options.quran_json,
            options.bible_usfm_zip,
            out,
        )
        for name in OUTPUTS:
            assert (out / name).read_bytes() == (HERE / name).read_bytes(), name
        verify_primary_adjustment(out / "tests.csv")
    print(f"Verified {len(OUTPUTS)} machine outputs and all ten primary adjustments.")


if __name__ == "__main__":
    main()
