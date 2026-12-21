"""Repeat both searches, check the four-letter figure and recount fixed passages."""

from hashlib import sha256
from collections import Counter
from tempfile import TemporaryDirectory
from pathlib import Path
import sys

import middle
import references
from ends import QSHA


def square(name):
    rows = [name]
    for _ in range(len(name) - 1):
        rows.append(rows[-1][-1] + rows[-1][:-1])
    cols = ["".join(z) for z in zip(*rows, strict=True)]
    val = middle.value
    assert set(map(val, rows + cols)) == {val(name)}
    corners = rows[0][0] + rows[0][-1] + rows[-1][0] + rows[-1][-1]
    assert val(corners) - val(name) == val(name[0]) - val(name[2])
    return (
        rows,
        corners,
        val(corners),
        tuple(
            val("".join(t))
            for t in (
                [row[i] for i, row in enumerate(rows)],
                [row[3 - i] for i, row in enumerate(rows)],
            )
        ),
    )


def known():
    assert square("محمد") == (["محمد", "دمحم", "مدمح", "حمدم"], "مدحم", 92, (160, 24))
    assert square("احمد") == (["احمد", "داحم", "مداح", "حمدا"], "ادحا", 14, (4, 24))
    assert [middle.value(s) for s in ["ف", "يو", "ف", "ح"]] == [
        2 * middle.value(c) for c in "محمد"
    ]
    for term in [
        "الفين وثلاثمائة واربعة",
        "الفان وثلاثمئة واربع",
        "دو هزار و سيصد و چهار",
    ]:
        assert references.PATS["total"].fullmatch(term)
    assert list(references.dig("٤٨ ۲٬۳۰۴ ۲۳۰۵ ۴۸۳")) == [(48, 0), (2304, 3)]
    assert [middle.value(w) for w in "ظنون ببلاد رحمن توجه كنند كتاب".split()] == [
        1006,
        39,
        298,
        414,
        124,
        423,
    ]


def main(base, school, qfile):
    assert sha256(qfile.read_bytes()).hexdigest() == QSHA
    known()
    with TemporaryDirectory() as td:
        out = Path(td)
        refs, nums, poems = references.main(base, school, out)
        assert (
            len(refs) == 625 and len(nums) == 8 and {r["number"] for r in nums} == {48}
        )
        assert not any(r["kind"] == "total" for r in refs)
        assert poems["model_two"]["with_5"] == 48
        totals, checks, hits = middle.main(base, school, qfile, out)
        actual = Counter(
            (r["pin"], r["p"], r["word"])
            for r in hits
            if r["inside"] == "حم" and r["total"] == 2304
        )
        assert actual == {
            ("Q19", 1, 1): 3,
            ("BH06910", 4, 84): 1,
            ("AB00852", 5, 34): 1,
            ("AB00335", 1, 48): 1,
        }
        assert not any(r["primary"] for r in hits if not r["pin"].startswith("Q"))
        assert [
            r["hits"] for r in checks if (r["section"], r["scope"]) == ("BH", "all")
        ] == [96, 84, 44, 96, 88, 102]
        assert {
            r["section"]: r["hm"]
            for r in totals
            if r["scope"] == "start" and r["section"] in ("BH", "BB")
        } == {"BH": 259, "BB": 56}
        files = {f.name for f in middle.HERE.iterdir() if f.suffix in {".csv", ".json"}}
        assert files == {f.name for f in out.iterdir()}
        for f in files:
            assert (out / f).read_bytes() == (middle.HERE / f).read_bytes(), f
        print(
            len(files),
            "datasets reproduced. Passage, control sums and rotation checked.",
        )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
