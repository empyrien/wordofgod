"""Separate point readings, whole pairs and absences in the list of nineteen."""

from pathlib import Path
from tempfile import TemporaryDirectory
import sys
from lists import HERE, locate, collect, readings, write

VALUES = dict(
    zip(
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
        [*range(1, 10), *range(10, 100, 10), *range(100, 1000, 100), 1000],
        strict=True,
    )
)
TEST = {12, 17, 18}
# Read right-to-left, including the following letter if present. '?' means unclear, '-' a missing clause.
# An apparent bāʾ is kept as written, including in the second slot. See pages.md for qualifications.
COMMON = "ا ب ج د ه و ز ح ط ي اي"
HANDS = {
    "Bayanic_408": COMMON + " بي جي دي هي وي ?ي حي طي",
    "Ocean_JAPA": COMMON + " يي جي دي هي وي ري حي طي",
    "BKW_12": COMMON + " يي جي دي هي وي ري حي طي",
    "BKW_19": COMMON + " يي جي دي هي وي ري حي طي",
    "INBA_64_print": COMMON + " بي جي دي هي وي زي حي طي",
    "INBA_64_photo": "ا ب ج د ? و ز ح ط ي اي بي جي دي هي وي زي - طي",
    "Princeton_2": "ا ب ج د ه و ز ح ظ ي اي بي ج? د? هب وب زي حي ظي",
    "Princeton_3": "ا ب ج د ه و ز ح ط ب اب بب جب دب هب وب زب حب طب",
}


def forecast(n):
    units = n if n <= 10 else n - 10
    return "ابجدهوزحطي"[units - 1] + ("ي" if n > 10 else "")


def extract(base):
    pin = "BB00005"
    ps = next(ps for k, _, ps in readings(base, "BB") if k == pin)
    _, _, tokens, _ = locate([(1422, dict(ps)[1422])])
    nums, names = collect(tokens)
    names = dict(names)
    result = []
    for start, end, n, _ in nums[:19]:
        assert len(result) + 1 == n and tokens[end] == "علي"
        i = end + 1
        result.append(names[i] + names.get(i + 1, ""))
    assert len(result) == 19
    return result


def val(s):
    if "?" in s or "-" in s:
        return ""
    return sum(VALUES[c] for c in s)


def score(a, b):
    if a == "-":
        return "missing"
    if "?" in a:
        return "unclear"
    return "match" if a == b else "different"


def compute(base, out):
    inputs = {"PI": extract(base), **{k: v.split() for k, v in HANDS.items()}}
    assert {j + 1 for j, a in enumerate(inputs["PI"]) if a != forecast(j + 1)} == TEST
    totals = []
    records = []
    for source, terms in inputs.items():
        assert len(terms) == 19
        rows = []
        for i, pair in enumerate(terms, 1):
            wanted = forecast(i)
            assert val(wanted) == i
            if pair != "-":
                assert len(pair) == len(wanted)
            rows.append(
                dict(
                    source=source,
                    position=i,
                    target=int(i in TEST),
                    expected=wanted,
                    reading=pair,
                    sum=val(pair),
                    first=score(pair[0], wanted[0]),
                    second=score(pair[-1], wanted[-1]) if i > 10 else "",
                    whole=score(pair, wanted),
                )
            )
        records.extend(rows)
        for scope in ("targets", "controls", "all"):
            selected = [
                r for r in rows if scope == "all" or r["target"] == (scope == "targets")
            ]
            for part in ("first", "second", "whole"):
                flags = [r[part] for r in selected if r[part]]
                totals.append(
                    dict(
                        source=source,
                        scope=scope,
                        part=part,
                        expected=len(flags),
                        **{
                            c: flags.count(c)
                            for c in ("match", "different", "unclear", "missing")
                        },
                    )
                )
    write(out / "readings.csv", records)
    write(out / "totals.csv", totals)
    return totals


def replay(base):
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        rows = compute(base, out)
        for name in ("totals.csv", "readings.csv"):
            assert (HERE / name).read_bytes() == (out / name).read_bytes(), name
        r = {(t["source"], t["scope"], t["part"]): t for t in rows}
        for k in ("Princeton_2", "Princeton_3"):
            assert r[k, "targets", "first"]["match"] == 3
        assert r["Princeton_3", "targets", "whole"]["different"] == 3
        assert r["Princeton_2", "targets", "whole"]["match"] == 3
        assert r["INBA_64_photo", "targets", "first"]["missing"] == 1
        assert r["INBA_64_print", "all", "whole"]["match"] == 19
        assert r["PI", "all", "whole"]["match"] == 16
        print(
            "Verified nine readings, 171 positions, first letters and whole assignments."
        )


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "--write":
        compute(Path(sys.argv[1]), HERE)
    replay(Path(sys.argv[1]))
