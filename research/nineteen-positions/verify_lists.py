"""Replay the search outputs and exercise the Arabic and Persian controls."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from lists import HERE, TOKEN, clean, collect, locate, readings, scan


def numbers(text):
    return [value for _, _, value, _ in collect(TOKEN.findall(clean(text)))[0]]


def verify(collection):
    assert numbers("الأوّل الثاني والعشر تاسع قبل عشر") == [1, 12, 19]
    assert numbers("الثامن من بعد العشر الحاديعشر الثّاني و الثّلاثين") == [18, 11]
    assert numbers("نخست دویم یازدهمین هفدهم ۱۹م ٢٠ ٢١") == [1, 2, 11, 17, 19]
    assert numbers("والتاسع عشر") == [19]
    assert collect(["يا", "حرف", "ي", "والحاء"])[1] == [(2, "ي"), (3, "ح")]

    for pin, _, paragraphs in readings(collection, "BB"):
        if pin == "BB00005":
            _, _, tokens, _ = locate([(1422, dict(paragraphs)[1422])])
            ordinals, names = collect(tokens)
            assert [value for _, _, value, _ in ordinals[:19]] == list(range(1, 20))
            positions = {i for i, _ in names}
            for start, end, value, _ in ordinals[:19]:
                assert tokens[end] == "علي", (value, tokens[start : end + 2])
                assert end + 1 in positions, value
            break
    else:
        raise AssertionError("The corpus lacks the known control.")

    with TemporaryDirectory() as temporary:
        output = Path(temporary)
        scan(collection, output)
        for candidate in output.iterdir():
            assert candidate.read_bytes() == (HERE / candidate.name).read_bytes(), (
                candidate.name
            )

    import csv

    with (HERE / "list-commentary-headings.csv").open(encoding="utf-8") as file:
        headings = list(csv.DictReader(file))
    assert [int(row["ordinal"]) for row in headings] == list(range(1, 20))
    assert "".join(row["letter"] for row in headings) == "والعصرانالانسانلفيخ"
    with (HERE / "list-candidates.csv").open(encoding="utf-8") as file:
        candidates = list(csv.DictReader(file))
    for pin, paragraph in [("BB00005", 1422), ("BB00010", 57), ("BB00247", 34)]:
        assert any(
            row["pin"] == pin
            and int(row["first_paragraph"]) <= paragraph <= int(row["last_paragraph"])
            for row in candidates
        ), (pin, paragraph)
    print(
        "Replayed three CSVs, nineteen numbered commentary headings, and corpus controls."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    verify(parser.parse_args().collection)
