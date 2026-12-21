"""Check archived literary counts and both held continuations against the pinned texts."""

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys

import pairs
import continuation


def main(base):
    if not __debug__:
        raise ValueError("The checks require assertions")
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        pop, table = pairs.main(base, out)
        totals, examples = continuation.main(base, out)
        expected = {
            p.name for p in pairs.HERE.iterdir() if p.suffix in {".json", ".csv"}
        }
        assert expected == {p.name for p in out.iterdir()}
        for name in sorted(expected):
            assert (pairs.HERE / name).read_bytes() == (out / name).read_bytes(), name
        print(len(expected), "CSV and JSON records reproduced byte for byte.")

        # Second implementation used separate loops and disjoint head counts.
        assert pop == {"BB_known": 5, "BH_known": 4, "BB_other": 612, "BH_other": 11410}
        for suf, code, heads, reverse, strict, all_links in (
            ("ك", "known", 30, 10, 4, 20),
            ("ك", "other", 112, 12, 0, 9),
            ("ه", "known", 6, 4, 0, 2),
            ("ه", "other", 34, 2, 0, 7),
        ):
            d = table[f"{suf}_broad_{code}"]
            assert (
                d["additional_heads"] == heads + reverse
                and d["additional_head_first"] == heads
            )
            assert d["links"] == all_links
            assert table[f"{suf}_narrow_{code}"]["links"] == strict
        assert table["ك_broad_other"]["primary"]["winners"] == ["3412", "3421"]
        assert table["ك_broad_other"]["other"]["counts"] == Counter(
            {0: 14, 1: 4, 5: 4, 6: 2}
        )
        assert table["ه_broad_other"]["other"]["counts"] == Counter({0: 12, 2: 6, 4: 6})
        assert (
            len(
                json.loads((out / "summary.json").read_text(encoding="utf8"))["results"]
            )
            == 8
        )
        print("Both independent counts agree, including overlapping spelling aliases.")

        source = next(r for r in examples if r["case"] == "source")
        target = next(r for r in examples if r["case"] == "target")
        assert source["content_s"] == 4 and source["further_hits"] == 10
        assert target["prefix_either"] == 1 and target["content_either"] == 0
        assert target["matched_slots"][5] == source["matched_slots"][2] == "سبوحيتك"
        assert sum(t["pivots"] for t in totals.values()) == 71
        # Each conjunction may be written separately or joined.
        expected = continuation.FIRST + continuation.FURTHER
        for flags in range(8):
            words = expected[:]
            for bit, i in enumerate((11, 3, 0)):
                if (1 << bit) & flags:
                    assert words[i] == "و"
                    words[i : i + 2] = ["و" + words[i + 1]]
            assert continuation.aligned(words, 0)[0] == expected
        print("All eight conjunction variants align. The shifted noun remains a miss.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
