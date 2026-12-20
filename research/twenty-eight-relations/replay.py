"""Rebuild in an isolated directory. Default compares all generated files."""

import argparse
import gzip
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import monotonic

HERE = Path(__file__).resolve().parent
DEPENDENCIES = ("partial-inventory", "order-clues", "alignments", "calendar-turn", "text-families")
DEPENDENCIES += (
    "order",
    "points-and-direction",
    "names-modes-rhyme",
    "two-names",
    "forty-two-verses",
    "day-register",
)
FILES = ("collection", "prayers", "quran", "history", "volumes", "typed", "school", "john")


def steps(o):
    pi, school = [o.collection], [o.school]
    full = [o.collection, o.prayers, o.quran, o.history, o.school, o.volumes]
    typed = full + [o.typed]
    local = [o.collection, o.school, o.volumes]
    # Each list runs in order. Independent lists can run concurrently.
    return [
        [
            ("into_tens", full),
            ("second_rank", full),
            ("pen", pi + [o.quran]),
            ("pen_transfer", full),
            ("pen_clauses", full),
            ("pen_slots", []),
            ("pen_odds", pi + [o.prayers, o.history]),
            ("catalogue", [o.prayers]),
            ("catalogue_search", full),
        ],
        [
            ("rectangle", school),
            ("tables", school),
            ("orientation", pi),
            ("orders", typed),
            ("read", pi),
            ("language", pi),
            ("reference", pi),
            ("intact_units", pi),
            ("word_control", pi),
            ("dates", full),
        ],
        [("five_verses", local), ("last_two", local), ("dominion", full)],
        [("light", full), ("response", full)],
        [("command", full), ("command_check", pi), ("temple_command", pi)],
        [("kun", full), ("dal", full)],
        [("gates", pi), ("yearlabels", pi)],
        [("square", pi + school + [o.prayers])],
        [("corners", pi + school + [o.prayers])],
        [("addresses", pi), ("years", [])],
        [("fifteen", pi), ("dust", pi)],
        [
            ("colours", pi + school),
            ("gems", pi + [o.prayers] + school),
            ("links", pi + school + [o.prayers]),
        ],
        [("crown_test", full + [o.john])],
        [("words", typed)],
        [("opponents", full), ("opponent_slots", pi)],
        [("luminaries", typed)],
        [("stable", pi)],
        [("return_dates", pi + [o.volumes]), ("date_boundaries", pi + [o.volumes])],
        [("seams", pi)],
        [("shared_lines", typed)],
        [("neighbours", typed)],
        *[
            [(s, full)]
            for s in (
                "names",
                "mirrors",
                "two_symbols",
                "offices",
                "people",
                "one_temple",
                "last_name",
                "seen",
                "worlds",
                "lines",
                "metals",
                "diadem",
                "river_sources",
                "temples",
                "waw",
            )
        ],
        *[[(s, local)] for s in ("point_name", "upright")],
        *[[(s, pi)] for s in ("two_one_two", "figures", "daygate", "fourverbs")],
    ]


def run(where, chain):
    for module, args in chain:
        begin = monotonic()
        cmd = [sys.executable, "-B", module + ".py", *args]
        env = dict(os.environ, PYTHONPATH=str(where.parent / "points-and-direction"))
        p = subprocess.run(cmd, cwd=where, env=env, text=True, capture_output=True)
        if p.returncode:
            raise RuntimeError(f"{module} failed\n{p.stderr}\n{p.stdout}")
        print(f"{module:<14} {monotonic() - begin:6.1f}s", flush=True)


def products(directory):
    return {x.name for x in directory.iterdir() if x.suffix in (".csv", ".json", ".gz")}


def bytes_for_test(path):
    return gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()


def replay(o):
    with tempfile.TemporaryDirectory(prefix="relations-replay-") as folder:
        root = Path(folder)
        for name in DEPENDENCIES:
            (root / name).symlink_to(HERE.parent / name, target_is_directory=True)
        dest = root / HERE.name
        dest.mkdir()
        for f in HERE.iterdir():
            if f.suffix == ".py":
                shutil.copyfile(f, dest / f.name)
        with ThreadPoolExecutor(max_workers=o.jobs) as pool:
            jobs = [pool.submit(run, dest, seq) for seq in steps(o)]
            for job in as_completed(jobs):
                job.result()
        if (dest / "audit.py").exists():
            run(dest, [("audit", [])])
        outputs = products(dest)
        missing = products(HERE) - outputs
        if missing:
            raise RuntimeError(f"No generator for {sorted(missing)}")
        changed = []
        for f in sorted(outputs):
            current = HERE / f
            if not current.is_file() or bytes_for_test(dest / f) != bytes_for_test(current):
                changed.append(f)
                if o.write:
                    shutil.copyfile(dest / f, current)
        if changed and not o.write:
            raise RuntimeError(f"Results differ in {changed}")
        print(f"Verified {len(outputs)} outputs. Wrote {len(changed)} changed files.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python without -O so that all source checks run")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in FILES:
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--write", action="store_true", help="update generated tables after success")
    parser.add_argument("--jobs", type=int, default=2)
    opts = parser.parse_args()
    for name in FILES:
        setattr(opts, name, getattr(opts, name).resolve(strict=True))
    replay(opts)
