"""Recompute tables from pinned inputs in an empty folder. See reproduction.md."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

HERE = Path(__file__).resolve().parent
INPUT = "prose-ids.txt"


def run(args):
    collection = args.collection.resolve(strict=True)
    volumes = args.volumes.resolve(strict=True)
    school = args.school.resolve(strict=True)
    history = args.history.resolve(strict=True)
    update = args.updated.resolve(strict=True)
    basics = (collection, update)
    local = (*basics, volumes)
    all_sources = (*local, school, history)
    with_transcriptions = (*all_sources, args.typed.resolve(strict=True))
    steps = [
        ("checks", ()),
        ("checks_more", ()),
        ("checks_final", ()),
        ("freeze", local),
        ("score", local),
    ]
    for script in ("hearing", "parallel", "five", "four_places"):
        steps += [(script, basics), (script, (*basics, "--reveal"))]
    steps.extend(
        [
            ("attestation", all_sources),
            ("rain", with_transcriptions),
            ("rain", (*with_transcriptions, "--reveal")),
            ("rain_null", basics),
            ("collation", local),
            ("followup", ()),
        ]
    )
    for script, sources in (
        ("lights", local),
        ("witness", basics),
        ("sixty", basics),
        ("named", with_transcriptions),
        ("praise", local),
        ("dots", local),
        ("horizon", local),
        ("face", local),
        ("thousand", with_transcriptions),
        ("other_horizons", with_transcriptions),
        ("upon", with_transcriptions),
    ):
        steps.extend([(script, sources), (script, (*sources, "--reveal"))])
    expected = {
        p.name
        for p in HERE.iterdir()
        if p.suffix in (".json", ".csv", ".gz") and p.name != INPUT
    }
    start = monotonic()
    with TemporaryDirectory(prefix="four-hundred-") as temp:
        work = Path(temp) / HERE.name
        work.mkdir()
        for dep in (
            "sea-and-pearls",
            "calendar-turn",
            "points-and-direction",
            "partial-inventory",
            "alignments",
            "blind",
            "text-families",
            "order-clues",
        ):
            (work.parent / dep).symlink_to(HERE.parent / dep, target_is_directory=True)
        for p in (*HERE.glob("*.py"), HERE / INPUT):
            shutil.copyfile(p, work / p.name)
        for name, sources in steps:
            started = monotonic()
            cmd = [sys.executable, "-E", "-B", name + ".py", *map(str, sources)]
            print("Running", name, flush=True)
            result = subprocess.run(
                cmd, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
            )
            if result.returncode:
                print(result.stdout.decode(errors="replace"))
                result.check_returncode()
            print(f"  {monotonic() - started:.1f} s", flush=True)
        produced = {
            p.name
            for p in work.iterdir()
            if p.suffix in (".json", ".csv", ".gz") and p.name != INPUT
        }
        if extra := produced - expected:
            raise ValueError(f"Unexpected outputs {sorted(extra)}")
        if missing := expected - produced:
            raise ValueError(f"Missing {sorted(missing)}")
        diffs = [
            name
            for name in sorted(expected)
            if (work / name).read_bytes() != (HERE / name).read_bytes()
        ]
        if diffs:
            raise ValueError(f"Different contents {diffs}")
        print(
            f"Rebuilt {len(expected)} identical files in {monotonic() - start:.1f} s",
            flush=True,
        )
        if (work / "audit.py").exists():
            subprocess.run(
                [sys.executable, "-E", "-B", "audit.py"], cwd=work, check=True
            )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser()
    for name in ("volumes", "collection", "school", "history", "updated", "typed"):
        parser.add_argument("--" + name, type=Path, required=True)
    run(parser.parse_args())
