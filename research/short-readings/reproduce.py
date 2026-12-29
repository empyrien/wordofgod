"""Recompute the four screens and verify the sealed packets. Run from any directory."""

import argparse
import shutil
import subprocess
import sys
from filecmp import cmp
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def run(raw, quran, workspace, positions_only=False):
    if not raw.is_dir() or not quran.is_file():
        raise ValueError("Supply an indexed directory and quran.json")
    if workspace.exists():
        raise ValueError("Use a new output directory")
    out = workspace / "data"
    decks = workspace / "decks"
    out.mkdir(parents=True)
    decks.mkdir()
    for file in [*DATA.glob("*-sessions.csv"), *DATA.glob("*-grades.csv"), DATA / "morph-tags.csv"]:
        shutil.copyfile(file, out / file.name)

    def job(script, *args):
        print("Checking", script, flush=True)
        subprocess.run(
            [sys.executable, "-B", str(HERE / (script + ".py")), raw, out, *args], check=True
        )

    job("addresses", decks)
    job("packets", decks, quran)
    job("marks", decks)
    job("trails", decks)
    job("difference", decks)
    job("triggers")
    job("last")
    opts = ["--positions"] if positions_only else []
    job("verify", decks, "places", "marks", "trail", "gain", *opts)
    expected = {p.name for p in DATA.glob("*.csv")}
    if positions_only:
        expected.discard("outcomes.csv")
    actual = {p.name for p in out.glob("*.csv")}
    diff = sorted(
        {p for p in expected & actual if not cmp(out / p, DATA / p, shallow=False)}
        | expected.symmetric_difference(actual)
    )
    if diff:
        raise ValueError("Tables differ: " + ", ".join(diff))
    print("Reproduced", len(expected), "tables. Local reading forms:", decks)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("index", type=Path)
    cli.add_argument("quran", type=Path)
    cli.add_argument("workspace", type=Path)
    cli.add_argument(
        "--positions", action="store_true", help="check selections but omit the grade summary"
    )
    opts = cli.parse_args()
    run(opts.index, opts.quran, opts.workspace, opts.positions)
