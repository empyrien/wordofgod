"""Check rule boundaries and regenerate each released table byte for byte."""

from collections import Counter
from csv import DictReader
from pathlib import Path
from tempfile import TemporaryDirectory

from scan import (
    HERE,
    LEXICAL,
    arguments,
    formula_windows,
    lexical_windows,
    order_controls,
    quote_flags,
    repeated_words,
    runs,
    scan,
    tokens,
    units,
)

RELEASED = (
    "runs.csv",
    "run-counts.csv",
    "repeated-words.csv",
    "paired-formulas.csv",
    "lexical-quartets.csv",
    "summary.json",
)


def samples():
    words, at, breaks = tokens([(9, "ذَنْبٌ، سبعة"), (10, "ذنب")])
    assert words == ["ذنب", "سبعة", "ذنب"]
    assert at == [(9, 1), (9, 2), (10, 1)] and breaks == {0, 1, 2}

    def check(phrase, spelling="literal", connector="joined"):
        words = phrase.split()
        return list(runs(words, list(units(words)), spelling, connector))

    assert not check("ذكر الا ذكره و لا بصر الا بصره", connector="written")
    assert len(check("ذكر الا ذكره و لا بصر الا بصره")[0]) == 2
    assert not check("ذكر الا ذكره او بصر الا بصره")
    assert len(check("ذكر الا ذكره ف لا بصر الا بصره", connector="expanded")[0]) == 2
    assert len(check("ذكر الا ذكره او بصر الا بصره", connector="expanded")[0]) == 2
    assert not check("ذكر الا ذكره ثم لا بصر الا بصره", connector="expanded")
    assert not check("ذكر الا ذكره ولا بصر الا بصرك", connector="expanded")
    assert not check("ذكر الا ذكره ولا بصر لولا بصره", connector="expanded")
    assert not check("ذكر الا ذكره ولا حكمة الا حكمته", "hamza")
    assert not check("ذكر الا ذكره ولا قضاء الا قضائه", "ta")
    assert len(check("ذكر الا ذكره ولا حكمة الا حكمته", "ta")[0]) == 2
    assert len(check("ذكر الا ذكره ولا قضاء الا قضائه", "hamza")[0]) == 2

    repeated = check("ذكر الا ذكره ولا بصر الا بصره ولا ذكر الا ذكره ولا علو الا علوه")
    assert [tuple(u.noun for u in row) for row in repeated] == [
        ("ذكر", "بصر"),
        ("بصر", "ذكر", "علو"),
    ]

    words = ("لفظ و " * 7 + "تلك ابواب سبعة " + "لا " * 10).split()
    hits = list(repeated_words(words, set(), len(words)))
    assert hits == [("لفظ", list(range(0, 14, 2)), (16,), tuple(range(0, 14, 2)))]
    assert not list(repeated_words(["لفظ", *words], set(), len(words) + 1))
    assert not list(repeated_words([*words, *(["لا"] * 80)], set(), len(words) + 80))
    assert not list(
        repeated_words("سبعة لفظ لفظ لفظ لفظ لفظ لفظ لفظ".split(), set(), 8)
    )[0][2]

    quartet = (
        "علو الا علوه ولا دنو الا دنوه ولا ظهور الا ظهوره ولا بطون الا بطونه".split()
    )
    formulas = list(formula_windows(quartet, list(units(quartet))))
    assert [order for rule, order, _ in formulas if rule == "written"] == [
        "AD",
        "ZB",
        "ADZB",
    ]
    quartet[-1] = "بطونك"
    assert all(
        order == "AD" for _, order, _ in formula_windows(quartet, list(units(quartet)))
    )

    words = "بالعلو والدنو فظهورك ولبطونه".split()
    assert list(lexical_windows(words, LEXICAL)) == [((0, 0), (1, 1), (2, 2), (3, 3))]
    assert not list(lexical_windows("بالعلاء والدنو فظهورك ولبطونه".split(), LEXICAL))
    assert (
        len(list(lexical_windows([*words[:3], *(["لا"] * 44), words[-1]], LEXICAL)))
        == 1
    )
    assert not list(lexical_windows([*words[:3], *(["لا"] * 45), words[-1]], LEXICAL))
    controls = order_controls(Counter(ADZB=2, ZBAD=1, DAZB=2, DABZ=1, ZADB=8))
    assert controls["all_quartets"] == 14
    assert controls["blocked_axis_quartets"] == 6
    assert controls["blocked_forward_on_both_axes"] == 3

    phrase = "ذكر الا ذكره ولا بصر الا بصره ولا سمع الا سمعه ولا علو الا علوه ولا دنو الا دنوه ولا ظهور الا ظهوره"
    source = check(phrase)[0]
    copy = check(phrase.replace("ولا", "و لا"))[0]
    base = {"length": 6, "unit_starts": "1.1 1.5 1.9 1.13 1.17 1.21"}
    evidence = {**base, "pin": "BB00001", "text": phrase}
    candidate = {**base, "pin": "BH00001", "text": phrase.replace("ولا", "و لا")}
    row = next(quote_flags([(candidate, copy)], [(evidence, source)]))
    assert row["comparison_verbatim"] == row["comparison_shared_order"] == "BB00001:1.1"


def csv_rows(out, name):
    with (out / name).open(encoding="utf-8", newline="") as f:
        return list(DictReader(f))


def fixed_results(out, report):
    assert all(not counts for counts in report["BH"]["maximal_runs"].values())
    assert not any(row["length"] == "6" for row in csv_rows(out, "runs.csv"))
    assert {
        (row["pin"], row["start"], row["length"], row["suffix"])
        for row in csv_rows(out, "runs.csv")
        if int(row["length"]) >= 6
    } == {
        ("BB00349", "11.19", "7", "ه"),
        ("BB00082", "3.44", "7", "ك"),
        ("BB00082", "3.44", "10", "ك"),
        ("BB00082", "3.44", "12", "ك"),
    }
    repeat = csv_rows(out, "repeated-words.csv")
    assert len(repeat) == 1
    assert repeat[0]["word"] == "ذنب" and repeat[0]["cue"] == "سبعة"
    assert repeat[0]["word_at"] == "10.55 10.59 10.63 10.67 10.71 10.76 10.80"
    assert repeat[0]["cue_at"] == "10.83" and repeat[0]["ending_count"] == "7"
    assert len(csv_rows(out, "paired-formulas.csv")) == 4
    assert {
        key: sum(panel["lexical_orders"].values()) for key, panel in report.items()
    } == {"BH": 0, "BB": 39, "AB": 0, "SA": 3, "SK": 4, "QU": 0}


def verify(base, school, qfile):
    samples()
    with TemporaryDirectory() as directory:
        out = Path(directory)
        report = scan(base, school, qfile, out)
        fixed_results(out, report)
        assert {p.name for p in out.iterdir()} == set(RELEASED)
        for name in RELEASED:
            assert (HERE / name).read_bytes() == (out / name).read_bytes(), name
    print("All six scan outputs reproduced byte for byte.")


if __name__ == "__main__":
    args = arguments()
    verify(args.collection, args.school_docx, args.quran_json)
