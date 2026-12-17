"""Replay from original PI archives. Use fixed votes and independently count positions."""

from collections import Counter
from itertools import accumulate
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import subprocess
import os
import shutil
import json
from bridge_verify import content
from traverse import HERE, records, load, ab, digest, rawwords
from traverse_return import FIRST, SECOND, TOKEN


def check(source, out):
    t = records(source)
    ledger = load(HERE / "bridge-ledger.json.gz")
    assert content(out / "bridge-ledger.json.gz") == content(
        HERE / "bridge-ledger.json.gz"
    )
    runs = ledger["runs"]
    slots = {
        (h, a): top[0] for h, a, n, s, top, z in ledger["links"]["0"] if len(top) == 1
    }
    assert len(slots) == 250

    def values(w):
        return [ab[c] for c in w]

    def number(w):
        return sum(values(w))

    rr = load(out / "traverse-locations.json.gz")
    first = set()
    full = set()
    for rule, rows in rr.items():
        assert {(r["h"], r["a"]): r["g"] for r in rows} == slots
        for r in rows:
            k, i, j = runs[r["h"]]
            m, x, y = runs[r["g"]]
            a = r["a"]
            v = t[k][i + a - 1]
            w = t[m][x + a - 1]
            assert v != w and number(v) == number(w)
            if rule == "residue":
                common = Counter(values(v)) & Counter(values(w))
                step = number(v) - sum(common.elements())
                d = [step] * 16 if step else []
            elif rule == "title":
                d = [number(v)] * 16
            elif rule == "double":
                d = [20] * 16 if {v, w} == {"المنان", "العلام"} else []
            else:
                d = []
                for z in t[k][j : j + 16]:
                    if rule == "length":
                        d.append(len(z))
                        continue
                    if not all(c in ab for c in z):
                        break
                    num = number(z)
                    if num <= 0:
                        break
                    if rule == "unreduced":
                        d.append(num)
                    elif rule == "units":
                        d.append(num % 10 or 10)
                    elif rule == "nineteen":
                        d.append(num % 19 or 19)
                    else:
                        raise ValueError(rule)
            included = [p for p in accumulate(d) if y + p <= len(t[m])]
            assert r["offsets"] == included, (rule, r, d)
            if len(included) >= 8:
                first.add((m, tuple(y + p for p in included[:8])))
                if r["alt"] is not None:
                    o, s, end = runs[r["alt"]]
                    assert o not in (k, m) and end + included[7] <= len(t[o])
                    assert number(t[o][s + a - 1]) != number(v)
                    assert (
                        t[o][s - 1 : s + a - 1] + t[o][s + a : end]
                        == t[k][i - 1 : i + a - 1] + t[k][i + a : j]
                    )
            if len(included) == 16:
                full.add((m, tuple(y + p for p in included)))
    assert len(first) == 619 and len(full) == 516
    assert full == {
        (r["pin"], tuple(r["loc"]))
        for r in load(out / "traverse-search.json.gz")["paths"]
    }
    for name in ("packets", "extension"):
        for item in json.loads((out / ("traverse-" + name + ".json")).read_text())[
            "labels"
        ].values():
            words = rawwords(t, item["loc"])
            assert digest(" ".join(words)) == item["digest"]
            if item["role"] == "linked":
                assert (item["loc"][0], tuple(item["loc"][1][:8])) in first
    nums = list(map(number, t[FIRST][3298:3306]))
    assert nums == [31, 89, 120, 145, 311, 129, 140, 361]
    assert t[FIRST][3305] == t[SECOND][1401 + sum(nums) - 1] == TOKEN
    assert t[FIRST][3303:3307] == t[SECOND][2724:2728]


def main(collection):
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
        other = out / "commentary.tsv"
        raw = out / "masked"

        def run(step, *args):
            subprocess.run(
                [sys.executable, "-B", step + ".py", *args],
                cwd=HERE,
                env=env,
                check=True,
            )

        run("stage", collection, source)
        run("commentary", collection, other)
        run("bridge", source, out, out / "other")
        run("traverse", source, other, out, raw)
        for name in ("traverse-votes.json", "traverse-extension-votes.json"):
            shutil.copyfile(HERE / name, out / name)
        run("traverse_read", source, out)
        run("traverse_extend", source, other, out, raw)
        run("traverse_grade", out)
        run("traverse_return", source, out)
        run("traverse_transfer", source, out)
        run("traverse_witness", source, collection, out)
        check(source, out)

        def files(p):
            return {
                f.name
                for f in p.glob("traverse-*.json*")
                if "votes" not in f.name and f.name != "traverse-sources.json"
            }

        assert files(HERE) == files(out), files(HERE) ^ files(out)
        for name in files(HERE):
            assert content(HERE / name) == content(out / name), name
        print(
            len(files(out)),
            "artifacts reproduced, ledger and all 1,750 distance attempts verified.",
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
