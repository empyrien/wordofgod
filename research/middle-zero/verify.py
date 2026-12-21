"""Regenerate the census and compare every released table byte-for-byte."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from zero_scan import (
    HERE,
    Number,
    digit_script,
    gap,
    middle_pairs,
    number_words,
    run,
    tags,
)


def verify(base, school):
    examples = {
        "ستة وستون": (66, "ar", False),
        "مئتين واثنتين": (202, "ar", False),
        "ست وستمائة": (606, "ar", False),
        "وستمائة وست وستون": (606, "ar", True),
        "دويست و دو": (202, "fa", False),
        "شش صد و شش": (606, "fa", False),
        "بيست و دو": (22, "fa", False),
        "شصت و شش": (66, "fa", False),
    }
    for sample, expected in examples.items():
        assert [(n.n, n.form, n.compound) for n in number_words(sample.split())] == [
            expected
        ], sample
    assert [digit_script(x) for x in ("606", "٦٠٦", "۶۰۶")] == [
        "western",
        "arabic",
        "persian",
    ]
    assert "zero" in tags("والصفر") and "zero" not in tags("الصفرة")
    assert "limits_exact" in tags("بالحدود") and "loss_exact" in tags("والمفقود")
    nums = [
        Number(0, 0, 22, "digit", "۲۲"),
        Number(48, 48, 202, "digit", "٢٠٢"),
        Number(49, 49, 202, "digit", "202"),
    ]
    assert gap(nums[0], nums[1]) == 48
    assert list(middle_pairs(nums, written_only=True)) == [
        (nums[1], (nums[0],)),
        (nums[2], ()),
    ]
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        run(base, school, out)
        expected = {p.name for p in HERE.glob("zero_*.csv")}
        outputs = {p.name for p in out.glob("zero_*.csv")}
        assert len(expected) == 7 and expected == outputs, (expected, outputs)
        for name in sorted(expected):
            assert (out / name).read_bytes() == (HERE / name).read_bytes(), name
    print("All seven census tables reproduced byte-for-byte.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: verify.py PI_COLLECTION SCHOOL_DOCX")
    verify(*map(Path, sys.argv[1:]))
