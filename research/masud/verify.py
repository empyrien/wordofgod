"""Rebuild all data without touching the copies in the checkout."""

from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import openings as o
import later
import spellings
from collections import Counter
from itertools import pairwise


def confirm_cues(base, school, found, known):
    # Independent string assembly starting from the end token. Check both
    # cue locations and every recorded background pair in the source again.
    actual = set()
    pairs = set()
    ids = {r["pin"] for r in [*found, *known]}
    for pin, ps in later.inventory(base, school):
        if pin not in ids:
            continue
        for i, (p, w, t) in enumerate(ps):
            if t.endswith(("ص", "ق")):
                s = ""
                for r, at, text in reversed(ps[max(0, i - 5) : i + 1]):
                    if r != p:
                        break
                    s = text + s
                    if len(s) > 6:
                        break
                    if s in later.CUES:
                        actual.add((pin, p, at, s))
                        break
            if i == 0:
                continue
            r, idx, a = ps[i - 1]
            if r != p or min(len(a), len(t)) < 2:
                continue
            suff = a[-1] + t[-1]
            if suff not in later.LOOKUP:
                continue
            if o.value(a[:-1] + t[:-1]) == later.LOOKUP[suff]:
                pairs.add((pin, p, idx, a + " " + t))
    assert actual == {
        (r["pin"], r["p"], r["word"], r["surface"].replace(" ", "")) for r in found
    }
    assert pairs == {(r["pin"], r["p"], r["word"], r["pair"]) for r in known}


def main(base, school, qfile):
    if not __debug__:
        raise ValueError("Run with assertions enabled")
    with TemporaryDirectory() as td:
        out = Path(td)
        sites, tests, pairs, margin = o.main(qfile, out)
        forms = {r["opening"] for r in sites}
        assert len(sites) == 29 and len(forms) == 14
        assert Counter(map(len, forms)) == {1: 3, 2: 4, 3: 3, 4: 2, 5: 2}
        assert sum(r["first"] for r in tests) == 137
        assert sum(r["first"] for r in tests if r["chapter"] not in (19, 42)) == 124
        assert [(r["chapter"], r["pair"]) for r in tests if r["hit"]] == [
            (19, "ربك عبده")
        ]
        assert {r["chapter"] for r in tests if r["relaxed"]} == {2, 19}
        assert [r["chapter"] for r in margin if r["both"]] == [19]
        assert [
            r["pair"] for r in pairs if r["ends"] == "كه" and r["number"] == 278
        ] == ["ربك عبده"]
        # Additional check including the otherwise excluded verse seams.
        q = o.quran(qfile)
        extra = []
        for s in sites:
            initial = s["opening"]
            if len(initial) < 2:
                continue
            _, _, words = o.after(q, s["chapter"])
            for left, right in pairwise(words[:19]):
                a, b = left[-1], right[-1]
                if min(len(a), len(b)) < 2:
                    continue
                extra.append((s["chapter"], o.check(a, b), initial))
        assert len(extra) == 468
        assert [
            n
            for n, (suffix, number), start in extra
            if suffix == start[:2]
            and any(
                len(t) == len(start) and t != start and o.value(t) == number
                for t in forms
            )
        ] == [19]
        checks = spellings.main(qfile, out)
        assert checks[1]["both"] == 1
        cues, readings, locations, summary, stats = later.main(base, school, out)
        assert len(cues) == 81 and all(not r["both19"] and not r["both5"] for r in cues)
        assert Counter(r["pin"][:2] for r in cues) == {"BB": 15, "SA": 5, "SK": 61}
        assert [r["exact"] for r in stats] == [0, 0, 1, 13, 0]
        assert all(r["form"] == "long" for r in locations if r["terms"] == 3)
        assert [
            r["pin"]
            for r in locations
            if r["terms"] == 3 and r["order"] == " ".join(later.LONG)
        ] == ["BB00514", "BB00012", "BH01145"]
        confirm_cues(base, school, cues, readings)
        names = {f.name for f in o.HERE.iterdir() if f.suffix in (".csv", ".json")}
        assert names == {f.name for f in out.iterdir()}
        for f in names:
            assert (out / f).read_bytes() == (o.HERE / f).read_bytes(), f
        print(len(names), "data files match byte for byte. Cues and numbers checked.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
