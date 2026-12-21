"""Replay a chain of analyses in a disposable copy with byte checks."""

from pathlib import Path
from contextlib import contextmanager
from hashlib import sha256
import gzip
import json
import os
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

HERE = Path(__file__).resolve().parent


def unpack(p):
    data = p.read_bytes()
    return gzip.decompress(data) if p.suffix == ".gz" else data


def compare(path, allow_key_order=False):
    ref = HERE / path.name
    first, second = path.read_bytes(), ref.read_bytes()
    if first == second:
        return "bytes"
    if path.suffix == ".gz" and unpack(path) == unpack(ref):
        return "decompressed bytes"
    if allow_key_order:

        def ordered(p):
            return json.dumps(json.loads(unpack(p)), sort_keys=True, allow_nan=False)

        if ordered(path) == ordered(ref):
            return "JSON, sorted keys"
    raise ValueError(
        f"Output differs in {path.name}. Rebuilt SHA-256 {sha256(first).hexdigest()}"
    )


class Replay:
    def __init__(self, base):
        self.root = base
        self.lab = base / "research" / HERE.name
        self.checked = []
        shutil.copytree(
            HERE, self.lab, ignore=shutil.ignore_patterns("__pycache__", ".git", ".ruff_cache")
        )
        for sibling in HERE.parent.iterdir():
            if sibling.is_dir() and sibling != HERE:
                (self.lab.parent / sibling.name).symlink_to(sibling, target_is_directory=True)
        self.env = {k: v for k, v in os.environ.items() if k not in ("STUDY_ROOT", "PYTHONPATH")}
        self.env.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")

    def stage(self, script, *args, outputs=(), py=None, allow_key_order=False):
        if isinstance(outputs, str):
            outputs = outputs.split()
        if any(n != Path(n).name for n in outputs):
            raise ValueError("output names must be plain filenames")
        for n in outputs:
            (self.lab / n).unlink(missing_ok=True)
        start = perf_counter()
        subprocess.run(
            [str(py or sys.executable), "-B", script + ".py", *map(str, args)],
            cwd=self.lab,
            env=self.env,
            check=True,
        )
        for n in outputs:
            kind = compare(self.lab / n, allow_key_order)
            self.checked.append((n, kind))
            print(f"Matched {n} ({kind})", flush=True)
        print(f"Passed {script} in {perf_counter() - start:.2f} s", flush=True)

    def file(self, script, *args, name=None, **kw):
        n = name or script.replace("_", "-") + ".json"
        self.stage(script, *args, n, outputs=n, **kw)
        return self.lab / n


@contextmanager
def workspace():
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        raise ValueError("Run with Python assertions enabled")
    start = perf_counter()
    with TemporaryDirectory(prefix="reading-verify-") as scratch:
        replay = Replay(Path(scratch))
        yield replay
        print(f"Checked {len(replay.checked)} files in {perf_counter() - start:.2f} s")
