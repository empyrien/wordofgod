"""Verify the search boundaries and reproduce all eleven data outputs."""

from collections import Counter
from csv import DictReader
import gzip
from tempfile import TemporaryDirectory
from pathlib import Path

from lights_scan import (
    HERE,
    Hit,
    all_gap_two,
    all_nouns,
    arguments,
    compound_number,
    cue_forms,
    cue_scope,
    hit_fields,
    normalized,
    noun_locations,
    one_change,
    possible_hits,
    scan,
    sentence_rows,
    tests,
)

OUTPUTS = (
    "bh-seven-windows.csv",
    "control-sample.csv",
    "cue-hits.csv.gz",
    "cues.csv.gz",
    "length-matrix.csv.gz",
    "noun-occurrences.csv",
    "noun-proximity.csv",
    "paragraph-hits.csv.gz",
    "sentence-controls.csv",
    "full-paragraph.csv",
    "summary.json",
)


def lex(raw):
    words = normalized(raw).split()
    return words, list(cue_forms(words, raw))


def samples():
    spellings = (
        ("سبع أحرف", "literal_bare", "", "", ""),
        ("الحروف السبعة", "article_only", "", "", ""),
        ("وبسبعة أحرف", "bound_preposition", "", "", ""),
        ("فسبعة حروف", "bound_conjunction", "", "", ""),
        ("و سبعة حروف", "literal_bare", "و", "", ""),
        ("سبعة ب حروف", "detached_between", "", "ب", ""),
        ("حرف و۷", "attached_to_digit", "", "", "و"),
        ("ب٧ حروف", "attached_to_digit", "", "", "ب"),
        ("۷ حرف", "literal_bare", "", "", ""),
        ("هفت حرف", "literal_bare", "", "", ""),
    )
    for raw, scope, outside, between, attached in spellings:
        _, (cue,) = lex(raw)
        assert cue.n == 7 and cue_scope(cue) == scope, raw
        assert (
            cue.outside_detached,
            cue.internal_detached,
            cue.attached_digit_prefix,
        ) == (
            outside,
            between,
            attached,
        ), raw
    assert not lex("سبعة من أحرف")[1]
    for raw in ("علم بيست و هفت حرف", "سبعة عشر حرفا", "حروف سبعة عشر"):
        words, (cue,) = lex(raw)
        assert compound_number(words, cue)
    words, (cue,) = lex("شهد علي ذات حروف السبع في البيان")
    assert cue.n == 7 and not compound_number(words, cue)
    assert one_change("النيرين", "النيران") == 5
    assert one_change("النيرين", "النيرانن") is None
    assert one_change("النيرين", "النيرين") is None
    assert one_change("النيتير", "النيران") is None
    words = "النيرين حر النيران".split()
    assert all_gap_two(words) == (1, [Hit(0, 2, 5)])
    assert tests(hit_fields(words, Hit(0, 2, 5)))["forward_sixth_gap2"]
    reverse = words[::-1]
    assert not tests(hit_fields(reverse, Hit(0, 2, 5)))["forward_sixth_gap2"]
    assert tests(hit_fields(reverse, Hit(0, 2, 5)))["either_sixth_gap2"]
    assert possible_hits(words + ["و"] * 13, 0, 16)[2] == [Hit(0, 2, 5)]
    assert not possible_hits(["النيرين"] + ["و"] * 15 + ["النيران"], 0, 16)[2]
    hits = [
        *noun_locations("BH00001", 6, ["النيرين"], 0),
        *noun_locations("BH00001", 7, ["بالنيران"], 47),
        *noun_locations("BH00001", 7, ["والنيران"], 48),
    ]
    (pair,) = all_nouns(hits)
    assert (pair["right_paragraph"], pair["width"], pair["scope"]) == (
        7,
        48,
        "bound_preposition",
    )
    assert [r["N"] for r in sentence_rows() if r["any_change_gap2"]] == [7]


def read_csv(path):
    opener = gzip.open if path.suffix == ".gz" else Path.open
    with opener(path, "rt", encoding="utf-8", newline="") as f:
        return list(DictReader(f))


def fixed_results(out, report):
    totals = report["coverage_and_paragraph_controls"]
    assert sum(d["words"] for d in totals.values()) == 12_454_092
    assert sum(d["seven_letter_gap2_opportunities"] for d in totals.values()) == 60_144
    assert sum(d["forward_sixth_gap2"] for d in totals.values()) == 1
    assert sum(d["either_sixth_gap2"] for d in totals.values()) == 2
    assert sum(d["any_substitution_gap2"] for d in totals.values()) == 793
    assert report["seven_cue_readings"]["BH"] == {
        "seven_letter_title": 1,
        "excluded": 1,
    }
    assert report["seven_cue_readings"]["BB"] == {
        "seven_letter_title": 223,
        "letter_count": 13,
        "overlap": 1,
    }
    assert all(
        row["hit_pairs"] == 0
        for row in report["after_seven_sensitivities"]
        if row["stratum"] == "new_context_screened_two_written_words"
    )
    full = read_csv(out / "full-paragraph.csv")
    assert full[6]["matching_pairs"] == "15:النيرين 17:النيران pos6 ي→ا"
    assert sum(len(r["words"].split()) for r in full) == 24
    cues = {row["cue_id"]: row for row in read_csv(out / "cues.csv.gz")}
    seven_hits = [
        r
        for r in read_csv(out / "cue-hits.csv.gz")
        if r["length"] == "7" and cues[r["cue_id"]]["N"] == "7"
    ]
    assert {r["cue_id"] for r in seven_hits if r["side"] == "after"} == {
        "BB00002:2189:9-10:7"
    }
    assert len(seven_hits) == 4
    assert all(
        (r["tokens"], r["eligible_any_distance"], r["eligible_gap2"])
        == ("16", "0", "0")
        for r in read_csv(out / "bh-seven-windows.csv")
    )
    (noun_pair,) = read_csv(out / "noun-proximity.csv")
    assert (noun_pair["pin"], noun_pair["left_paragraph"], noun_pair["width"]) == (
        "BB00002",
        "2189",
        "3",
    )
    sample = read_csv(out / "control-sample.csv")
    readings = read_csv(HERE / "sample-readings.csv")
    keys = ("pin", "paragraph", "left", "right")
    assert {tuple(r[k] for k in keys) for r in sample} == {
        tuple(r[k] for k in keys) for r in readings
    }
    assert Counter(r["reading"] for r in readings) == {
        "distinct_words": 13,
        "inflection": 5,
        "prefix": 3,
    }


def verify(base, school, qfile):
    samples()
    with TemporaryDirectory() as directory:
        out = Path(directory)
        report = scan(base, school, qfile, out, HERE / "cue-readings.csv")
        fixed_results(out, report)
        assert {p.name for p in out.iterdir()} == set(OUTPUTS)
        for name in OUTPUTS:
            assert (HERE / name).read_bytes() == (out / name).read_bytes(), name
    print("All eleven scan outputs reproduced byte for byte.")


if __name__ == "__main__":
    args = arguments()
    verify(args.collection, args.school_docx, args.quran_json)
