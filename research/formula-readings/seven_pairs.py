"""Audit the two prior forecasts against transcribed facts from pp.199–200.
python3 -B seven_pairs.py OUT
No network access. Human readings in data/fourteen-print.csv are material inputs.
"""

import csv
import json
import sys
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

from four_operations import ABC, ab
from numeral_advice import write

HERE = Path(__file__).resolve().parent
PEOPLE = "محمد علي فاطمه حسن حسين علي محمد جعفر موسي علي محمد علي حسن محمد".split()
STEPS = "مشية ارادة قدر قضا اذن اجل كتاب".split()
PLAN = "b074b7eacb6829700e01d13db3e26bd4d213895b0f001c9d2eeeedea2af1aa3b"
WORDS = "fc0954b253663d436af7d3970f0274a33e00cb70c35c7a2d67b2e4201e44ff5c"


def input_data():
    a = HERE.parent / "twenty-eight-relations" / "seen-plan.md"
    b = HERE.parent / "order-clues" / "names-in-the-circle-plan.md"
    assert sha256(a.read_bytes()).hexdigest() == PLAN
    assert sha256(b.read_bytes()).hexdigest() == WORDS
    assert (
        "1001 ‘Alí, 1010 Muḥammad, 1011 ‘Alí, 1100 Muḥammad, 1101 ‘Alí, 1110 Ḥasan and 1111 Muḥammad"
        in a.read_text()
    )
    assert "مظلل and عظم the predicted word is ضار" in b.read_text()
    grid = json.loads((HERE.parent / "order-clues" / "ring-names.json").read_text())["grid"]
    with (HERE / "data/fourteen-print.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert [int(r["row"]) for r in rows] == list(range(1, 15))
    return grid[:14], rows


def single_edit(t):
    """All substitutions, insertions and deletions in the 28-letter alphabet."""
    changes = set()
    for i in range(len(t) + 1):
        if i < len(t):
            changes.add(t[:i] + t[i + 1 :])
        for ch in ABC:
            changes.add(t[:i] + ch + t[i:])
            if i < len(t):
                changes.add(t[:i] + ch + t[i + 1 :])
    return changes - {t}


def stages():
    # Decimal places, not binary positional values. Omit the empty set and the one alone.
    decimal = (1, 10, 100, 1000)
    return sorted(sum(c) for k in range(1, 5) for c in combinations(decimal, k) if sum(c) != 1)


def split():
    first = []
    repeated = []
    for i, name in enumerate(PEOPLE):
        (first if name not in PEOPLE[:i] else repeated).append(i)
    assert first == [0, 1, 2, 3, 4, 7, 8] and repeated == [5, 6, 9, 10, 11, 12, 13]
    return first, repeated


def wordrow(o):
    """Check every adjacent grouping of the ambiguous final three tokens.
    A diagnostic on the inspected input, independent of any later source retrieval.
    """
    terms = "ظهور باب ظاهر".split()
    rows = []
    for a, b in product([False, True], repeat=2):
        groups = [""]
        for w, sep in zip(terms, [False, a, b], strict=True):
            if sep:
                groups.append(w)
            else:
                groups[-1] += (" " if groups[-1] else "") + w
        vals = [ab(t.replace(" ", "")) for t in groups]
        rows.append(
            [
                int(a),
                int(b),
                " / ".join(groups),
                " ".join(map(str, vals)),
                int(all(v == 1111 for v in vals)),
                sum(1 for v in vals if v in [1101, 1110]),
            ]
        )
    assert sum(r[-2] for r in rows) == 1 and not any(r[-1] for r in rows)
    write(o, "fourteen-ending", "cut1 cut2 grouping values all_1111 groups_at_1101_or_1110", rows)


def check(o):
    o.mkdir(parents=True, exist_ok=True)
    old, printrows = input_data()
    first, rep = split()
    order = first + rep
    stage = stages()
    assert stage == [r["expected"] for r in old]
    expected = [PEOPLE[i] for i in order]
    assert [i for i, (x, y) in enumerate(zip(PEOPLE, expected), 1) if x != y] == [6, 7, 8, 9]
    assert expected[7:] == "علي محمد علي محمد علي حسن محمد".split()
    results = []
    table = []
    for i, (printed, earlier, num, name) in enumerate(
        zip(printrows, old, stage, expected, strict=True)
    ):
        digit = int(printed["digits"])
        sign = printed["sign"]
        word = printed["other"]
        actor = printed["person"].split()[0]
        person = actor.removeprefix("ال")
        term = printed["stage"].removeprefix("تنزل ").removeprefix("ال").replace("ه", "ة")
        assert printed["stage"].startswith("تنزل ") == (i >= 7)
        spelling = "".join(
            x for x, place in zip("غقيا", [1000, 100, 10, 1], strict=True) if num // place % 10
        )
        assert ab(spelling) == num
        exact = int(actor == name)
        qualified = int(person == name)
        results.append(
            [
                i + 1,
                order[i] + 1,
                name,
                PEOPLE[i],
                int(name != PEOPLE[i]),
                exact,
                qualified,
                num,
                digit,
                int(num == digit),
                ab(sign),
                int(ab(sign) == num),
                int(ab(sign) == digit),
                spelling,
                int(sign == spelling),
                STEPS[i % 7],
                int(term == STEPS[i % 7]),
                ab(word) if word else "",
                int(ab(word) == num) if word else "",
                earlier["term"],
                int(word == earlier["term"]) if word else "",
            ]
        )
    assert [r[0] for r in results if not r[5]] == [14]
    assert all(r[6] and r[11] and r[16] for r in results)
    assert [r[0] for r in results if not r[9]] == [12]
    assert [r[0] for r in results if not r[14]] == [14]
    assert [r[0] for r in results if r[18] == 0] == [3]
    assert [r[0] for r in results if r[18] == ""] == [12, 13]
    assert [r[0] for r in results if r[20] == 1] == [2, 4, 5, 6, 7, 9, 10, 11]
    write(
        o,
        "fourteen-align",
        "row chronological_position called regular discriminates exact_first_token normalized_given called_value printed digits_match sign_sum sign_matches_call sign_matches_print descending_sign descending_literal stage_called normalized_stage_match other_sum other_matches_call previous_PI_term PI_term_exact",
        results,
    )
    for label, ix in [
        ("chronological", list(range(14))),
        ("first_then_repeats", order),
        ("repeats_then_first", rep + first),
        ("reverse", list(range(13, -1, -1))),
    ]:
        names = [PEOPLE[j] for j in ix]
        actual = [t["person"].split()[0] for t in printrows]
        raw = [int(x == y) for x, y in zip(actual, names)]
        stem = [int(x.removeprefix("ال") == y) for x, y in zip(actual, names)]
        table.append(
            [label, sum(raw), sum(stem), sum(stem[5:9]), sum(stem[7:]), "".join(map(str, stem))]
        )
    write(
        o,
        "fourteen-orders",
        "order exact_first normalized_given discriminating_4 last_seven pattern",
        table,
    )
    # Exact score of a single previously nominated cell, not a post hoc search for a good example.
    focus = old[7]
    near = {w for w in single_edit(focus["term"]) if ab(w) == 1001}
    assert near == set(focus["neighbors"]) == {"ضار"}
    assert [r["other"] for r in printrows[6:9]] == ["مظلل", "ضار", "عظم"]
    assert ab("ضاد") == 805 and ab("ضار") == 1001
    assert ab("ديموم") == 100 and ab("دعوم") == 120
    assert ab("مليك") == 100 and ab("مغني") == 1100
    print("Names, exact / qualified / discriminating four", table)
    print(
        "Printed matches in the second half (digits; combined with exact first token)",
        sum(r[9] for r in results[7:]),
        sum(r[9] * r[5] for r in results[7:]),
    )
    print(
        "Signs, letters and actual lexical agreements",
        sum(r[11] for r in results),
        Counter(r[18] for r in results),
        sum(r[20] == 1 for r in results),
    )
    wordrow(o)


if __name__ == "__main__":
    check(Path(sys.argv[1]))
