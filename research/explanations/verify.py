"""Replay all computations and masking. Human or model judgments remain inputs."""

from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys
from collections import Counter

from collect import HERE, c
import source
import mask
import blind
import targets
import display
from render import read_spans


def same(folder, names):
    for name in names.split():
        assert (folder / name).read_bytes() == (HERE / name).read_bytes(), name


def verify(base, school, history):
    assert __debug__
    with TemporaryDirectory() as tmp:
        home = Path(tmp)
        mask.build(base, home / "first")
        source.main(base, home)
        same(home, "markers.csv pairs.csv opportunities.csv squares.csv source.json")
        assert [(r["label"], r["row"]) for r in c.read(home / "first/key.csv")] == [
            (r["label"], r["row"]) for r in c.read(HERE / "readers.csv")
        ]
        subprocess.run(
            [
                sys.executable,
                "-B",
                str(HERE / "square_b.py"),
                str(base),
                str(HERE),
                str(home / "square_b.json"),
            ],
            check=True,
        )
        same(home, "square_b.json")
        data = json.loads((home / "square_b.json").read_text())[
            "post_hoc_sensitivity_include_definite_forms_with_clitics"
        ]["all_screened"]["counts"]
        allrows = c.read(home / "opportunities.csv")
        assert data["arithmetic_choices_after_distinctness"] == sum(
            int(r["possible"]) for r in allrows
        )
        assert (
            data["choices_both_attested"]
            == sum(int(r["attested"]) for r in allrows)
            == 1
        )
        targets.main(base, school, history, home, home)
        same(
            home,
            "cohorts.csv contacts.csv nearest.csv differences.csv selected.csv intervals.csv edges.csv totals.json",
        )
        blind.make(base, home, home)
        same(home, "context-key.csv stream-key.csv")
        display.main(base, home)
        same(home, "display-key.csv")
        for name, column in [
            ("context", "label"),
            ("stream", "label"),
            ("display", "second"),
        ]:
            keys = c.read(home / (name + "-key.csv"))
            ratings = c.read(HERE / (name + "-readings.csv"))
            assert Counter(r[column] for r in keys) == Counter(
                r["label"] for r in ratings
            )
        streams = {r["label"]: r for r in c.read(home / "stream-key.csv")}
        pins = {r["pin"] for r in streams.values()}
        passages = {
            k: c.inv.paragraphs(raw)
            for k, _, raw in c.inv.records(base, "BH")
            if k in pins
        }
        for r in c.read(home / "display-key.csv"):
            item = streams[r["first"]]
            spans = read_spans(passages[item["pin"]], item["spans"].split())
            assert r["rendered"] == " ".join(
                w for _, words, a, b in spans for w in words[a:b]
            )
            n = r["first"].split("-")[0]
            assert (
                c.inv.normalize(r["rendered"])
                == (home / (n + ".txt")).read_text().strip().split("  ", 1)[1]
            )
        print(
            "Source rules and ratings, alternative counts, target contacts, all score tables and masked coordinates reproduced."
        )


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
