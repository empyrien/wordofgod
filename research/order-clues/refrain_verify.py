"""Replay the complete experiment from staged TSVs and frozen reader votes."""

from collections import defaultdict
import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from refrain import works, family, val, SETS

HERE = Path(__file__).resolve().parent


def content(path):
    data = path.read_bytes()
    return gzip.decompress(data) if path.suffix == ".gz" else data


def check_doubles(source, folder):
    """Rebuild the two graphs with direct span comparisons and scalar arithmetic."""
    pairs = [defaultdict(set), defaultdict(set)]
    for k, w in works(source):
        if not k.startswith("BH") or k == family("BH00154"):
            continue
        for offset in (1, 2):
            past = defaultdict(list)
            for i in range(offset, len(w) - offset):
                x = w[i]
                if (
                    len(x) < 4
                    or x[:2] != "ال"
                    or min(map(val, w[i - offset : i + offset + 1])) < 0
                ):
                    continue
                seen = past[w[i - offset], w[i + offset]]
                for j in seen:
                    if i - j > 2 * offset and w[j] != x:
                        pairs[offset - 1][tuple(sorted((x, w[j])))].add(k)
                seen.append(i)
    exclude = tuple(sorted(("الموهبة", "المصيبة")))
    for p in pairs:
        p.pop(exclude, None)
    for pair in pairs[0]:
        pairs[1].pop(pair, None)
    factor = json.loads(content(folder / "refrain-factor.json"))
    for i, p in enumerate(pairs):
        hits = {
            a: sorted(locations)
            for a, locations in p.items()
            if max(map(val, a)) == 2 * min(map(val, a))
        }
        if i == 0:
            n = factor["old"]
            rows = json.loads(content(folder / "refrain-double.json"))["BH"]["3"][
                "pairs"
            ]
            examples = factor["examples"]
        else:
            z = factor["transfer"]
            n = z["pairs"]
            rows = z["records"]
            examples = [(r["pair"], r["locations"]) for r in z["doublings"]]
            assert sum(min(map(val, a)) % 17 == 0 for a in hits) == z["observed"]
        assert len(p) == n and sum(map(len, p.values())) == rows
        assert hits == {tuple(a): sorted(k for k, _, _ in loc) for a, loc in examples}
        print("Scalar doubling check", i + 1, n, hits, flush=True)


def replay(original, commentary, inputs):
    env = dict(
        os.environ,
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        VECLIB_MAXIMUM_THREADS="1",
    )

    def run(name, *args):
        subprocess.run(
            [sys.executable, "-B", name + ".py", *args], cwd=HERE, env=env, check=True
        )

    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for label in SETS:
            for op in ("select", "keys"):
                run(
                    "refrain",
                    op,
                    commentary if label == "AB" else original,
                    label,
                    folder,
                )
        run("refrain_read", original, folder, folder / "masked")
        shutil.copyfile(HERE / "refrain-votes.json", folder / "refrain-votes.json")
        run("refrain_read", "grade", folder)
        for step in ("exact", "double", "direction", "vocab"):
            run("refrain_" + step, original, commentary, folder)
        run("refrain_factor", original, folder)
        run("refrain_editions", original, inputs, folder)
        check_doubles(original, folder)

        def files(d):
            return {
                p.name
                for p in d.glob("refrain-*.json*")
                if p.name not in ("refrain-votes.json", "refrain-sources.json")
            }

        assert files(HERE) == files(folder), files(HERE) ^ files(folder)
        for name in sorted(files(HERE)):
            assert content(HERE / name) == content(folder / name), name
        print(len(files(HERE)), "outputs reproduced from staged text and frozen votes.")


if __name__ == "__main__":
    replay(*(Path(s).resolve() for s in sys.argv[1:]))
