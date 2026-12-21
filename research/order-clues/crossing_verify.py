"""Replay all machine steps, comparing derived files with tracked results."""

import gzip
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def replay(original, other, dest):
    def run(script, *args):
        subprocess.run(
            [sys.executable, "-B", str(HERE / script), *args],
            check=True,
            env=dict(os.environ, OPENBLAS_NUM_THREADS="1"),
        )

    for mode in ("select", "keys"):
        run("crossing.py", mode, original, other, dest)
    run("crossing_read.py", original, other, dest / "primary", dest)
    run("crossing_full.py", original, dest / "extra", dest)
    run("crossing_sermon.py", original, other, dest)
    run("crossing_audit.py", original, dest)
    high = dest / "high-hamza"
    for mode in ("select", "keys", "read"):
        run("crossing_high.py", mode, original, other, high, dest / "high")
    for folder in (HERE, HERE / "high-hamza"):
        for f in sorted(folder.glob("crossing-*.json*")):
            if "votes" in f.name or f.name == "crossing-sources.json":
                continue
            rebuilt = dest / f.relative_to(HERE)

            def data(p):
                raw = p.read_bytes()
                return gzip.decompress(raw) if p.suffix == ".gz" else raw

            assert data(f) == data(rebuilt), f.name
            print("matched", f.relative_to(HERE), flush=True)
    run("crossing_grade.py", HERE)
    run("crossing_full.py", "grade", HERE)
    run("crossing_grade.py", HERE / "high-hamza")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        replay(*sys.argv[1:], Path(folder))
