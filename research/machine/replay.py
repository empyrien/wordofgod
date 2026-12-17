"""Rebuild the experiment, reusing the locked, independent reader annotations."""

import sys
import json
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from states import (
    HERE,
    PRIOR,
    records,
    KEY,
    follow,
    panel,
    write,
    numbers,
    cues,
    index,
    land,
)
from test_machine import go
from grade import compare, marks
from state_checks import run as audit


def restore(root, tag, prefix):
    labels = json.loads((HERE / f"{tag}-labels.json").read_text())
    data = json.loads((HERE / f"{tag}-marks.json").read_text())
    for i, z in enumerate(labels):
        for j, a in enumerate("ab"):
            with (root / f"{prefix}{a}{i}.tsv").open("w") as f:
                for uid, (k, role) in z["codes"].items():
                    assert data[k][role]["id"] == uid
                    print(uid, *data[k][role]["votes"][j], file=f, sep="\t")


def check(folder, original):
    info = json.loads(gzip.decompress((folder / "locations.json.gz").read_bytes()))
    text = records(original)
    assert set(text) == set(info["positions"])
    assert follow(["ا", "ا", "ي", "قك", "ر", "ك"]) == [4, 6]
    assert follow(["ايقكر", "ل", "كر"]) == [1, 3]
    assert follow(["ااايقكر", "كر", "ل", "م", "ههه", "ن", "س", "ع", "ح", "طص"]) == [
        1,
        2,
        3,
        4,
        6,
        7,
        8,
        9,
        10,
    ]
    assert len(set(panel())) == 399
    assert follow(list(KEY) * 2) == list(range(1, 19))
    for k, (n, path) in info["positions"].items():
        w = text[k]
        assert n == len(w)
        start = 0
        for row, end in zip(KEY * 2, path):
            assert set(row) <= set("".join(w[start:end]))
            assert not set(row) <= set("".join(w[start : end - 1]))
            start = end
        if len(path) < 18:
            assert not set(KEY[len(path) % 9]) <= set("".join(w[start:]))
    for k in ("BH01037", "BH01387", "BH00959"):
        ix = index(text[k])
        for row in panel():
            assert follow(text[k], row) == land(ix, row)
    print("All positions and stops independently verified.")


def replay(source):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        original = root / "original.tsv"
        other = root / "commentary.tsv"
        if (source / "original.tsv").exists():
            original = source / "original.tsv"
            other = source / "commentary.tsv"
        else:
            for job, target in (("stage", original), ("commentary", other)):
                run(
                    [
                        sys.executable,
                        "-B",
                        str(PRIOR / f"{job}.py"),
                        str(source),
                        str(target),
                    ],
                    check=True,
                )
        write(root / "grammar.json", dict(grammar=numbers(), hits=cues(original)))
        go(original, other, root, root)
        restore(root, "blind", "m")
        compare(original, root, root)
        restore(root, "join", "j")
        marks(root, root, "join", "j")
        audit(original, other, root)
        check(root, original)
        files = list(root.glob("*.json")) + [root / "locations.json.gz"]
        assert len(files) == 9
        for f in files:

            def value(p):
                contents = p.read_bytes()
                return json.loads(
                    gzip.decompress(contents) if p.suffix == ".gz" else contents
                )

            assert value(f) == value(HERE / f.name), f.name
        print(
            len(files),
            "data files matched. Source image readings and judgments remain manual evidence.",
        )


if __name__ == "__main__":
    replay(Path(sys.argv[1]).resolve())
