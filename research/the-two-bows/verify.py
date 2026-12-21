"""Check frozen totals, sensitivity, contrary order and the exact sign calculations."""

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from math import comb
import sys
import order
import spelling_checks


def main(base):
    if not __debug__:
        raise ValueError("Assertions are required")
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        stats, rows, chosen, pop = order.main(base, out)
        results, special = spelling_checks.main(base, out)
        expected = {
            p.name for p in order.HERE.iterdir() if p.suffix in {".csv", ".json"}
        }
        assert expected == {p.name for p in out.iterdir()}
        for name in expected:
            assert (out / name).read_bytes() == (order.HERE / name).read_bytes(), name
        print(len(expected), "data files reproduced byte for byte.")
        assert pop["AB"]["paragraphs"] == 41578
        assert len({r["pin"] for r in chosen}) == len(chosen)
        assert not any(r["known"] or r["exact"] or not r["paired"] for r in chosen)
        assert all(r["step"] == 500 * (2 * r["down"] - 1) for r in rows if r["paired"])
        assert Counter(
            r["pin"] for r in chosen if not r["down"] and r["pin"].startswith("BH")
        ) == Counter(["BH00305", "BH00348", "BH01022", "BH01816"])
        assert [r["pin"] for r in rows if r["paired"] and r["made"] and r["rise"]] == [
            "BH00987"
        ]
        assert {r["pin"] for r in rows if r["paired"] and r["complements"]} == {
            "BB00005",
            "BH00987",
            "BH03676",
        }
        records = {(r["author"], r["scope"]): r for r in stats}
        for key, totals in dict(
            by_work=[(30, 9), (274, 4), (322, 9)],
            by_work_spelling=[(13, 4), (20, 1), (23, 2)],
            other_matched=[(46, 13), (313, 6), (350, 14)],
            by_context=[(45, 13), (311, 6), (345, 14)],
        ).items():
            for a, (d, u) in zip(["BB", "BH", "AB"], totals):
                r = records[a, key]
                assert (r["down"], r["up"]) == (d, u)
                if key == "by_work":
                    assert r["tail"] == sum(
                        comb(d + u, k) for k in range(u + 1)
                    ) / 2 ** (d + u)
        s = {
            (r["author"], r["mode"], r["sample"]): (r["down"], r["up"]) for r in results
        }
        assert [
            s[a, "primary", "different_and_not_noun"] for a in ("BB", "BH", "AB")
        ] == [(19, 9), (50, 2), (135, 5)]
        assert [s[a, "fold_ta", "first"] for a in ("BB", "BH", "AB")] == [
            (31, 9),
            (276, 5),
            (341, 11),
        ]
        assert any(r["pin"] == "AB04589" and r["mode"] == "fold_ta" for r in special)
        contrast = [r for r in chosen if r["pin"] in ("BB00408", "BB00411")]
        assert len(contrast) == 2 and contrast[0]["context"] == contrast[1]["context"]
        assert {r["step"] for r in contrast} == {-500, 500}
        print(
            "Two implementations agree on the main counts. Opposite readings in identical immediate context verified."
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
