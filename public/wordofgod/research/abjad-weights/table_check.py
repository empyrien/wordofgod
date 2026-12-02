"""Check the two letter-table layouts using exact integer or rational arithmetic."""

import argparse
import hashlib
import json
import re
import unicodedata
from fractions import Fraction
from pathlib import Path


# First table, rows 5–11. Leading numerals only, omitting each name and its value.
DIGIT_ROWS = [
    [3, 30, 33, 300, 303, 330, 333],
    [4, 40, 44, 400, 404, 440, 444],
    [5, 50, 55, 500, 505, 550, 555],
    [6, 60, 66, 600, 606, 660, 666],
    [7, 70, 77, 700, 707, 770, 777],
    [8, 80, 88, 800, 808, 880, 888],
    [9, 90, 99, 900, 909, 990, 999],
]

# The 19 terminal entries in the typed INBA 64, PDF pages 70–71.
INBA_TERMINAL_NUMBERS = [
    108, 216, 324, 432, 540, 648, 756, 861, 976, 1080,
    1190, 1296, 1404, 1510, 1620, 1728, 1802, 1940, 2052,
]


def exact_rank(rows):
    matrix = [list(map(Fraction, row)) for row in rows]
    rank = 0
    for column in range(len(matrix[0])):
        pivot = next(
            (index for index in range(rank, len(matrix)) if matrix[index][column]),
            None,
        )
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        for index in range(rank + 1, len(matrix)):
            factor = matrix[index][column] / matrix[rank][column]
            matrix[index] = [
                value - factor * pivot_value
                for value, pivot_value in zip(matrix[index], matrix[rank])
            ]
        rank += 1
    return rank


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source-lines",
        type=Path,
        help="verify the table against a UTF-8 file of the 19 Ocean of Lights source lines",
    )
    args = parser.parse_args()
    data = json.loads(Path(__file__).with_name("table.json").read_text(encoding="utf-8"))
    rows = data["rows"]
    assert len(rows) == 19 and all(len(row) == 11 for row in rows)
    payload = json.dumps(rows, separators=(",", ":")).encode("utf-8")
    assert hashlib.sha256(payload).hexdigest() == data["numeric_sha256"]
    if args.source_lines is not None:
        source_text = unicodedata.normalize("NFC", args.source_lines.read_text(encoding="utf-8"))
        source_rows = source_text.splitlines()
        payload = ("\n".join(source_rows) + "\n").encode("utf-8")
        assert hashlib.sha256(payload).hexdigest() == data["source_sha256"]
        assert rows == [list(map(int, re.findall(r"[٠-٩]+", row))) for row in source_rows]
        print("Source-line checksum and digit extraction verified.")
    assert [row[-1] for row in rows] == INBA_TERMINAL_NUMBERS

    digit_factors = [1, 10, 11, 100, 101, 110, 111]
    assert DIGIT_ROWS == [[digit * factor for factor in digit_factors] for digit in range(3, 10)]
    rule_rows = [[index * value for value in rows[0]] for index in range(1, 20)]
    differing_cells = sum(
        printed != expected
        for printed_row, expected_row in zip(rows, rule_rows)
        for printed, expected in zip(printed_row, expected_row)
    )

    print(f"Ocean of Lights first-table 7×7 block rank: {exact_rank(DIGIT_ROWS)}")
    print(f"Ocean of Lights printed 19×11 table rank: {exact_rank(rows)}")
    print(f"19×11 row-index-times-first-row baseline rank: {exact_rank(rule_rows)}")
    print(f"Printed cells differing from that baseline: {differing_cells}/209")
    print("Typed INBA 64 and Ocean of Lights final-column agreement: 19/19")


if __name__ == "__main__":
    main()
