"""Rebuild the source cache and compare all five derived files with this checkout."""

from pathlib import Path
import tempfile
import subprocess
import sys
import json
import gzip
from switch_reader import Calculation, demo
from states import PRIOR
import switches
import switch_audit
import switch_benchmark

HERE = Path(__file__).resolve().parent


def checks():
    for name, nums in {
        "وهّاب": (14, 19),
        "بهّاج": (11, 16),
        "حقّ": (108, 208),
        "متكبّر": (662, 664),
        "كلّ شيء": (361, 391),
    }.items():
        assert Calculation("value").read(name).finish() == nums[0]
        vals = switch_benchmark.row("", 1, 1, name, [nums[0]])[-1]
        assert (vals[0], vals[4]) == nums
    assert Calculation("value").read("كل شيء").cue("middle").finish() == 10
    assert Calculation("value").read("كل شيء").cue("vahids").finish() == 19
    assert Calculation("value").read("واحد").cue("without_number").finish() is None
    assert Calculation("value", "letters").read("المص", "المر").finish() == 361
    assert Calculation("value").read("المص", "المر").finish() == 432
    c = Calculation("affirmation").read("الا الله").cue("double_lam")
    assert c.finish() == 8 and Calculation("affirmation").read("الا الله").finish() == 7
    for bad in [
        lambda: c.read("ا"),
        lambda: c.finish(),
        lambda: Calculation("value").cue("double_lam"),
        lambda: Calculation("value").cue("large").cue("small"),
    ]:
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError("Invalid transition")
    assert switches.litany("كفي بالله ا وب و كفي بالله ج و د".split()) == [2, 1]
    assert switches.litany("كفي بالله ا".split()) == [0, 0]
    outside = switch_benchmark.OUTSIDE
    assert outside.search("بعدد واحد 19") and outside.search("عدد اسم بهّاج 11")
    for pre, post, expected in [(19, 19, 1), (18, 19, 0), (19, 18, 0)]:
        s = " ".join(
            ["و"] * (pre - 1) + ["رجع", "كل", "شيء", "واحد"] + ["و"] * (post - 1)
        )
        hits = list(switches.anchor_rows(s, s.split()))
        assert len(hits) == expected
        if hits:
            assert hits[0][2] == [19] and hits[0][5] == [1]


def unpack(p):
    buf = p.read_bytes()
    return json.loads(gzip.decompress(buf) if p.suffix == ".gz" else buf)


def main(folder, out):
    checks()
    demo()
    cache = out / "original.tsv"
    subprocess.run(
        [sys.executable, "-B", str(PRIOR / "stage.py"), str(folder), str(cache)],
        check=True,
    )
    switches.save(out, *switches.study(cache))
    a = switch_audit.verify(cache)
    a.update(switch_audit.external(folder))
    switches.write(out / "switch-audit.json", a)
    switch_benchmark.study(folder, out)
    files = sorted(out.glob("switch-*.json*"))
    assert len(files) == 5
    for path in files:
        assert unpack(path) == unpack(HERE / path.name), path.name
        print("Verified", path.name)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as name:
        main(Path(sys.argv[1]).resolve(), Path(name))
