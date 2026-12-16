"""Prepare all starts, evaluate every path locally, then validate the compiled loop."""

from pathlib import Path
from hashlib import sha256
import subprocess, sys, json
import numpy as np
from stride_model import (
    HERE,
    NROUTES,
    DRIFT,
    ROUTES,
    MIN,
    Model,
    study,
    pos,
    passes,
    source_language,
)
from read_streams import family, write

MODELFILES = ("stride_model.py", "stride_engine.py", "stride_routes.cpp")
PROBES = 4


def metadata(meta):
    return [(k, family(k), n) for k, n in meta]


def calculate(root, model, entries):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    meta = []
    checks = []
    raw = root / "terms.bin"
    with raw.open("wb") as f:
        np.array([NROUTES, 0, DRIFT], dtype=np.int32).tofile(f)
        np.asarray(ROUTES, dtype=np.int32).tofile(f)
        for k, w in entries:
            n = len(w)
            meta.append((k, n))
            np.array([n], dtype=np.int32).tofile(f)
            model.keys(w).tofile(f)
            if len(checks) < PROBES and 117 <= n <= 163:
                checks.append((len(meta) - 1, w))
        f.seek(4)
        np.array([len(meta)], dtype=np.int32).tofile(f)
    exe = root / "stride_eval"
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-Wextra",
            "-Wall",
            "-O3",
            str(HERE / "stride_routes.cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    subprocess.run([exe, raw, root / "peaks.bin", root / "distribution.bin"], check=True)
    sizes = metadata(meta)
    write(sizes, root / "index.json")
    stats, dist, start = arrays(root, sizes)
    assert len(dist) == sum(n for _, n in meta)
    for j, w in checks:
        test = dist[start[j] : start[j + 1]]
        verify(model, w, stats[j], test)
    result = dict(
        implementation={n: sha256((HERE / n).read_bytes()).hexdigest() for n in MODELFILES},
        checked_positions=sum(max(0, len(w) - p[-1]) for j, w in checks for p in ROUTES),
        training=model.stats,
        records=len(sizes),
        words=len(dist),
    )
    for k in ("peaks.bin", "distribution.bin", "index.json"):
        result[k] = sha256((root / k).read_bytes()).hexdigest()
    write(result, root / "audit.json")
    return result


def arrays(root, sizes):
    stats = np.memmap(root / "peaks.bin", mode="r", dtype=np.int32).reshape(
        (len(sizes), NROUTES, 3, 2, 4)
    )
    dist = np.memmap(root / "distribution.bin", mode="r", dtype=np.int32).reshape((-1, 4))
    start = np.concatenate(([0], np.cumsum([s[2] for s in sizes])))
    return stats, dist, start


def verify(model, w, stats, dist):
    # Recompute every start, class and best score in pure Python, including ties.
    peaks = np.zeros_like(stats)
    peaks[:, :, :, 1] = MIN
    tail = np.full_like(dist, MIN)
    for i, route in enumerate(ROUTES):
        for j in range(len(w) - route[-1]):
            u = [w[t] for t in pos(i, j)]
            z = model.evaluate(u)
            c = source_language(w[j : j + route[-1] + 1])
            for s in range(1 + int(passes(u))):
                row = peaks[i, c, s]
                row[0] += 1
                if z == row[1]:
                    row[3] += 1
                if z > row[1]:
                    row[1:] = [z, j + 1, 1]
                if i == 0 or i >= DRIFT:
                    a = s + 2 * int(i > 0)
                    tail[j, a] = max(z, int(tail[j, a]))
    assert np.array_equal(peaks, stats)
    assert np.array_equal(tail, dist)


def open_files(folder):
    root = Path(folder)
    sizes = json.loads((root / "index.json").read_text())
    audit = json.loads((root / "audit.json").read_text())
    for k in ("peaks.bin", "distribution.bin", "index.json"):
        assert sha256((root / k).read_bytes()).hexdigest() == audit[k]
    for n in MODELFILES:
        assert sha256((HERE / n).read_bytes()).hexdigest() == audit["implementation"][n]
    return sizes, audit, *arrays(root, sizes)


def artificial(model):
    # exercise sessions of 0, 1 and many valid starts, including a tie
    w = (
        "من",
        "در",
        "لا",
        "علي",
        "ان",
        "الذي",
        "ظريف",
        "نور",
        "است",
        "نور",
        "وند",
        "تا",
        "علي",
        "هستند",
        "از",
        "انكم",
        "لك",
        "قلم",
        "لن",
    )
    v = "في لكن تعلمون الذين را هم عذر خريدار سميع الي والملك انما انظر الي العالمين هو".split()
    return [
        ("test1", ["من"] * 128),
        ("test2", (list(w) * 10)[:140]),
        ("test3", (v * 12)[:154]),
        ("test4", ["a" + str(i * 64) for i in range(130)]),
    ]


def main(paths, root):
    model = Model(paths)
    sanity = calculate(Path(root) / "unit", model, artificial(model))
    print("unit checks", sanity["checked_positions"], flush=True)
    result = calculate(root, model, ((b.k, b.w) for b in study(paths[0])))
    print(result, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:3], sys.argv[3])
