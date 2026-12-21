"""Regenerate all audit tables from the pinned original texts and check key results."""

import argparse
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import coverage_data
import hamza
from inclusion import GROUPS, HERE, assert_separate, read, readings
import supplement

OUTPUTS = {
    "coverage.csv",
    "omissions.csv",
    "bearers.csv",
    "series-records.csv",
    "series-full.csv",
    "series-overlaps.csv",
    "series-jinn-angel.csv",
    "series-partial.csv",
    "address-replies.tsv",
    "address-alternatives.tsv",
    "address-news.tsv",
    "address-title-pairs.tsv",
    "address-turns.tsv",
    "numeric-anchors.csv",
    "numeric-targets.csv",
    "numeric-predictions.csv",
    "numeric-extensions.csv",
    "supplement.json",
    "hamza.csv",
}


def check_coverage(out):
    rows = read(out / "coverage.csv")
    expected = {
        "main": ((34, 21938, 22070), (244, 174885, 176010), (278, 196350, 196350)),
        "strict": ((2, 2234, 2234), (180, 125027, 126249), (182, 127261, 127261)),
        "symmetric": ((5, 2041, 2041), (53, 7528, 7595), (58, 9569, 9569)),
        "longest": ((36, 24264, 24958), (242, 93584, 93931), (278, 117791, 117791)),
        "longest_by_author": (
            (34, 21505, 22056),
            (242, 93581, 93931),
            (276, 115032, 115032),
        ),
    }
    panels = {
        "BB": (651, 1639670, 1488229),
        "BH": (11661, 4516307, 4152404),
        "both": (12312, 6155977, 5635649),
    }
    assert len(rows) == 15
    assert {(r["rule"], r["panel"]) for r in rows} == {
        (rule, panel) for rule in expected for panel in panels
    }
    for row in rows:
        panel = row["panel"]
        assert (
            tuple(int(row[key]) for key in ("records", "words", "all_distinct"))
            == (panels[panel])
        ), row
        fields = ("skipped", "absent_from_retained", "absent_from_same_panel")
        assert (
            tuple(int(row[key]) for key in fields)
            == expected[row["rule"]][tuple(panels).index(panel)]
        ), row

    omissions = read(out / "omissions.csv")
    actual = {(r["rule"], r["record"]) for r in omissions}
    assert len(actual) == len(omissions)
    assert actual == {
        (rule, record)
        for rule, keep in coverage_data.choices()
        for record in GROUPS.keys() - keep
    }
    for row in rows:
        included = [
            r
            for r in omissions
            if r["rule"] == row["rule"]
            and (row["panel"] == "both" or row["panel"] == r["author"])
        ]
        assert len(included) == int(row["skipped"]), row
        assert sum(int(r["words"]) for r in included) == int(row["skipped_words"]), row
    bad = next(r for r in omissions if (r["rule"], r["record"]) == ("main", "BH00004"))
    assert bad["path_to_main"] == "BH00004 BB00596 BB00060"
    assert (bad["distinct"], bad["missing_anywhere"], bad["missing_in_panel"]) == (
        "82372",
        "79897",
        "80605",
    )
    edges = {
        (r["first"], r["second"]): (
            int(r["shared_rare"]),
            min(int(r["first_total"]), int(r["second_total"])),
        )
        for r in read(coverage_data.OLD / "links.csv")
    }
    for edge in (("BB00060", "BB00596"), ("BB00596", "BH00004")):
        assert edges[edge] == (33, 77)
    assert assert_separate(["BH00004"], ["BH00060"])
    try:
        assert_separate(["BB00060"], ["BH00004"])
    except ValueError as error:
        assert "BB00060" in str(error)
    else:
        raise AssertionError("A split admitted both ends of the cross-author path")


def check_supplement(out):
    totals = json.loads((out / "supplement.json").read_text(encoding="utf8"))
    for panel, records, tokens in (("BB", 34, 29043), ("BH", 244, 244784)):
        expected = {"records": records, "tokens": tokens}
        assert totals["series"]["corpus"][panel] == expected
        for branch, record_key in (
            ("bearers", "documents"),
            ("addresses", "records"),
            ("numbers", "records"),
        ):
            assert totals[branch][panel][record_key] == records
            assert totals[branch][panel]["tokens"] == tokens
    bearers = read(out / "bearers.csv")
    assert Counter(
        (r["pin"], r["p"]) for r in bearers if r["query"] == "eight_throne"
    ) == {("BH00004", "438"): 2, ("BH00004", "441"): 3, ("BH00004", "442"): 2}
    series = read(out / "series-records.csv")
    assert Counter((r["pin"], r["channel"], r["limit"]) for r in series) == {
        ("BB00063", "action", "512"): 2
    }
    addr = totals["addresses"]["BH"]
    assert (addr["exact"], addr["exact with frame"], addr["title pair records"]) == (
        6,
        0,
        0,
    )
    assert len(read(out / "numeric-targets.csv")) == 6
    assert len(read(out / "numeric-anchors.csv")) == 8
    assert totals["numbers"]["BH"]["precise"] == 0
    for name in ("numeric-predictions.csv", "numeric-extensions.csv"):
        assert read(out / name) == [], name


def check_hamza(out):
    rows = read(out / "hamza.csv")
    assert len(rows) == 119
    assert len({(r["pin"], r["paragraph"], r["position"]) for r in rows}) == 119
    assert all(r["omitted_from_main"] == str(int(r["pin"] != r["main"])) for r in rows)
    assert sum("همزات" in r["word"] for r in rows) == 103
    reviler = next(r for r in rows if r["pin"] == "BH00003")
    assert "همزة لمزة" in reviler["context"]
    assert sum(r["operation"] == "1" for r in rows) == 6
    assert sum(bool(r["cue"]) for r in rows) == 11
    assert {
        (r["pin"], r["paragraph"], r["position"], r["cue"], r["distance"])
        for r in rows
        if r["candidate"] == "1"
    } == {
        ("BH00004", "442", "62", "مطابق", "1"),
        ("BH11663", "11", "136", "جمله", "-5"),
    }
    assert [
        (r["paragraph"], r["position"], r["operation"], r["candidate"])
        for r in rows
        if r["pin"] == "BH00060"
    ] == [("32", "14", "0", "0"), ("32", "55", "0", "0"), ("34", "25", "0", "0")]

    for distance, candidate in ((32, 1), (33, 0)):
        words = ["غير", "همزه", *(["س"] * (distance - 1)), "۶"]
        (hit,) = hamza.find(words)
        assert hit["candidate"] == candidate and hit["position"] == 2
    (hit,) = hamza.find("عدد غير همزه مطابق".split())
    assert hit["distance"] == 1
    (hit,) = hamza.find("س عدد غير همزه س مطابق".split())
    assert hit["distance"] == -2 and hit["cue"] == "عدد"


def check_quotation(collection):
    passages = {"BB00002": 1285, "BH00004": 438}
    shared = (
        "هنالك يحمل عرش الله ملائكة العماء في الانفس الثمان "
        "و قد كان الحكم في ام الكتاب مشهودا"
    )
    selected = set()
    for pin, _, paragraphs in readings(collection):
        if pin in passages:
            paragraph = dict(paragraphs)[passages[pin]]
            assert shared in hamza.normalized(paragraph), pin
            if pin == "BH00004":
                assert hamza.normalized(paragraph).startswith("قوله ")
                assert hamza.normalized(paragraph).endswith(" انتهي")
            selected.add(pin)
    assert selected == passages.keys()


def verify(collection):
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        coverage_data.coverage(coverage_data.corpus(collection), out)
        supplement.compute(collection, out)
        hamza.compute(collection, out)
        assert {p.name for p in out.iterdir()} == OUTPUTS
        for name in sorted(OUTPUTS):
            if (out / name).read_bytes() != (HERE / name).read_bytes():
                raise ValueError(f"{name} differs from the regenerated output")
        check_coverage(out)
        check_supplement(out)
        check_hamza(out)
        check_quotation(collection)
    print(f"Reproduced all {len(OUTPUTS)} audit tables and passed the result checks.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "collection", type=Path, help="Pinned PI_browser/data/collection"
    )
    verify(parser.parse_args().collection)
