"""Rebuild in an isolated directory. Default compares all generated files."""

import argparse
import gzip
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import monotonic

HERE = Path(__file__).resolve().parent
DEPENDENCIES = ("partial-inventory", "order-clues", "alignments", "calendar-turn", "text-families")
MANIFESTS = {"earlier.json", "newer.json", "school-sources.json"}
FILES = ("collection", "prayers", "quran", "history", "volumes", "updated", "typed", "school")


def steps(o):
    pi = [o.collection]
    sample = pi + [o.prayers]
    with_quran = sample + [o.quran]
    early = with_quran + [o.history]
    all_inputs = early + [o.volumes]
    whole = early + [o.school, o.volumes]
    extra = whole + [o.typed, o.updated]
    # One chain per line. Items inside a chain read previous output files.
    return [
        [("balance260", extra), ("scramble", pi)],
        [("tears", extra), ("phrases", pi), ("ranges", pi)],
        [("mirror222", whole)],
        [("phrasing", pi + [o.volumes])],
        [("hands", whole)],
        [("staff", whole + [o.typed])],
        [("ninth", extra)],
        [("triangle", whole + [o.typed])],
        [("pure", pi + [o.typed])],
        [("nine", whole)],
        [("direct", whole)],
        [("pronoun", whole)],
        [("projection", whole)],
        [("ladder", whole)],
        [("hidden", whole)],
        [("family_search", pi)],
        [("life_terms", pi + [o.volumes, o.typed])],
        [("tens", whole)],
        [("anylist", early + [o.school])],
        [("comparison", with_quran), ("closure", with_quran)],
        [("quotes", with_quran), ("origin", sample)],
        [("strict", sample), ("joining", sample)],
        [("crossed", all_inputs)],
        [("blocks", all_inputs)],
        [("complete", all_inputs)],
        [("connector", early)],
        [("syntax", early)],
        [("voice", early)],
        [("historical", [o.history, o.quran])],
        [("school", [o.school])],
        [("variants", pi + [o.volumes])],
        [("echo", sample)],
        [("acts", with_quran)],
        [("chain", sample)],
        [("amounts", sample)],
        [("directions", pi)],
        [("forecast", pi + [o.volumes])],
        [("copies", pi + [o.typed])],
        [("geometry", [])],
        [("factors", [])],
    ]


def run(where, chain):
    for module, args in chain:
        begin = monotonic()
        cmd = [sys.executable, "-B", module + ".py", *args]
        p = subprocess.run(cmd, cwd=where, text=True, capture_output=True)
        if p.returncode:
            raise RuntimeError(f"{module} failed\n{p.stderr}\n{p.stdout}")
        print(f"{module:<14} {monotonic() - begin:6.1f}s", flush=True)


def products(directory):
    return {x.name for x in directory.iterdir() if x.suffix in (".csv", ".json", ".gz")} - MANIFESTS


def bytes_for_test(path):
    return gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()


def replay(o):
    with tempfile.TemporaryDirectory(prefix="points-replay-") as folder:
        root = Path(folder)
        for name in DEPENDENCIES:
            (root / name).symlink_to(HERE.parent / name, target_is_directory=True)
        dest = root / HERE.name
        dest.mkdir()
        for f in HERE.iterdir():
            if f.suffix in (".py", ".cpp") or f.name in MANIFESTS:
                shutil.copyfile(f, dest / f.name)
        # Changed IDs are inputs to the expanded panels.
        run(dest, [("newer", [o.collection, o.updated])])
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
