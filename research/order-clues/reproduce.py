"""Rebuild all measurements from the pinned PI collection in an empty temporary folder."""

import argparse
import os
from pathlib import Path
from subprocess import DEVNULL, run
from tempfile import TemporaryDirectory
import sys
from hashlib import sha256

HERE = Path(__file__).resolve().parent


def workflow(folder):
    return [
        ("stage", folder, "original.tsv"),
        ("commentary", folder, "commentary.tsv"),
        ("positions", "original.tsv", "positions.json"),
        ("transfer", "original.tsv", "transfer.json"),
        ("extended", "original.tsv", "extended.json"),
        ("after", "original.tsv", "after.json"),
        ("gloss", "original.tsv", "gloss.json"),
        ("shapes", "original.tsv", "masked.json"),
        ("shapes", "commentary.tsv", "ab-shapes.json"),
        ("score", folder, "masked.json", "original.tsv", "scores.json"),
        ("score", folder, "ab-shapes.json", "commentary.tsv", "ab-scores.json"),
        ("gaps", "original.tsv", "masked.json", "gaps.json"),
        ("testimony", "original.tsv", "commentary.tsv", "testimony.json"),
        ("promote", "original.tsv", "promote.json"),
        ("center", "original.tsv", "commentary.tsv", "center.json"),
        ("signals", "original.tsv", "commentary.tsv", "signals.json"),
        ("ordinal", "original.tsv", "commentary.tsv", "ordinal.json"),
        ("gate", "original.tsv", "gate.json"),
        ("controls", folder, "original.tsv", "commentary.tsv", "controls.json"),
        ("choice", "call", "original.tsv", "choices.json"),
        ("choice", "score", "original.tsv", "choices.json", "choice-scores.json"),
        ("parallel", folder, "original.tsv", "commentary.tsv", "parallel.json"),
        ("frames", "original.tsv", "frames.json"),
        ("exchange", "original.tsv", "commentary.tsv", "exchange.json"),
        ("twins", "call", "original.tsv", "unopened.tmp"),
        ("seal", "unopened.tmp", "twin-calls.json"),
        ("twins", "score", "original.tsv", "unopened.tmp", "twin-scores.json"),
        ("twin_contexts", "original.tsv", "twin-contexts.json"),
        ("cadence", "call", "original.tsv", "cadence.tmp", "cadence-calls.json"),
        ("cadence", "score", "original.tsv", "cadence.tmp", "cadence-scores.json"),
        (
            "other_endings",
            "call",
            "original.tsv",
            "commentary.tsv",
            "unopened.tmp",
            "other-calls.json",
        ),
        (
            "other_endings",
            "score",
            "original.tsv",
            "commentary.tsv",
            "other-calls.json",
            "other-scores.json",
        ),
        ("dependence", "original.tsv", "other-scores.json", "dependence.json"),
    ]


FROZEN = {
    "cadence-calls.json": "dfe46d44fbeeb87061b81bc185bfce297edbf1cee21df9dbabc9732c1066fdb9",
    "other-calls.json": "d80a32c6436146bef458f079a9e5063975dafe45b9531fe2128fe6f0a5633457",
    "twin-calls.json": "85b303bd7e5bce8b47aa5c0082d27c8d58469ef86395d39b573fb7c3ad7b3bd0",
    "masked.json": "ea4f7ee9f81d96efd565aba7417c92e6303048a9cf3e6c2fb6defc19ed03670b",
    "choices.json": "c684211b19a817a806e63331b203efb1c0fae49253687cfba4a86deb56d8f45b",
}


def rebuild(folder, out, verify, verbose):
    mismatches = []
    n = 0
    for name, *args in workflow(folder):
        dest = out / args[-1]
        print("Generating", dest.name, flush=True)
        run(
            [sys.executable, "-B", str(HERE / (name + ".py")), *args],
            cwd=out,
            check=True,
            env={**os.environ, "PYTHONUTF8": "1"},
            stdout=None if verbose else DEVNULL,
        )
        if dest.suffix != ".json":
            continue
        n += 1
        b = dest.read_bytes()
        if dest.name in FROZEN and sha256(b).hexdigest() != FROZEN[dest.name]:
            raise RuntimeError("Changed forecasts: " + dest.name)
        if verify and (HERE / dest.name).read_bytes() != b:
            mismatches.append(dest.name)
    if mismatches:
        raise SystemExit("Different results: " + ", ".join(mismatches))
    print(f"{n} files " + ("verified byte-for-byte" if verify else "created"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument(
        "--keep",
        type=Path,
        help="Use a new private output directory outside the checkout, retaining local text caches.",
    )
    parser.add_argument(
        "--generate",
        action="store_true",
        help="Skip comparisons with derived results. All five frozen files must still match.",
    )
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    if args.keep:
        out = args.keep.resolve()
        if HERE.parents[1] in out.parents:
            parser.error("Keep the caches outside the checkout.")
        out.mkdir(mode=0o700)
        rebuild(args.collection.resolve(), out, not args.generate, args.verbose)
    else:
        with TemporaryDirectory(prefix="order-clues-") as tmp:
            rebuild(args.collection.resolve(), Path(tmp), not args.generate, args.verbose)
