"""Slide a single trigger across its ordered occurrences. No word generation."""

import ctypes as ct
from collections import Counter
from hashlib import sha256
import sys
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from distance_model import training
from intact_middle import windows, table
from intact_spans import load as unpack, library, payload
from number_lookup import write
from read_screen import load

HERE = Path(__file__).resolve().parent
MISSING = np.iinfo(np.int32).min
REPS = 999


def engine(folder):
    dest = Path(folder) / "scan.so"
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-O3",
            "-fPIC",
            "-shared",
            str(HERE / "shared_scan.cpp"),
            "-o",
            str(dest),
        ],
        check=True,
    )
    fn = ct.CDLL(str(dest)).frames
    fn.argtypes = [ct.c_int, ct.c_int, ct.c_uint64] + [
        np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
    ] * 9
    fn.restype = None
    return fn


def encoded(model, pieces, tag):
    ends = [v[-1] for v in pieces]
    starts = [v[0] for v in pieces]
    L = sorted(set(ends))
    R = sorted(set(starts))
    li = {t: i * len(R) for i, t in enumerate(L)}
    ri = {t: i for i, t in enumerate(R)}
    l = np.asarray([li[t] for t in ends], np.int32)
    r = np.asarray([ri[t] for t in starts], np.int32)
    d = len(tag) // 2
    a = model.codes.matrix(L + R)
    count = len(L) * len(R)
    assert count < 2**31
    mat = np.empty(count, np.int32)
    for k in range(0, count, 50000):
        ids = np.arange(k, min(k + 50000, count))
        mat[k : k + len(ids)] = model.values(a, ids // len(R), len(L) + ids % len(R))
    assert np.abs(mat).max() < 1_000_000
    # If a piece ends in the left trigger, the proposed join already appears before the next piece.
    # If a piece starts with the right trigger, it already appears after the preceding piece.
    if tag[d - 1] in li:
        t = li[tag[d - 1]]
        mat[t : t + len(R)] = MISSING
    if tag[d] in ri:
        mat[ri[tag[d]] :: len(R)] = MISSING
    return l, r, mat


def ref(l, r, M, order):
    x = M[l[order][:, None] + r[order][None, :]]
    cp = x == MISSING
    z, ok, h = windows(np.where(cp, 0, x).astype(np.int64), cp)
    return z, ok, h


def slow(l, r, M, order, far):
    res = np.full(2, MISSING, np.int32)
    for j in range(len(l) - 5):
        z, ok, _ = ref(l, r, M, order[j : j + 6])
        if ok[0]:
            res[0] = max(res[0], z[1, 0])
            if far[j]:
                res[1] = max(res[1], z[1, 0])
    return res


def verify(fn):
    rng = np.random.Generator(np.random.PCG64(438))
    ntests = 0
    for n in range(6, 25):
        for _ in range(3):
            l = rng.integers(0, 8, n, dtype=np.int32) * 7
            r = rng.integers(0, 7, n, dtype=np.int32)
            M = rng.integers(-20000, 20000, 56, dtype=np.int32)
            M[rng.random(56) < 0.3] = MISSING
            far = rng.integers(0, 2, n - 5, dtype=np.int32)
            perm = np.empty(n, np.int32)
            s = np.empty(n - 5, np.int32)
            e = s.copy()
            peaks = np.full((2, 2), MISSING, dtype=np.int32)
            fn(n, 1, ntests, l, r, M, far, *peaks, s, e, perm)
            assert sorted(perm) == list(range(n))
            for i, q in enumerate([np.arange(n), perm]):
                assert np.array_equal(peaks[:, i], slow(l, r, M, q, far))
                ntests += n - 5
    return ntests


def finish(panel, arr, winners, research):
    valid = arr[0] != MISSING
    n = sum(arr[1:] >= arr[0]) if valid else None
    p = (int(n) + 1) / (REPS + 1) if valid else None
    leaders = sorted(
        winners.values(), key=lambda r: (-r["scores"][0], r["pin"], r["tag"], r["first_piece"])
    )[:2]
    if leaders:
        assert leaders[0]["scores"][0] == arr[0]
    assert bool(leaders) == valid
    return dict(
        counts=panel,
        maximum=int(arr[0]) if valid else None,
        tail=p,
        adjusted=min(1, p * 4) if valid and research else None,
        leaders=leaders,
        missing=int((arr[1:] == MISSING).sum()),
        maxima=[None if v == MISSING else int(v) for v in arr[1:]],
    )


def screen(label, subset, books, model, fn):
    stats = [Counter(), Counter()]
    winner = [{}, {}]
    peaks = np.full((2, REPS + 1), MISSING, np.int32)
    checks = 0
    for v in subset["records"]:
        pin = v["pin"]
        words = books[pin]
        f = v["family"]
        for h in v["groups"]:
            tag = tuple(h["tag"])
            spans = h["spans"]
            n = len(spans)
            bits = [words[a:b] for a, b in spans]
            assert sha256(payload(bits)).hexdigest() == h["digest"]
            l, r, M = encoded(model, bits, tag)
            gaps = np.asarray([v0 - u1 for (_, u1), (v0, _) in zip(spans, spans[1:])])
            far = np.asarray(
                np.lib.stride_tricks.sliding_window_view(gaps, 5).min(axis=1) >= 13,
                dtype=np.int32,
            )
            assert int(far.sum()) == h["remote"]
            seed = int.from_bytes(sha256(payload([label, pin, tag])).digest()[:8], "big")
            values = np.empty(n - 5, np.int32)
            eligible = values.copy()
            sample = np.empty(n, np.int32)
            fn(n, REPS, seed, l, r, M, far, *peaks, values, eligible, sample)
            if n >= 60 or seed % 37 == 0:
                j = seed % (n - 5)
                z, ok, _ = ref(l, r, M, np.arange(j, j + 6))
                assert z[1, 0] == values[j] and int(ok[0]) == eligible[j]
                assert sorted(sample) == list(range(n))
                checks += 1
            for group, avail in enumerate([np.ones_like(far), far]):
                active = (avail & eligible).nonzero()[0]
                stats[group].update(
                    triggers=int(avail.any()),
                    windows=int(avail.sum()),
                    eligible=len(active),
                    with_eligible=int(bool(len(active))),
                    positive=int((values[active] > 0).sum()),
                    zero=int((values[active] == 0).sum()),
                )
                if not len(active):
                    continue
                j = int(active[np.argmax(values[active])])
                if f not in winner[group] or values[j] > winner[group][f]["scores"][0]:
                    z, ok, copied = ref(l, r, M, np.arange(j, j + 6))
                    assert ok[0] and z[1, 0] == values[j]
                    body = table(
                        dict(
                            pin=pin,
                            family=f,
                            first_piece=j + 1,
                            words=sum(map(len, bits[j : j + 6])),
                        ),
                        z,
                        ok,
                        copied,
                        bits[j : j + 6],
                        1,
                    )
                    whole = spans[j : j + 6]
                    winner[group][f] = dict(
                        **body,
                        tag=tag,
                        locations=[(a + 1, b) for a, b in whole],
                        skipped=gaps[j : j + 5].tolist(),
                    )
    assert (
        stats[0]["windows"] == subset["coverage"]["windows"]
        and stats[1]["windows"] == subset["coverage"]["remote"]
    )
    return dict(
        coverage=subset["coverage"],
        checked=checks,
        **{
            name: finish(stats[i], peaks[i], winner[i], label[1:] in ("BB", "BH"))
            for i, name in enumerate(["all", "far"])
        },
    )


def run(paths):
    raw = unpack("shared-spans.json.gz")
    panels = raw["panels"]
    model, stats = training(paths[:2])
    checked = load(HERE / "distance-model.json")
    assert all(checked[k] == v for k, v in stats.items())
    wanted = {t["pin"] for p in panels.values() for t in p["records"]}
    corpus = {k: w for k, w, _, _ in library(paths, wanted)}
    result = dict(
        trials=REPS,
        order_checksum=sha256(payload(raw)).hexdigest(),
        tested=raw["checks"],
        panels={},
    )
    with TemporaryDirectory() as tmp:
        fn = engine(tmp)
        result["verified"] = verify(fn)
        for label in ("2BH", "1BH", "2BB", "2AB", "1AB", "2IT", "1BB", "1IT"):
            p = screen(label, panels[label], corpus, model, fn)
            result["panels"][label] = p
            print(label, [(x, p[x]["maximum"], p[x]["tail"]) for x in ("all", "far")], flush=True)
    return result


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
