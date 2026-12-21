"""Regenerate digital measurements and check source links and frozen reader votes."""

from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
from hashlib import sha256
import sys
import subprocess
import os
import shutil
import json
import gzip
from bridge import records, catalogue, load, val, KNOWN, HERE
from crossing import HASHES


def independent(original, out):
    t = records(original)
    runs, _ = catalogue(t)
    # Compare each change with a direct comparison of the two full title vectors.
    types = Counter()
    sets = load(out / "bridge-order-strict.json.gz")
    for k, m, edges, n, multiplicity, path in sets:
        assert k < m
        for a, b, pairs in edges:
            first, i, j = runs[a]
            r, x, y = runs[b]
            assert (k, m) == (first, r) and j - i == y - x
            dif = [
                tuple(sorted((s, u)))
                for s, u in zip(t[first][i:j], t[r][x:y])
                if s != u
            ]
            assert len(dif) == 1 and [tuple(z) for z in pairs] == dif
            assert val(dif[0][0]) == val(dif[0][1])
            types[dif[0]] += 1
    assert len(types) == 19 and sum(types.values()) == 5895
    assert types[tuple(sorted(KNOWN))] == 5684
    # Check maximal chain lengths by exhaustive three-edge search. No length-three
    # path means all positive lengths are 1 or 2. Count each two-step choice.
    for mode in ("strict", "ordinal"):
        for k, m, edges, n, count, path in load(
            out / ("bridge-order-" + mode + ".json.gz")
        ):
            usable = sorted(
                (a, b)
                for a, b, _ in edges
                if runs[a][2] < len(t[k]) and runs[b][2] < len(t[m])
            )
            two = [
                (a, b)
                for a, b in combinations(usable, 2)
                if a[0] < b[0] and a[1] < b[1]
            ]
            assert not {a for a, b in two} & {b for a, b in two}
            assert (n, count) == (
                (2, len(two)) if two else (int(bool(usable)), len(usable))
            )
    # No work contributes to two sampled triples.
    p = json.loads((out / "bridge-selection.json").read_text())["sample"]
    assert len({runs[h][0] for a, q, b, d in p for h in [a, b, d]}) == 3 * len(p)
    for h, slot, g, d in p:

        def get(u):
            k, i, j = runs[u]
            assert j + 16 <= len(t[k])
            return t[k][i:j]

        a, b, c = map(get, (h, g, d))
        assert len(a) == len(b) == len(c)
        assert len({a[slot], b[slot], c[slot]}) == 3
        assert val(a[slot]) == val(b[slot]) != val(c[slot])
        assert all(a[i] == b[i] == c[i] for i in range(len(a)) if i != slot)


def content(p):
    return gzip.decompress(p.read_bytes()) if p.suffix == ".gz" else p.read_bytes()


def replay(collection, official):
    env = dict(
        os.environ,
        OPENBLAS_NUM_THREADS="1",
        VECLIB_MAXIMUM_THREADS="1",
        MKL_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
    )
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        source = out / "original.tsv"
        raw = out / "masked"

        def run(step, *args):
            subprocess.run(
                [sys.executable, "-B", step + ".py", *args],
                cwd=HERE,
                check=True,
                env=env,
            )

        run("stage", collection, source)
        assert sha256(source.read_bytes()).hexdigest() == HASHES[0]
        run("bridge", source, out, raw)
        for name in ("bridge-votes.json", "bridge-extension-votes.json"):
            shutil.copyfile(HERE / name, out / name)
        run("bridge_scores", source, out)
        run("bridge_read", source, out)
        run("bridge_extend", source, out, raw)
        run("bridge_grade", out)
        run("bridge_audit", source, collection, official, out)
        run("bridge_order", source, out)
        run("bridge_reverse", source, out)
        independent(source, out)

        def files(path):
            return {
                p.name
                for p in path.glob("bridge-*.json*")
                if "votes" not in p.name and p.name != "bridge-sources.json"
            }

        assert files(out) == files(HERE), files(out) ^ files(HERE)
        for name in sorted(files(out)):
            assert content(out / name) == content(HERE / name), name
        print(
            len(files(out)),
            "outputs identical. All strict pair substitutions and both sets of path lengths verified.",
        )


if __name__ == "__main__":
    replay(*[Path(p).resolve() for p in sys.argv[1:]])
