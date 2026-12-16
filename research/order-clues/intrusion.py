"""One permissible interruption, with every omission repeated in the null.

Tables use one-based piece and word positions. The underlying shared-spans file
uses Python slices for source locations. All six-paths are reproducible in
source order with --show. This code never chooses an order by solving for text.
"""

from collections import Counter
from hashlib import sha256
import ctypes as ct
from pathlib import Path
import subprocess, sys
from tempfile import TemporaryDirectory
import numpy as np

from shared_scan import encoded, ref, REPS, MISSING, HERE
from distance_model import training
from intact_spans import library, load as unpack, payload
from number_lookup import write
from read_screen import load


def compile_in(tmp):
    dest = Path(tmp) / "extra.so"
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-O3",
            "-fPIC",
            "-shared",
            str(HERE / "intrusion.cpp"),
            "-o",
            str(dest),
        ],
        check=True,
    )
    fn = ct.CDLL(str(dest)).omitted
    fn.argtypes = [ct.c_int, ct.c_int, ct.c_uint64] + [
        np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
    ] * 8
    fn.restype = None
    return fn


def route(j, k):
    return np.asarray([j + i for i in range(7 if k else 6) if not k or i != k])


def score(fn, x, seed, peaks):
    n = len(x[0])
    z = np.full((n - 5, 6), MISSING, np.int32)
    valid = np.zeros_like(z)
    sample = np.empty(n, np.int32)
    fn(n, peaks.shape[1] - 1, seed, *x, *peaks, z, valid, sample)
    assert np.all(z[-1, 1:] == MISSING) and not valid[-1, 1:].any()
    return z, valid, sample


def check(fn):
    rng = np.random.Generator(np.random.PCG64(10011))
    tests = 0
    for n in range(6, 24):
        for rep in range(3):
            l = rng.integers(0, 8, n, dtype=np.int32) * 7
            r = rng.integers(0, 7, n, dtype=np.int32)
            mat = rng.integers(-13000, 12750, 56, dtype=np.int32)
            mat[rng.random(56) < [0, 0.32, 1][rep]] = MISSING
            peaks = np.full((2, 2), MISSING, np.int32)
            z, v, sample = score(fn, (l, r, mat), tests, peaks)
            assert sorted(sample) == list(range(n))
            for trial, idx in enumerate([np.arange(n), sample]):
                best = [MISSING, MISSING]
                for j in range(n - 5):
                    for k in range(6 if j < n - 6 else 1):
                        t, ok, _ = ref(l, r, mat, idx[route(j, k)])
                        got = t[1, 0]
                        if ok[0]:
                            best[int(k > 0)] = max(best[int(k > 0)], got)
                        if not trial:
                            assert got == z[j, k] and v[j, k] == int(ok[0])
                        tests += 1
                assert np.array_equal(peaks[:, trial], best)
    return tests


def statistic(z, observed, adjust=False):
    if z[0] == MISSING:
        return dict(maximum=None, exceedances=None, tail=None, observed=observed)
    excess = int(np.sum(z[1:] >= z[0]))
    p = (1 + excess) / (REPS + 1)
    out = dict(maximum=int(z[0]), exceedances=excess, tail=p, observed=observed)
    if adjust:
        out["adjusted"] = min(4 * p, 1)
    return out


def describe(word, spans, pin, tag, first, k, features):
    # k is a Python offset in 1..5 inside the seven.
    data = []
    for drop in range(1, 6):
        path = route(first, drop)
        t, ok, copied = ref(*features, path)
        text = [v for i in path for v in word[slice(*spans[i])]]
        data.append(
            dict(
                omit=drop + 1,
                n=len(text),
                score=int(t[1, 0]),
                eligible=bool(ok[0]),
                inherited=copied[0].tolist(),
                digest=sha256(payload(text)).hexdigest(),
            )
        )
    row = data[k - 1]
    assert row["eligible"]
    # A different eligible omission, including repeated identical text if inevitable.
    others = [q for q in data if q["omit"] != k + 1]
    other = min(others, key=lambda q: (not q["eligible"], -q["score"], q["omit"]))
    whole = spans[first : first + 7]
    return dict(
        pin=pin,
        tag=tag,
        first=first + 1,
        omit=k + 1,
        alternative=other["omit"],
        spans=[[a + 1, b] for a, b in whole],
        scores=data,
        alternative_same=row["digest"] == other["digest"],
        bridge_after_piece=k,
        bridge_inherited=row["inherited"][k - 1],
    )


def screen(fn, label, panel, books, model, prior, show=None):
    peaks = np.full((2, REPS + 1), MISSING, np.int32)
    counts = [Counter(), Counter()]
    hash_scores = sha256()
    leaders = {}
    checks = 0
    for rec in panel["records"]:
        pin = rec["pin"]
        if show is not None and pin != show:
            continue
        w = books[pin]
        for g in rec["groups"]:
            tag = tuple(g["tag"])
            spans = g["spans"]
            bits = [w[a:b] for a, b in spans]
            assert sha256(payload(bits)).hexdigest() == g["digest"]
            n = len(bits)
            x = encoded(model, bits, tag)
            seed = int.from_bytes(sha256(payload([label, pin, tag])).digest()[:8], "big")
            z, v, sample = score(fn, x, seed, peaks if show is None else peaks[:, :1].copy())
            hash_scores.update(z.astype("<i4").tobytes() + v.astype("u1").tobytes())
            if show is not None:
                for j in range(n - 5):
                    for k in range(6 if j < n - 6 else 1):
                        q = route(j, k)
                        print(
                            pin,
                            " ".join(tag),
                            j + 1,
                            k + 1 if k else "-",
                            int(z[j, k]),
                            int(v[j, k]),
                            "|".join(str(spans[i][0] + 1) + " " + " ".join(bits[i]) for i in q),
                            sep="\t",
                        )
                continue
            if n >= 60 or seed % 37 == 0:
                j = seed % (n - 6) if n > 6 else 0
                for k in range(6 if n > 6 else 1):
                    t, ok, _ = ref(*x, route(j, k))
                    assert int(t[1, 0]) == z[j, k] and int(ok[0]) == v[j, k]
                    checks += 1
                assert sorted(sample) == list(range(n))
            for u, (zz, vv) in enumerate(
                [(z[:, 0], v[:, 0]), (z[:-1, 1:].ravel(), v[:-1, 1:].ravel())]
            ):
                where = np.flatnonzero(vv)
                good = zz[where]
                counts[u].update(
                    windows=len(zz),
                    eligible=len(good),
                    positive=int((good > 0).sum()),
                    zero=int((good == 0).sum()),
                    triggers=int(bool(len(zz))),
                    with_eligible=int(bool(len(good))),
                )
                if not u or not len(good):
                    continue
                idx = int(where[np.argmax(good)])
                j, k = idx // 5, idx % 5 + 1
                key = (-int(z[j, k]), pin, tag, j, k)
                f = rec["family"]
                if f not in leaders or key < leaders[f]:
                    leaders[f] = key
    if show is not None:
        return
    assert counts[0] == prior["all"]["counts"]
    assert counts[1]["windows"] == 5 * (counts[0]["windows"] - counts[0]["triggers"])
    plain = statistic(peaks[0], counts[0])
    assert plain["maximum"] == prior["all"]["maximum"] and plain["tail"] == prior["all"]["tail"]
    winners = []
    for key in sorted(leaders.values())[:2]:
        neg, pin, tag, j, k = key
        rec = next(r for r in panel["records"] if r["pin"] == pin)
        g = next(g for g in rec["groups"] if tuple(g["tag"]) == tag)
        w = books[pin]
        bits = [w[a:b] for a, b in g["spans"]]
        desc = describe(w, g["spans"], pin, tag, j, k, encoded(model, bits, tag))
        assert desc["scores"][k - 1]["score"] == -neg
        winners.append(dict(family=rec["family"], **desc))
    if winners:
        assert peaks[1, 0] == -min(leaders.values())[0]
    allcounts = counts[0] + counts[1]
    # A trigger appears once in each view. Store path totals only for the union.
    summary = {k: allcounts[k] for k in ("windows", "eligible", "positive", "zero")}
    return dict(
        cross_checks=checks,
        score_digest=hash_scores.hexdigest(),
        consecutive=plain,
        skip=statistic(peaks[1], counts[1]),
        combined=statistic(peaks.max(axis=0), summary, label[1:] in ("BB", "BH")),
        comparison_peaks=peaks[:, 1:].tolist(),
        winners=winners,
    )


def run(paths, show=None):
    raw = unpack("shared-spans.json.gz")
    previous = load(HERE / "shared-frames.json")
    model, stats = training(paths[:2])
    old = load(HERE / "distance-model.json")
    assert all(v == old[k] for k, v in stats.items())
    assert sha256(payload(raw)).hexdigest() == previous["order_checksum"]
    panels = raw["panels"]
    want = {r["pin"] for p in panels.values() for r in p["records"]}
    if show:
        want = {show[1]}
    books = {k: w for k, w, _, _ in library(paths, want)}
    assert set(books) == want
    with TemporaryDirectory() as temporary:
        fn = compile_in(temporary)
        if show:
            label, pin = show
            if not any(r["pin"] == pin for r in panels[label]["records"]):
                raise ValueError("unselected record")
            return screen(fn, label, panels[label], books, model, previous["panels"][label], pin)
        result = dict(
            reps=REPS,
            score_divisor=240000,
            source=previous["order_checksum"],
            checked=check(fn),
            panels={},
        )
        for label in previous["panels"]:
            q = screen(fn, label, panels[label], books, model, previous["panels"][label])
            result["panels"][label] = q
            print(label, q["combined"], flush=True)
    return result


if __name__ == "__main__":
    if sys.argv[4] == "--show":
        run(sys.argv[1:4], sys.argv[5:7])
    else:
        write(run(sys.argv[1:4]), sys.argv[4])
