"""Check the rule boundaries and reproduce all six released data outputs."""

from csv import DictReader
from pathlib import Path
from tempfile import TemporaryDirectory

from stage_scan import (
    HEADS,
    HERE,
    OLD_BARE,
    VERBS,
    arguments,
    complete_windows,
    measure_slot,
    opportunities,
    previous_headwords,
    scan,
    stage_groups,
)

OUTPUTS = (
    "antecedents.csv",
    "opportunities.csv",
    "permutations.csv",
    "source-control.csv",
    "stages.csv",
    "summary.json",
)


def samples():
    assert [
        HEADS[x] for x in "فبمشيته للارادة وقدر فقضائه باذنا واجلا وكتابا".split()
    ] == list("1234567")
    assert HEADS["قضا"] == "4" and HEADS["اذنك"] == "5"
    assert "الاردة" not in HEADS and "امضاء" not in HEADS
    assert "يؤجل" in VERBS["6"] and "وسينزل" in VERBS["7"]
    assert "نازل" not in VERBS["7"]
    source = "مشية الا مشيتك و لا ارادة الا ارادتك و لا قدر الا قدرك و لا قضاء الا قضائك و لا اذن الا اذنك و لا اجل الا ما قد اجلت و لا كتاب الا ما نزلت".split()
    groups = stage_groups(source)
    ((order, stage),) = complete_windows(groups)
    assert order == "1234567" and len(stage[0].positions) == 2
    (opportunity,) = opportunities(source, groups)
    direction, first, second, prefix, complete, slot = opportunity
    assert direction == "67" and second - first == 7 and complete
    assert prefix == (0, 5, 10, 15, 20)
    assert slot["6"]["introductions"] == [(29, "الا ما قد")]
    assert slot["7"]["introductions"] == [(35, "الا ما")]
    counts = measure_slot("اجل اجل ان يؤجل".split(), "6", 1, 4)
    assert counts["other_verb_form"] == [3] and counts["noun_verb_collision"] == [1]

    words = "كتاب نزلت اجل الا ما اجلت".split()
    (rev,) = opportunities(words, stage_groups(words))
    assert (
        rev[0] == "76" and rev[-1]["7"]["exact"] == [1] and rev[-1]["6"]["exact"] == [5]
    )

    tail = "ارادة قدر قضاء اذن اجل كتاب".split()
    assert not list(complete_windows(stage_groups(["مشية"] + ["و"] * 8 + tail)))
    assert list(complete_windows(stage_groups(["مشية"] + ["و"] * 7 + tail)))
    assert list(
        complete_windows(
            stage_groups(["مشية"] + ["و"] * 7 + ["مشيتك"] + ["و"] * 7 + tail)
        )
    )
    assert not list(
        opportunities(
            ["اجل"] + ["و"] * 8 + ["كتاب"], stage_groups(["اجل"] + ["و"] * 8 + ["كتاب"])
        )
    )

    heads = "سمع بصر كلمات ظهورات شئونات بينات مقامات".split()
    words = heads + ["و"] * 41 + ["مشية"]
    assert previous_headwords(words, 48, OLD_BARE)[1] == list(range(7))
    words = [heads[1], heads[0]] + heads[2:] + ["مشية"]
    assert previous_headwords(words, 7, OLD_BARE)[1] == []
    words = heads + ["و"] * 42 + ["مشية"]
    assert previous_headwords(words, 49, OLD_BARE) is None


def csv_rows(out, name):
    with (out / name).open(encoding="utf-8", newline="") as f:
        return list(DictReader(f))


def fixed_results(out, summary):
    orders = summary["stage_order_counts"]
    assert {p: counts.get("1234567", 0) for p, counts in orders.items()} == {
        "BH": 2,
        "BB": 27,
        "AB": 0,
        "SA": 14,
        "SK": 31,
        "QU": 0,
    }
    all_windows = {p: sum(counts.values()) for p, counts in orders.items()}
    assert (
        all_windows
        == {
            "BH": 2,
            "BB": 31,
            "AB": 0,
            "SA": 18,
            "SK": 44,
            "QU": 0,
        }
        == summary["stage_windows_with_first_to_first_gaps_at_most_eight"]
    )
    assert len(csv_rows(out, "permutations.csv")) == 5040
    bh = [r for r in csv_rows(out, "stages.csv") if r["pin"].startswith("BH")]
    assert [(r["pin"], r["paragraph"], r["group_positions"]) for r in bh] == [
        ("BH00634", "2", "20 | 22 | 24 | 26 | 28 | 30 | 32"),
        ("BH00634", "11", "33 | 35 | 37 | 39 | 41 | 43 | 45"),
    ]
    assert {
        (r["pin"], r["paragraph"], r["will_at"])
        for r in csv_rows(out, "antecedents.csv")
    } == {("BB00082", "3", "79")}
    (control,) = csv_rows(out, "source-control.csv")
    assert control["ajal_introductions"] == "108:الا ما قد"
    assert control["kitab_introductions"] == "114:الا ما"
    assert summary["all_pair_windows"] == {"67": 2, "76": 1}
    assert summary["reviewed_pair_windows"] == {"nouns": 2, "other": 1}
    rates = summary["earliest_reviewed_actions"]["ajal_then_kitab"]["with_five"]
    assert (
        rates["both_exact_person"]
        == rates["ajal_other_action"]
        == rates["kitab_other_action"]
        == 0
    )
    assert rates["opportunities"] == 2 and rates["attributed_or_identified_quote"] == 1


def verify(base, school, qfile):
    samples()
    with TemporaryDirectory() as directory:
        out = Path(directory)
        summary = scan(base, school, qfile, out, HERE / "readings.csv")
        fixed_results(out, summary)
        assert {p.name for p in out.iterdir()} == set(OUTPUTS)
        for name in OUTPUTS:
            assert (HERE / name).read_bytes() == (out / name).read_bytes(), name
    print("All six scan outputs reproduced byte for byte.")


if __name__ == "__main__":
    args = arguments()
    verify(args.collection, args.school_docx, args.quran_json)
