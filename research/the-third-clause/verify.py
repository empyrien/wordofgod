"""Test the declared variants and compare a fresh pinned PI run to the saved tables."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from scan import (
    HERE,
    TABLES,
    clauses_and_runs,
    compute,
    controls,
    formulae,
    summarize_run,
    tokens,
)

COLLECTION = (
    Path.home() / "Developer/ChatGPT/Projects/Agents/PI_browser/data/collection"
)


def run(text):
    written, words = tokens(text)
    hits = list(formulae(words))
    return hits, clauses_and_runs(words, written, hits)


def check_variants():
    opening = "وَ ما جَعَل الله لى من"
    refrain = "قل ان يا کل شيئ تشکرون"

    for fragment, kind, length in (
        ("قَدَرة", "short_ta", 13),
        ("قَدْرُهُ", "short_ha", 13),
        ("قَدْر", "short_base", 13),
        ("قدْر إِلَّا ذات قدرِه", "primary", 16),
        ("قَدَرة إلا ذات قدرَتِه", "auxiliary_full", 16),
        ("قدرة الا ذات قدره", "regular", 16),
        ("قدرة إلا و ب", "other", 16),
        ("قدرت إلا و ب قدرة", "other", 17),
        ("قدرت إلا وب قدرة", "other", 16),
    ):
        hits, groups = run(f"{opening} {fragment} {refrain}")
        assert [hit[0] for hit in hits] == ["opening", "refrain"], hits
        (clause,) = groups[0]
        assert clause["kind"] == kind, (fragment, clause)
        assert clause["word_count"] == length, (fragment, clause)
        assert clause["written_middle"] == fragment, (fragment, clause)
        assert clause["refrain_start"] == length - 5, (fragment, clause)

    for spelling in ("شَيْء", "شيئ", "شئ", "شی", "شيىء"):
        _, groups = run(f"وَمَا جَعَلَ اللّٰهُ لِی من قدر قُلْ إن يا كُل {spelling} تشكرون")
        (clause,) = groups[0]
        assert clause["word_count"] == 12
        assert clause["written_noun"] == "قدر"

    _, groups = run(
        f"{opening} قدرة {refrain} {opening} ارادة الا ذات ارادته {refrain}"
    )
    summary = summarize_run(groups[0])
    assert (summary["clauses"], summary["short"], summary["regular"]) == (2, 1, 1)
    assert [clause["start"] for clause in groups[0]] == [1, 14]

    _, groups = run(f"{opening} قدرة {refrain} ثم {opening} ارادة {refrain}")
    assert [len(group) for group in groups] == [1, 1]
    _, groups = run(f"{opening} قدرة {opening} اذن {refrain} {refrain}")
    assert [len(group) for group in groups] == [1]
    assert groups[0][0]["written_noun"] == "اذن"
    assert run(f"{opening} قدرة")[1] == run(refrain)[1] == []


def check_controls():
    listed = "كتاب و قضاء و مشيئة و قدر و اذن و ارادة و اجل"
    _, words = tokens(listed)
    assert [(row["construction"], row["noun_slots"]) for row in controls(words)] == [
        ("bare_list", "7 4 1 3 5 2 6"),
        ("seven_noun_cluster", "7 4 1 3 5 2 6"),
    ]
    _, words = tokens(
        "ومن المشية ومن الإرادة ومن القدرة ومن القضاء ومن الإذن ومن الأجل ومن الكتاب"
    )
    assert [row["construction"] for row in controls(words)] == [
        "min_noun",
        "seven_noun_cluster",
    ]
    _, words = tokens(
        "الا ذات مشيته الا ذات ارادته الا ذات قدرته الا ذات قضائه الا ذات اذنه الا ذات اجله الا ذات كتابه"
    )
    assert [row["construction"] for row in controls(words)] == [
        "illa_dhat_possessive",
        "seven_noun_cluster",
    ]
    _, words = tokens(listed.replace("و اجل", "خبر " * 112 + "اجل"))
    assert not list(controls(words))


def verify(collection):
    check_variants()
    check_controls()
    with TemporaryDirectory(prefix="third-clause-") as folder:
        out = Path(folder)
        compute(collection, out)
        for name in (*TABLES, "scan.json"):
            if (out / name).read_bytes() != (HERE / name).read_bytes():
                raise SystemExit(f"Pinned replay differs for {name}")
    print(
        "Formula, variant, run and control tests passed. Pinned scan reproduces all six outputs."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path, default=COLLECTION, nargs="?")
    verify(parser.parse_args().collection)
