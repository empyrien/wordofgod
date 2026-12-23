"""Replay the frozen study, assessments, and descriptive follow-up.

Pass the pinned collection folder, then a new scratch directory. No network,
API keys, model call or manuscript scans are needed. This verifies what the
readers were shown and how their saved answers were used. New readers could
disagree even if every file here is identical.
"""
import argparse
import filecmp
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def check_tree(actual, expected):
    def files(base):
        return {p.relative_to(base) for p in base.rglob("*") if p.is_file()}
    a, b = files(actual), files(expected)
    if a != b:
        raise SystemExit("Different output list: " + ", ".join(map(str, sorted(a ^ b))))
    for name in sorted(a):
        if not filecmp.cmp(actual / name, expected / name, shallow=False):
            raise SystemExit(f"Different result: {name}")
    print(f"Verified {len(a)} files in {expected.name}")


def call(name, *args, output=None):
    script = HERE / (name + ".py")
    argv = [sys.executable, "-B", script, *args]
    if output is None:
        subprocess.run(argv, check=True)
    else:
        with output.open("xb") as f:
            subprocess.run(argv, stdout=f, check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection", type=Path)
    p.add_argument("scratch", type=Path, help="new local folder")
    p.add_argument("--existing", type=Path, help="reuse a study.py run in scratch space, adding the reading replay")
    p.add_argument("--inba29", type=Path, help="optional textutil export of INBA 29 from names-photographs")
    args = p.parse_args()
    area = args.scratch
    area.mkdir(parents=True, exist_ok=False)
    out, checked, extra, located = (area / x for x in ("run", "checks", "followup", "positions"))
    call("check", "--out", area / "synthetic")
    call("two_paths")
    call("check_alternatives")
    if args.existing:
        out = args.existing
    else:
        call("study", "run", "--collection", args.collection, "--out", out, "--until", "tests")
    call("two_paths", "--out", out)
    call("verify", args.collection, out, checked)
    call("comparison", args.collection, out, output=checked / "comparison.json")
    call("lexical_only", out, checked / "lexical.json")
    check_tree(checked, HERE / "review")
    call("export", out)
    call("followup", out, checked, extra)
    available = area / "offered"
    call("availability", out, extra, available)
    if (available / "availability.json").read_bytes() != (HERE / "readings/availability.json").read_bytes():
        raise SystemExit("Different availability")
    if not (HERE / "readings/followup/missing.json").exists():
        call("assess", available)
    call("printed", out, checked, located, "--followup", extra, "--assessment", available)
    call("rivals", out, "--followup", extra, "--assessment", available, output=located / "rivals.json")
    call("results", out, extra, available, located)
    call("reading_counts", located)
    check_tree(located, HERE / "positions")
    call("shared_grammar", out, checked, area / "grammar")
    call("grammar_tables", area / "grammar", area / "compact")
    check_tree(area / "compact", HERE / "shared-grammar")
    more = ["--inba29", args.inba29] if args.inba29 else []
    call("spelling", args.collection, area / "spelling", *more)
    for name in ["frames.csv", "units.csv"] + (["inba29.csv"] if more else []):
        if not filecmp.cmp(area / "spelling" / name, HERE / "spelling" / name, shallow=False):
            raise SystemExit(f"Different frame counts: {name}")
    if not more:
        print("Optional INBA 29 transcription check omitted.")
    print("Visual readings of photographs require a separate review.")
    print("Reproduction complete. Missing assessments stay missing.")


if __name__ == "__main__":
    main()
