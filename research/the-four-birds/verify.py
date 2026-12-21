"""Regenerate both scans and inspect raw coordinates behind the claims."""

import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import ends
import passages
import nearby


def main(base, folder, qs):
    if not __debug__:
        raise ValueError("Assertions are required")
    with TemporaryDirectory() as d:
        out = Path(d)
        data, hits, results = ends.main(base, folder, qs, out)
        rows, table, _ = passages.main(base, folder, out)
        extra = nearby.main(out)
        names = {p.name for p in ends.HERE.iterdir() if p.suffix in (".csv", ".json")}
        assert names == {p.name for p in out.iterdir()}
        for name in names:
            assert (out / name).read_bytes() == (ends.HERE / name).read_bytes(), name
        print(len(names), "data files reproduced byte for byte.")
        assert (
            len(data),
            sum(r["begin"] for r in data),
            sum(r["end"] for r in data),
        ) == (299, 87815, 92235)
        assert sum(bool(r["begin"] or r["end"]) for r in data) == 295
        assert Counter(r["pin"][:2] for r in hits) == {"BB": 171, "BH": 81, "AB": 40}
        assert Counter(r["pin"][:2] for r in results) == {"BB": 54, "BH": 55, "AB": 15}
        assert [r for r in results if r["anywhere"]] == [
            dict(
                pin="BB00012",
                source="SK006",
                begin=22,
                end=28,
                gap=115,
                at250="forward",
                at500="forward",
                anywhere="forward",
            )
        ]
        assert {r["pin"]: r["sequence"] for r in table if r["kinds"] >= 2} == {
            "SK006": "point birds gate close",
            "BB00012": "point gate close",
            "BH04736": "birds point",
        }
        assert [r["pin"] for r in rows if r["tag"] == "extra_reverse_close"] == [
            "BH04736"
        ]
        assert [
            (r["pin"], r["source"], r["source_shift"], r["later_gap"])
            for r in extra
            if r["order"] == "reversed"
        ] == [("BB00037", "SK110", -222, 47), ("BH04736", "SK006", -625, 22)]

        # Direct lookup independent of the pair selector. Check all source and
        # later coordinates as full strings, including runs matching one end.
        def locate(ps):
            return {p: ends.join(t) for p, t in ps}

        def confirm(text, p, start, r):
            assert " ".join(text[p][start - 1 : start + 5]) == r["phrase"]

        by_source = {r["source"] for r in hits}
        for k, ps in ends.earlier(folder):
            if k in by_source:
                source = locate(ps)
                for r in hits:
                    if r["source"] == k:
                        confirm(source, r["paragraph"], r["start"], r)
                by_source.remove(k)
        by_later = {r["pin"] for r in hits}
        for k, ps in ends.later(base):
            if k in by_later:
                dest = locate(ps)
                for r in hits:
                    if r["pin"] == k:
                        confirm(dest, r["p"], r["i"], r)
                by_later.remove(k)
        assert not by_later and not by_source
        print("All 292 source and later matches confirmed on the indicated words.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
