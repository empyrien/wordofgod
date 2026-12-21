"""Exercise boundary cases and reproduce the released tables byte for byte."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from scan import (
    HERE,
    Hit,
    Index,
    Windows,
    arguments,
    extending,
    hits,
    name_pairs,
    near_shape,
    scan,
    tokenize,
    witnesses,
)

RELEASED = (
    "anchors.csv",
    "geometry.csv",
    "geometry-records.csv",
    "fish-sea-fire.csv",
    "bh-names.csv",
    "bh00135-variants.csv",
    "summary.json",
    "bh-names-summary.json",
)


def items(phrase):
    written, words, coords = tokenize([(7, phrase)])
    return hits(written, words), words, coords


def samples():
    groups, words, at = items("وبشكل التَّثليث، ١٬١٢٣ مهال، للنّار وحوتهما ببحركم")
    assert words == ["وبشكل", "التثليث", "1123", "مهال", "للنار", "وحوتهما", "ببحركم"]
    assert at == [(7, i) for i in range(1, 8)]
    assert groups["literal"] == [Hit(0, 1, "G", "شكل التثليث")]
    assert groups["literal"] == groups["broad"]
    assert [groups[t][0].lemma for t in "FHS"] == ["نار", "حوت", "بحر"]
    assert items("في شكل تثليث")[0]["literal"]
    assert not items("شكل بالمثلث")[0]["literal"]
    assert not items("التثليث شكل")[0]["literal"]
    assert not items("أشكال التثليث")[0]["literal"]
    assert len(items("سه گوش، سه‌گوش، و مثلث")[0]["broad"]) == 3
    assert items("بالنّيران")[0]["F"][0].flag == "niran_reading"
    assert "possible_nonsea" in items("يمكن")[0]["S"][0].flag

    names = items("على علي عليّاً عَلِیٌّ ومحمّد فمحمّداً حيّطان حِيتان الولي حبيبك")[0]
    assert ["maqsurah", "ya_ambiguous", "shadda", "shadda"] == [
        h.flag for h in names["A"]
    ]
    assert len(names["M"]) == 2 and len(names["W"]) == 1 and len(names["B"]) == 1
    assert len(names["H"]) == 1 and names["H"][0].start == 7
    assert list(name_pairs([Hit(1, 1, "A", "")], [Hit(7, 7, "M", "")]))
    assert not list(name_pairs([Hit(1, 1, "A", "")], [Hit(8, 8, "M", "")]))
    assert list(name_pairs([Hit(7, 7, "A", "")], [Hit(1, 1, "M", "")]))
    prefix = (Hit(0, 1, "G", ""), Hit(2, 2, "H", ""), Hit(3, 3, "F", ""))
    assert list(
        witnesses(
            prefix[:1], [Index([h]) for h in (*prefix[1:], Hit(191, 191, "S", ""))]
        )
    )
    assert not list(
        witnesses(
            prefix[:1], [Index([h]) for h in (*prefix[1:], Hit(192, 192, "S", ""))]
        )
    )
    assert list(extending(prefix, Index([Hit(191, 191, "S", "")])))
    assert not list(extending(prefix, Index([Hit(192, 192, "S", "")])))

    shape = Hit(50, 51, "G", "")
    assert near_shape((shape, Hit(2, 2, "F", ""), Hit(99, 99, "S", "")))
    assert not near_shape((shape, Hit(1, 1, "F", "")))
    assert not near_shape((shape, Hit(100, 100, "S", "")))
    written, words, at = tokenize([(7, "شكل"), (11, "التثليث والنار")])
    assert len(hits(written, words)["literal"]) == 1
    assert at == [(7, 1), (11, 1), (11, 2)]
    assert not hits(*tokenize([(7, "شكل")])[:2])["literal"]
    assert not hits(*tokenize([(11, "التثليث")])[:2])["literal"]

    windows = Windows()
    for i, j in [(0, 9), (9, 16), (15, 20), (21, 22)]:
        windows.add((Hit(i, i, "H", ""), Hit(j, j, "S", "")))
    assert [(c.left, c.right, c.closest[:3]) for c in windows.clusters()] == [
        (0, 20, (6, 15, 20)),
        (21, 22, (2, 21, 22)),
    ]


def load_csv(out, filename):
    with (out / filename).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def fixed_results(summary, names, out):
    geometry = load_csv(out, "geometry.csv")
    expected = {
        "literal_192_FHS": {("BB00019", "29"), ("BB00002", "109")},
        "literal_48_FHS": {("BB00019", "29")},
        "broad_192_FHS": {("BB00019", "29"), ("BB00002", "109"), ("BB00007", "182")},
        "broad_48_FHS": {("BB00019", "29")},
    }
    for rule, cases in expected.items():
        assert {
            (r["pin"], r["shortest_width"]) for r in geometry if r["rule"] == rule
        } == cases
    assert [
        summary["geometry"][panel]["literal"]["anchors"]
        for panel in ("BH", "BB", "AB", "SA", "SK", "QU")
    ] == [0, 9, 0, 0, 1, 0]
    assert (
        names["both_names_192"]["clusters"]
        == names["muhammad_192"]["clusters"]
        == names["wali_192"]["clusters"]
        == 0
    )
    assert names["reviewed_name_192"]["clusters"] == 1
    reviewed = [
        r for r in load_csv(out, "bh-names.csv") if r["rule"] == "reviewed_name_192"
    ]
    assert [r["pin"] for r in reviewed] == ["BH00032"]
    assert [
        (r["reading"], r["nearest_sea_width"], r["fish_sea_fire_tuples"])
        for r in load_csv(out, "bh00135-variants.csv")
    ] == [("حيتان", "708", "0"), ("حيطان", "708", "0")]


def verify(collection, school, quran):
    samples()
    with TemporaryDirectory() as directory:
        out = Path(directory)
        summary, names = scan(collection, school, quran, out)
        fixed_results(summary, names, out)
        assert {p.name for p in out.iterdir()} == set(RELEASED)
        for file in RELEASED:
            assert (HERE / file).read_bytes() == (out / file).read_bytes(), file
    print("All eight scan outputs reproduced byte for byte.")


if __name__ == "__main__":
    args = arguments()
    verify(args.collection, args.school_docx, args.quran_json)
