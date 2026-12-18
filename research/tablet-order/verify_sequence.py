"""Repeat the book and section tests, regenerating the masked sheets before counting stored votes."""

from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import subprocess
from hashlib import sha256
from materials import HERE, load
from grade import write_result, validate, pages

RESULTS = HERE / "sequence"


def read_again(work, groups, stem):
    target = stem + ".json"
    votes = load(RESULTS / target)["items"]
    names = []
    for i in [0, 1]:
        name = f"{stem}-{i}.tsv"
        names.append(name)
        (work / name).write_text(
            "".join(
                key + "\t" + "\t".join(map(str, d["judgments"][i])) + "\n"
                for key, d in votes.items()
            )
        )
    write_result(work, groups, names, work / target)
    validate(work / target)


def rerun(src, catalog, ab, brl):
    with TemporaryDirectory() as temp:
        work = Path(temp)

        def run(tool, *args):
            print("Rebuilding", tool, flush=True)
            subprocess.run(
                [sys.executable, "-B", HERE / ("sequence_" + tool + ".py"), *args],
                cwd=work,
                check=True,
            )

        run("books", src, catalog)
        run("direction", src, catalog, work)
        run("transfer", src, catalog)
        run("mentions", src, ab)
        run("sections", src, ab, brl, work)
        run("reuse", src, brl)
        run("endings", src, ab, brl, work)
        groups = ["sections", "chains"]
        pages(work, groups, "blind")
        for k, want in enumerate(
            [
                "ba6546eacd3b746525f8e15dd3a3fdd018c90020de58b5e0ec8c9d50372770fa",
                "b27f387c078a328c364c657ad03161592c401331ae8d59c3fb7bda788f249525",
            ],
            1,
        ):
            assert sha256((work / f"blind{k}.tsv").read_bytes()).hexdigest() == want
        read_again(work, groups, "sequence-readings")
        read_again(work, ["endings"], "sequence-ending-readings")
        run("endings")
        run("continuation", src, brl, work)
        read_again(work, ["continuation"], "sequence-continuation-readings")
        expected = {p.name for p in RESULTS.glob("sequence-*.json*")}
        actual = {p.name for p in work.glob("sequence-*.json*")}
        assert expected == actual, (expected - actual, actual - expected)
        wrong = [f for f in sorted(actual) if load(RESULTS / f) != load(work / f)]
        print(len(expected), "outputs checked, discrepancies", wrong)
        if wrong:
            raise ValueError(wrong)


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(
            "Expected original.tsv PI-directory related.tsv tablets-bahaullah.xhtml"
        )
    rerun(*(Path(p).resolve() for p in sys.argv[1:]))
