"""Replay a two-verse search and check what supports the cited passages."""

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import compare as m


def main(base, qs):
    if not __debug__:
        raise ValueError("Assertions are required")
    with TemporaryDirectory() as d:
        out = Path(d)
        rows, found, support, counts, shared = m.main(base, qs, out)
        names = {p.name for p in m.HERE.iterdir() if p.suffix in (".csv", ".json")}
        assert names == {p.name for p in out.iterdir()}
        for name in names:
            assert (out / name).read_bytes() == (m.HERE / name).read_bytes(), name
        print(len(names), "tables reproduced byte for byte.")
        assert len(rows) == 1540 and len(found) == 2243
        assert sum(r["known"] for r in rows.values()) == 2
        mountain = rows["علي", "كل", "جبل"]
        assert (mountain["short"], mountain["long"]) == ("59:21", "2:260")
        assert len([r for r in found if r["no"] == mountain["no"]]) == 17
        assert all(r["no"] == mountain["no"] for r in found if r["known"])
        assert not any(r["known"] and r["from_verse"] == "long" for r in support)
        assert all(
            r["radius"] <= 38 and (r["j"] + 1 < r["i"] or r["j"] >= r["i"] + 3)
            for r in support
        )
        assert not any(
            r["from_verse"] == "short" and r["sample"] == "other" for r in shared
        )
        assert Counter(
            (r["w"], r["mode"]) for r in shared if r["sample"] == "other"
        ) == {
            (19, "written"): 30,
            (19, "reduced"): 41,
            (38, "written"): 38,
            (38, "reduced"): 53,
        }
        assert all(
            r["source"] == "لرايته خشعا" and r["mode"] == "reduced"
            for r in shared
            if r["sample"] == "starting"
        )
        active = [
            {r["no"] for r in found if not r["known"] and r["pin"].startswith(c)}
            for c in ("BB", "BH")
        ]
        assert len(set.intersection(*active)) == 70
        assert len(set.union(*active)) == 306
        assert [
            (r["corpus"], r["n"], r["short"], r["long"], r["both"])
            for r in counts
            if r["w"] == 19 and r["mode"] == "reduced" and r["sample"] == "other"
        ] == [
            ("BB", 1203, 2, 165, 1),
            ("QA", 78, 1, 30, 0),
            ("BH", 845, 0, 67, 0),
            ("AB", 178, 0, 34, 0),
        ]
        # Verify the two positive controls from the data, including the next verse.
        wants = {"BB00506": 55, "BB00023": 16}
        docs = {
            k: m.c.inv.paragraphs(raw)
            for k, _, raw in m.c.inv.records(base, "BB")
            if k in wants
        }
        for k, p in wants.items():
            t = "".join(m.tokens(docs[k][p - 1]))
            if k == "BB00506":
                assert "نصبيوفضونوكانهمجرادمنتشرمهطعيناليالداع" in t
            else:
                assert "فخذاربعهمنالطير" in t
        print(
            "All populations, comparison windows, quotation junction and Abraham control verified."
        )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
