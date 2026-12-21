"""Replay the distance and world analyses with held ratings in a scratch copy."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

HERE = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_bytes())


def equal(got, expected, label):
    if got != expected:
        raise ValueError(f"{label}: {got!r} != {expected!r}")


def digest(path):
    h = sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def replay(root, paths):
    bundle = root / "bundle"
    bundle.mkdir()
    lab = bundle / HERE.name
    shutil.copytree(HERE, lab, ignore=shutil.ignore_patterns("__pycache__", ".git"))
    for sibling in HERE.parent.iterdir():
        if sibling.is_dir() and sibling != HERE:
            (bundle / sibling.name).symlink_to(sibling, target_is_directory=True)

    def run(script, *args):
        start = perf_counter()
        subprocess.run(
            [sys.executable, "-B", str(lab / f"{script}.py"), *map(str, args)],
            cwd=lab,
            check=True,
        )
        print(f"{script} passed in {perf_counter() - start:.2f}s", flush=True)

    def check(name, *args):
        reference = HERE / f"{name}.json"
        output = lab / reference.name
        output.unlink()
        run(name.replace("-", "_"), *args, output)
        if output.read_bytes() != reference.read_bytes():
            actual, expected = load(output), load(reference)
            differences = [
                k for k in actual.keys() | expected.keys() if actual.get(k) != expected.get(k)
            ]
            detail = ", ".join(sorted(differences)) or "serialization only"
            raise ValueError(f"{name} mismatch ({detail}), rebuilt SHA-256 {digest(output)}")
        print(f"byte match {reference.name} {digest(output)}", flush=True)

    local, ab, prayers = paths
    authored = lab / "distance-prose.tsv"
    joins = root / "joins"
    distance = root / "distance"
    world = root / "world"
    check("distance-model", local, ab, root / "training")
    check("distance-cases", local, authored)
    check("distance-joins", local, ab, joins)
    check("distance-windows", joins)
    check("distance-controls", joins)
    check("distance-old", local, ab, authored)
    check("distance-additions", local, ab, joins)
    check("distance-packet", local, distance)
    run(
        "distance_rates",
        "--check",
        distance,
        lab / "distance-packet.json",
        lab / "distance-ratings.json",
    )
    check("world-packet", local, world)
    run("world_rates", "--check", world, lab / "world-packet.json", lab / "world-ratings.json")
    check("world-test", local, ab, prayers)
    counts(lab, joins)


def counts(lab, joins):
    def record(name):
        return load(lab / f"{name}.json")

    index = load(joins / "meta.json")
    info = record("distance-joins")
    equal(len(index), info["records"], "index records")
    equal(sum(row[2] for row in index), info["words"], "indexed words")
    for name, expected in info["local"].items():
        equal(digest(joins / name), expected, name)
    plant = record("distance-cases")["rows"]
    joined = [row for row in index if row[0].isdigit()]
    equal(len(plant), len(joined), "indexed controls")
    controls = record("distance-controls")["rows"]
    old = record("distance-old")["rows"]
    key = lambda r: (r["id"], r["length"], r["change"])
    equal(Counter(map(key, plant)), Counter(map(key, controls)), "new control coordinates")
    equal(Counter(map(key, plant)), Counter(map(key, old)), "old control coordinates")

    packet = record("distance-packet")
    scores = record("distance-ratings")
    rows = scores["rows"]
    equal(len(rows), packet["n"], "distance packet rows")
    equal(len({r["digest"] for r in rows}), packet["distinct"], "distinct distance readings")
    equal(sum(p["n"] for p in packet["pages"]), packet["distinct"], "distance page rows")
    equal(Counter(r["kind"] for r in rows), packet["all"], "distance packet kinds")
    for row in rows:
        a, b = row["readings"]
        both = min(a["rating"], b["rating"]) >= 2
        equal(row["both"], both, row["uid"])
        equal(row["sustained"], both and a["bridges"] == b["bridges"] == "11", row["uid"])
    equal(sum(r["both"] for r in rows), scores["totals"]["both"], "distance paired ratings")
    equal(
        sum(r["sustained"] for r in rows),
        scores["totals"]["both_11"],
        "distance sustained ratings",
    )
    sheets = record("world-packet")["sheets"]
    worlds = record("world-ratings")
    for page, rows in worlds["readers"].items():
        equal(len(rows), sheets[page]["n"], page)
        equal(Counter(r["kind"] for r in rows), sheets[page]["kinds"], page)
    study = record("world-test")
    equal(sum(study["centers"]), study["order"]["short"]["observed"], "center join sum")
    for row in study["order"].values():
        if not (
            row["min"] <= row["observed"] <= row["max"]
            and 1 <= row["equal"] <= row["all"] - row["greater"]
        ):
            raise ValueError("inconsistent permutation ranks")
    print(
        f"Independent counts passed: {len(index)} indexed records, {info['words']} indexed words, "
        f"{len(plant)} controls, {packet['n']} distance rows, "
        f"{packet['distinct']} distinct distance readings, "
        f"{sum(p['n'] for p in sheets.values())} world readings.",
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("local", "ab", "prayers"):
        parser.add_argument(name, type=Path)
    options = parser.parse_args()
    paths = options.local.resolve(), options.ab.resolve(), options.prayers.resolve()
    started = perf_counter()
    for path in (
        *paths[:2],
        *(
            HERE / name
            for name in (
                "distance-prose.tsv",
                "distance-plan.md",
                "distance-score-plan.md",
                "distance-ratings.json",
                "world-ratings.json",
            )
        ),
    ):
        print(f"input {path.name} {digest(path)}", flush=True)
    with TemporaryDirectory(prefix="distance-verify-") as scratch:
        replay(Path(scratch), paths)
    print(f"verified in {perf_counter() - started:.2f}s")


if __name__ == "__main__":
    main()
