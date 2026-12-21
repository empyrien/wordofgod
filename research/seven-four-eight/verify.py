"""Rebuild the public manifest, retaining unrelated numeric hits."""

from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import products as x
from turns import normalized


def fixture(s):
    return [n for a, b, n in x.numbers(normalized(s).split())]


def main(base, school):
    assert fixture("ستة وخمسون و سِتّ وخمسين، ٥٦، پنجاه و شش، ۵۶") == ["56"] * 5
    assert fixture("ماتين وثمانيه وعشرين مائتين وأربعة وعشرين مئتان وثمان وعشرون") == [
        "228",
        "224",
        "228",
    ]
    assert fixture("دویست و بیست و چهار ۲۲۸ مایتین واربعة وعشرين") == [
        "224",
        "228",
        "224",
    ]
    assert fixture("ثمانية وعشرون سبعة وستين خمسون") == []
    assert x.around([1, 2, 130, 131, 132, 260, 261], 130, 132) == [2, 260]
    w = normalized("سبع مراتب في أربعة عوالم اضربها في مائتين وثمانية وعشرين").split()
    a, b, n = next(x.numbers(w))
    loc = [(1, i + 1) for i in range(len(w))]
    row = x.emit("TEST", w, loc, x.marks(w), a, b, n)
    assert not row["eight"] and row["close"] == 0
    with TemporaryDirectory() as d:
        dest = Path(d)
        total = x.compute(base, school, dest)
        assert (
            total["BB"]["228_close"] == 1
            and sum(
                v["56_close"] + v["224_close"] + v["228_close"] for v in total.values()
            )
            == 1
        )
        assert sum(v["all_factors_by_operation"] for v in total.values()) == 17
        for f in ("total.json", "numbers.csv", "other-products.csv"):
            assert (dest / f).read_bytes() == (x.HERE / f).read_bytes(), f
    print("Matched three files, nesting and boundary fixtures.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
