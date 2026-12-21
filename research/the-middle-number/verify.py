"""Replay the comparison, cross-check independent results and keep the negative cases."""

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

import balance as b


def main(base):
    if not __debug__:
        raise ValueError("Run without optimization")
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        stats, near, words, pairs = b.main(base, out)
        names = {p.name for p in b.HERE.glob("*.csv")}
        assert names == {p.name for p in out.iterdir()}
        for name in names:
            assert (out / name).read_bytes() == (b.HERE / name).read_bytes(), name
        print(len(names), "CSV files reproduced byte for byte.")
        for name, counts in {
            "primary": [3030, 42, 3],
            "earlier": [3030, 43, 3],
            "raw": [3035, 40, 3],
            "third": [567, 14, 0],
        }.items():
            by = [r for r in stats if r["panel"] == name and not r["omit_example"]]
            assert [
                sum(r["rows"] for r in by if r["subset"] == s)
                for s in ("all", "one", "one_lam")
            ] == counts
            found = [r for r in near if r["panel"] == name and not r["delta"]]
            assert len(found) == (name != "third")
            for r in found:
                assert b.by_position(r) == ("BH03676", 3, 9, 13)
                assert (r["gap"], r["vx"], r["vy"]) == (500, 502, 498)
        assert [r["rows"] for r in stats[-4:]] == [2, 1, 13, 3]
        assert all(not (r["mean"] or r["near"]) for r in stats[-4:])
        assert sorted(r["delta"] for r in near if r["panel"] == "primary") == [
            -4,
            -3,
            -2,
            -2,
            0,
            2,
        ]
        assert Counter(r["word"] for r in words) == {
            "يخشع": 11,
            "يخضع": 25,
            "لالوهيتك": 4,
            "لازليتك": 2,
            "الوهيتك": 80,
            "ازليتك": 230,
        }
        assert Counter((r["kind"], r["within"]) for r in pairs) == {
            ("verb", 0): 1,
            ("verb", 1): 5,
            ("complement", 0): 6,
            ("complement", 1): 7,
        }
        repeat = [r for r in b.c.read(out / "repeated.csv") if r["panel"] == "primary"]
        assert len(repeat) == 57 and sum(int(r["rows"]) for r in repeat) == 191
        assert not any(int(r["hits"]) for r in repeat)
        # Recheck primary counts using direct pairs of contributions by different works.
        for who, three in [("BB", (5508894, 1211, 2)), ("BH", (222660, 31, 5))]:
            items = [r for r in b.stored("primary") if r["pin"].startswith(who)]
            n, m, o = 0, 0, 0
            for r in items:
                g = r["gap"]
                for alt in items:
                    if r["pin"] == alt["pin"]:
                        continue
                    n += 1
                    dx = alt["vx"] - g
                    dy = alt["vy"] - g
                    if dx == -dy and dx:
                        m += 1
                        o += dx == 2
            assert (n, m, o) == three
            z = b.controls(items)
            assert (
                z["opportunities"],
                z["control_mean"],
                z["control_ordered"],
            ) == three
        print(
            "Two counts agree. Direct substitution, exact midpoint, near misses and repeated groups checked."
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
