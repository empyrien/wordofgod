"""Check outputs and the separate hand and computer counts of the same words."""

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import values
import exchange
from values import abjad as v, c, HERE, ABC, TERMS


def independently_count(rows):
    opportunities = pref = bare = 0
    for r in rows:
        for s in rows:
            if r["pin"] != s["pin"]:
                opportunities += 1
                pref += int(r["gap"] == s["vx"] + 2)
                bare += int(r["gap"] == s["vx"])
    return opportunities, pref, bare


def main(base):
    if not __debug__:
        raise ValueError("Use normal Python with assertions")
    assert v("مغرب") - v("مشرق") == v("بقدوسيتك") == 602
    assert v("قدوسيتك") == 6 * v("ق") == v("غ") - v("شمس") == 600
    assert v("وتر") - v("د") == v("الوتر") - v("دال") == 602
    assert v("وتر") - v("د") - v("رب") == v("ت") == 400
    assert v("ارتفاع") - v("سلطان") == 602 and v("ارتفاع") - v("علوسلطان") == 496
    assert v("بقيوميتك") == 588
    assert v("لارتفاع") - v("لاسيجلال") == 617
    assert v("لارتفاع") - v("لاستجلال") == 227
    assert v("يظتهرون") - v("يستقهرون") == 740
    assert v("يظهرون") - v("يستقهرون") == 340
    with TemporaryDirectory() as t:
        out = Path(t)
        sums = values.main(base, out)
        population, totals, groups = exchange.main(base, out)
        expected = {p.name for p in HERE.iterdir() if p.suffix in (".csv", ".json")}
        assert {p.name for p in out.iterdir()} == expected
        for name in expected:
            assert (out / name).read_bytes() == (HERE / name).read_bytes(), name
        print(len(expected), "data files reproduced byte for byte.")
        assert [int(r["position"]) for r in c.read(out / "litany.csv")] == [
            3,
            13,
            20,
            37,
            53,
            70,
            87,
            104,
            121,
            138,
            155,
            172,
            182,
            189,
            205,
            222,
            239,
            255,
            272,
        ]
        assert [int(r["gap"]) for r in c.read(out / "eight.csv")] == [
            602,
            602,
            49,
            47,
            602,
            60,
            60,
            60,
        ]
        assert [t["random_counts"] for t in sums["checks"]] == [
            [18, 434, 1172, 2876],
            [19, 756, 2059, 3998],
        ]
        for run in sums["checks"]:
            assert len(run["first_ten"]) == 10
            for r in run["first_ten"]:
                tab = dict(zip(ABC, r["values"], strict=True))
                assert sorted(tab.values()) == values.WEIGHTS
                assert all(tab[k] == v(k) for k in run["fixed"])
                assert (
                    abs(v("مشرق", tab) - v("مغرب", tab)) == v(TERMS[5], tab) == r["gap"]
                )
        assert population == {"BB": 617, "BH": 11417}
        assert [r["rows"] for r in totals] == [
            2553,
            477,
            2550,
            472,
            2558,
            477,
            2555,
            472,
            2553,
            477,
            2550,
            472,
            539,
            28,
            539,
            28,
        ]
        assert [r["groups"] for r in groups[:18:2]] == [4, 6, 7, 4, 2, 5, 0, 1, 0]
        assert [r["pairs"] for r in groups[:18:2]] == [8, 11, 20, 37, 8, 28, 0, 1, 0]
        assert not any(
            r["pref_x"] for r in groups if r["omit_eight"] or r["other_heads"]
        )
        primary = c.read(out / "primary.csv")
        assert Counter(r["litany_x"] for r in primary if r["pref_x"] == "1") == {
            "1": 2,
            "0": 2,
        }
        for r in primary:
            r["gap"] = int(r["gap"])
            r["vx"] = int(r["vx"])
        for r in totals[:4]:
            subset = [
                s
                for s in primary
                if s["pin"].startswith(r["scope"])
                and not (r["omit_eight"] and int(s["exposed"]))
            ]
            assert independently_count(subset) == (
                r["opportunities"],
                r["control_pref_x"],
                r["control_bare_x"],
            )
        print(
            "Independent counts agree. Direct controls and recorded letter assignments checked."
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
