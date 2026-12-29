"""Recreate source selections, control tables and packet digests without any model calls."""

import argparse
import shutil
import subprocess
import sys
from filecmp import cmp
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SAVED = ROOT / "data"


def run(raw, destination):
    if not raw.is_dir() or not (raw / "forms.tsv").is_file():
        raise ValueError("Supply the prepared inventory directory")
    destination.mkdir(parents=True, exist_ok=False)
    out, private = destination / "data", destination / "packets"
    out.mkdir()
    private.mkdir()
    inputs = [
        p
        for p in SAVED.glob("*.csv")
        if p.name.endswith(("-proposals.csv", "-grades.csv", "-sessions.csv"))
        or p.name == "reviewer-notes.csv"
    ]
    for file in inputs:
        shutil.copyfile(file, out / file.name)

    def job(name, *args):
        print("Checking", name, flush=True)
        subprocess.run([sys.executable, "-B", str(ROOT / (name + ".py")), *args], check=True)

    job("sample_texts", raw, out, private)
    for group in ("A", "B"):
        job("edits", raw, out, private, group)
    job("persian_pairs", raw, out, private)
    job("persian_pairs", "report", out)
    job("fold_edit", raw, out, private)
    job("fold", raw, out, private)
    job("residue", raw, out, private)
    job("variants", raw, out)
    job("omissions", raw, out, private)
    job("choices", raw, out, private)
    job("birdsong", raw, out, private)
    job("fourth", raw, out, private)
    job("nineteen", raw, out)
    job("phase", raw, out)
    job("phrases", raw, out)
    job("address_grammar", raw, out)
    job("uncertainty", out)
    job("unit_read", raw, out, private)
    job("fragments", raw, out)
    job("long_pieces", raw, out, private)
    job("phase_read", raw, out, private)
    job("residue", "editor", raw, out)
    job("earlier", raw, out)
    job("edges", raw, out, private)
    job("patterns", raw, out)
    job("five_sample", raw, out, private)
    job("edits", raw, out, private, "F")
    job("lengths", raw, out)
    job("prefix", raw, out, private)
    job("rearranged", raw, out, private)
    job("rearranged", "choose", out)
    job("rearranged", "extend", raw, out, private)
    job("lengths", "select", out)
    job("lengths", "extend", raw, out, private)
    job("switch_read", "sample", raw, out)
    job("switch_fit", raw, out)
    job("switch_fit", raw, out, "five")
    job("switch_read", raw, out, private)
    job("columns", "search", raw, out)
    job("columns", "choose", out)
    job("columns", "extend", raw, out, private)
    job("conditional", raw, out)
    job("comparisons", out)
    job("specificity", out)
    job("extend", "choose", out)
    job("extend", raw, out, private)
    job("audit_positions", raw, out)
    job("address", raw, out)
    job("finalists", raw, out, private)
    job("seven", raw, out, private)
    job("next_persian", raw, out, private)
    job("anchored", raw, out, private)
    job("near", raw, out)
    job("witness", raw, out)
    job("meaning", raw, out, private)
    job("meaning", "report", out)
    job("placements", raw, out, private)
    job("placements", "report", out)
    job("jacob", raw, out, private)
    job("jacob", "report", out)
    job("neutral", out, private)
    job("neutral", "report", out)
    job("verify", raw, out, private)
    job("pair_audit", raw, "--data", out, "--export", out / "pair-audit.csv")
    job("distances", raw, out, out)
    expected = {p.name for p in SAVED.glob("*.csv")}
    actual = {p.name for p in out.glob("*.csv")}
    changed = {s for s in expected & actual if not cmp(SAVED / s, out / s, shallow=False)}
    bad = sorted(changed | (actual ^ expected))
    if bad:
        raise ValueError("Mismatch in " + ", ".join(bad))
    print("Verified", len(actual), "tables including", len(inputs), "observation tables")
    print("Local reading packets at", private)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("raw", type=Path)
    cli.add_argument("destination", type=Path)
    opts = cli.parse_args()
    run(opts.raw, opts.destination)
