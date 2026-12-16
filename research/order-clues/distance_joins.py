"""Local encodings and lookup for the preregistered 2..19 distances."""

from pathlib import Path
from hashlib import sha256
from itertools import groupby
import subprocess, sys
import numpy as np
from number_lookup import write
from read_screen import load
from read_streams import family
from distance_model import training, prior, HERE
from distance_cases import cases, digest
from stage import read
from circle_text import conjunctions
from stride_model import AR, FA

FILES = ("distance_model.py", "distance_cases.py", "distance_joins.cpp", "distance_joins.py")
SOURCE = "distance-prose.tsv"
D = 18


def checksum(path):
    h = sha256()
    with open(path, "rb") as f:
        for s in iter(lambda: f.read(2**20), b""):
            h.update(s)
    return h.hexdigest()


def docs(cache):
    for k, grp in groupby(read(cache), key=lambda x: x[0]):
        yield k, [sys.intern(w) for _, _, p in grp for w in conjunctions(p).split()]


def material(cache, manifest):
    for k, w in docs(cache):
        yield k, w
    for j, (q, w, u) in enumerate(cases(cache, HERE / SOURCE)):
        row = manifest["rows"][j]
        assert dict(q, host_sha256=digest(w), target_sha256=digest(u)) == row
        yield str(j), w


def prepare(paths, root):
    root = Path(root)
    root.mkdir(exist_ok=True, parents=True)
    model, score = training(paths)
    score["previous"] = prior(model, paths[0])
    assert score == load(HERE / "distance-model.json")
    model.write_binary(root / "joined.model")
    manifest = load(HERE / "distance-cases.json")
    for k, h in manifest["plans"].items():
        assert checksum(HERE / k) == h
    meta = []
    verify = []
    rows = 0
    with (root / "codes.bin").open("wb") as f, (root / "regions.bin").open("wb") as g:
        np.array([0], dtype=np.int32).tofile(f)
        for k, w in material(paths[0], manifest):
            n = len(w)
            meta.append([k, family(k), n, rows])
            np.array([n], dtype=np.int32).tofile(f)
            x = model.codes.matrix(w)
            x.tofile(f)
            np.asarray([(t in AR, t in FA) for t in w], dtype=np.int8).tofile(g)
            if n >= 21 and (len(meta) % 149 == 13 or k in ("0", "1", "5", "8", "9", "10", "479")):
                verify.append((rows, x[:500], n))
            rows += n
        f.seek(0)
        np.array([len(meta)], dtype=np.int32).tofile(f)
    assert len(meta) == 11658 + 651 + 480
    write(meta, root / "meta.json")
    runner = root / "distance_eval"
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-ffp-contract=off",
            "-Wall",
            "-Wextra",
            "-O3",
            str(HERE / "distance_joins.cpp"),
            "-o",
            runner,
        ],
        check=True,
    )
    subprocess.run(
        [runner, root / "joined.model", root / "codes.bin", root / "scores.bin"], check=True
    )
    a = np.memmap(root / "scores.bin", np.int32, mode="r", shape=(rows, D))
    # Check all 18 distances, thousands of true and unseen transitions, zero tails.
    total = 0
    tails = 0
    for r, x, n in verify:
        for d in range(2, 20):
            start = np.arange(len(x) - d)
            oracle = model.values(x, start, start + d)
            assert np.array_equal(a[r : r + len(start), d - 2], oracle)
            total += len(start)
            if len(x) == n:
                assert not np.any(a[r + len(start) : r + n, d - 2])
                tails += d
    info = dict(
        source={s: checksum(HERE / s) for s in FILES},
        words=rows,
        records=len(meta),
        checked=total,
        zero_tails=tails,
        local={s: checksum(root / s) for s in ("meta.json", "regions.bin", "scores.bin")},
    )
    write(info, root / "info.json")
    return info


def arrays(directory):
    root = Path(directory)
    info = load(root / "info.json")
    for k, v in info["source"].items():
        assert checksum(HERE / k) == v
    for k, v in info["local"].items():
        assert checksum(root / k) == v
    meta = load(root / "meta.json")
    scores = np.memmap(root / "scores.bin", np.int32, mode="r", shape=(info["words"], D))
    reg = np.memmap(root / "regions.bin", np.int8, mode="r", shape=(info["words"], 2))
    return info, meta, scores, reg


if __name__ == "__main__":
    write(prepare(sys.argv[1:3], sys.argv[3]), sys.argv[4])
