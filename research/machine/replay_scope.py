"""Rebuild the number-phrase study and compare all four data files."""

from pathlib import Path
import gzip
import json
import sys
import tempfile
import subprocess
import scope
import scope_checks
import fifth
from states import PRIOR


def tests():
    for s, expression, n, b in [
        ("عدد الميم والحاء تشهدون", "مح", 48, 3),
        ("عدد التاء و الفاء و للاباء", "تف", 480, 4),
        ("عدد اسم الحق في", "حق", 108, 3),
        ("عدد السين في ذلك", "س", 60, 2),
        ("عدد الاله في السطر", "اله", 36, 2),
        ("عدد الهو و هو", "هو", 11, 2),
        ("عدد ها و دال", "هد", 9, 4),
        ("عدد كل شيء", "كلشيء", 361, 3),
        ("عدد الالف", "ا", 1, 2),
        ("عدد الواو و الهاء المستقرة", "وه", 11, 4),
    ]:
        r = scope.operand(s.split(), 0)
        assert (r["operand"], r["modes"]["scope"], r["end"]) == (expression, n, b)
    assert scope.vicinity(["عدد", "هو", "|", "11"], 2, 1) == []
    assert scope.findnum(["احد", "عشر"], [0, 1], "spelled") == [[1, 11, "احد عشر"]]
    assert scope_checks.revise("عدد حرف مباركهٴ هاء".split(), 0)["operand"] == "ه"
    assert scope_checks.revise("عدد اسمنا البهاج".split(), 0)["operand"] == "بهاج"
    assert scope_checks.revise("عدد حرف كلمة هاء".split(), 0) is None
    assert (
        list(scope_checks.cues("اسم مستغيث مع الالف و اللام".split()))[0][-1]
        == "مستغيث"
    )


def data(p):
    buf = p.read_bytes()
    return json.loads(gzip.decompress(buf) if p.suffix == ".gz" else buf)


def main(collection, work):
    tests()
    path = work / "all.tsv"
    subprocess.run(
        [sys.executable, "-B", str(PRIOR / "stage.py"), str(collection), str(path)],
        check=True,
    )
    scope.save(collection, work)
    for name in ("scope-results.json", "scope-positions.json.gz"):
        assert data(work / name) == data(scope.HERE / name)
    scope_checks.run(collection, work)
    assert data(work / "scope-checks.json") == data(scope.HERE / "scope-checks.json")
    fifth.run(collection, path, work)
    f = data(work / "fifth.json")
    assert f == data(scope.HERE / "fifth.json")
    assert (
        f["locations"] == f["pi_locations"] == [[5, 5, 11, -1]]
        and not f["names_locations"]
    )
    assert f["name_disagreements"] == [5]
    assert sum(f["shares"]) == 2520 and [60 * i for i in range(9, 2, -1)] == f["shares"]
    assert (f["first"], f["last"]) == ([5], [5])
    assert [5 * n for n in f["base"][4:]][::-1] == f["shares"]
    assert [i * 12 for i in range(3, 10)] == f["base"][4:]
    print(
        "Verified the source digest, arithmetic, boundaries and all four result files."
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        main(Path(sys.argv[1]).resolve(), Path(tmp))
