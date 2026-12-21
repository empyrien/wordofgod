"""Regenerate the tables and check the orthography and corpus denominators."""

import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from orthography import HERE, base_words, components, main as orthography
from survey import document, hits, FORMULAS, main as survey

FILES = (
    "orthography.csv",
    "word-orders.csv",
    "cues.csv",
    "diagnostics.csv",
    "formulas.csv",
    "survey.csv",
)


def read_table(folder, name):
    with (folder / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def main(base, school):
    assert base_words("ٱللّٰه ﻻ إِلٰهَ إِلَّا هُوَ") == ["الله", "لا", "اله", "الا", "هو"]
    assert list(components("واهل")) == ["و", "ا", "هل"]
    assert list(components("هو")) == ["هو"]
    assert [list(components(w)) for w in base_words("لا إله إلا الله")] == [
        ["لا"],
        ["ا", "له"],
        ["ا", "لا"],
        ["ا", "لله"],
    ]
    parts, coordinates, starts = document(
        [
            (1, "فَلَا إِلٰهَ"),
            (2, "إِلَّا اَللّٰهُ"),
            (4, "الله لا إله"),
            (6, "إلّا هو"),
            (7, "والله لا إله إلّا هو"),
            (8, "لا إله إلا الله ولا إله إلا هو"),
        ]
    )
    assert sorted(hits(FORMULAS, " ".join(parts), starts, coordinates)) == [
        (0, 3, "four"),
        (9, 13, "five"),
        (14, 17, "four"),
    ]
    with TemporaryDirectory() as tmp:
        target = Path(tmp)
        counts, word_orders = orthography(target)
        assert [
            (row["word_orders"], row["letter_orders_at_same_word_lengths"])
            for row in counts
        ] == [
            (24, 16632),
            (120, 1009008),
        ]
        assert [
            (
                row["letters"],
                row["distinct_letters"],
                row["lam_alif"],
                row["components"],
            )
            for row in counts
        ] == [
            (12, 3, 2, 7),
            (14, 4, 2, 8),
        ]
        assert [
            row["letter_orders_with_same_component_lengths_at_every_word"]
            for row in counts
        ] == [126, 3360]
        assert sum(row["exact"] for row in word_orders) == 2

        totals = {row["panel"]: row for row in survey(base, school, target)}
        assert totals["SA"]["files"] == 150 and totals["SK"]["files"] == 149
        assert totals["AB"]["files"] == 10908
        assert totals["BB"]["files"] == 617 and totals["BH"]["files"] == 11417
        assert totals["BB-extra"]["files"] == 34 and totals["BH-extra"]["files"] == 244
        for panel, count in totals.items():
            for label in FORMULAS:
                assert count[f"{label}_outside_300"] <= count[label]
                assert (
                    count[f"{label}_any_within_100"] <= count[f"{label}_any_within_300"]
                )
        cues = read_table(target, "cues.csv")
        assert any(row["pin"] == "BB00105" and row["p"] == "13" for row in cues)
        assert any(row["pin"] == "SK062" and row["level"] == "pair" for row in cues)
        assert any(
            row["pin"] == "BH01252" and row["cue"] == "inverted_waw" for row in cues
        )
        diagnoses = read_table(target, "diagnostics.csv")
        assert any(
            row["pin"] == "BB00344" and row["p"] == "3" and row["cue"] == "letters_12"
            for row in diagnoses
        )
        for name in FILES:
            assert (target / name).read_bytes() == (HERE / name).read_bytes(), name
    print("Verified both formulas, all seven panels and six regenerated tables.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("school", type=Path)
    args = parser.parse_args()
    main(args.inventory, args.school)
