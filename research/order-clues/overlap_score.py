"""Full global alignment check and scoring of the locked cross-record calls."""

from collections import Counter
from itertools import product
from pathlib import Path
from hashlib import sha256
import json, sys
from number_lookup import write
from overlap import aligned, h, SKIP
from official_openings import partial
from overlap_calls import rows


def costs(a, b):
    """Exact unit-edit distance and insertion/deletion distance via bit vectors."""
    # Remove common ends to reduce the integer width.
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    j = 0
    while i + j < min(len(a), len(b)) and a[-1 - j] == b[-1 - j]:
        j += 1
    a = a[i : len(a) - j]
    b = b[i : len(b) - j]
    if len(a) > len(b):
        a, b = b, a
    m = len(a)
    if not m:
        return len(b), len(b)
    top = 1 << (m - 1)
    mask = (top << 1) - 1
    bits = {}
    for q, t in enumerate(a):
        bits[t] = bits.get(t, 0) | (1 << q)
    vp = mask
    vn = s = 0
    d = m
    for t in b:
        u = bits.get(t, 0)
        x = u | vn
        d0 = (((x & vp) + vp) ^ vp) | x
        hp = vn | ~(d0 | vp)
        hn = d0 & vp
        d += int(bool(hp & top)) - int(bool(hn & top))
        hp = (hp << 1) | 1
        vn = (hp & d0) & mask
        vp = ((hn << 1) | ~(hp | d0)) & mask
        # LCS length is the population count of its row-increment vector.
        y = s | u
        s = y & ~(y - ((s << 1) | 1))
    return d, m + len(b) - 2 * bin(s).count("1")


def dp(a, b, sub):
    v = list(range(len(a) + 1))
    for j, t in enumerate(b, 1):
        new = [j]
        for i, r in enumerate(a, 1):
            new.append(min(v[i] + 1, new[-1] + 1, v[i - 1] + sub * (t != r)))
        v = new
    return v[-1]


def check():
    data = [p for n in range(6) for p in product("xy", repeat=n)]
    for a, b in product(data, repeat=2):
        assert costs(a, b) == (dp(a, b, 1), dp(a, b, 2))
    return len(data) ** 2


def globalcheck(x, y, t, r, total):
    n = r["n"]
    solutions = []
    for i in range(r["min_cut"] - 1, r["long_cut"]):
        for j in r["possible_short"]:
            if (
                i < t
                or i + n + t > len(x)
                or (x[i - t : i] + x[i + n : i + n + t]) != y[j - t : j + t]
            ):
                continue
            lo = costs(x[: i - t], y[: j - t])
            hi = costs(x[i + n + t :], y[j + t :])
            delta = [a + b + n - o for a, b, o in zip(lo, hi, total)]
            assert min(delta) >= 0
            solutions.append([i + 1, j] + delta)
    assert solutions
    excess = [min(v[q] for v in solutions) for q in (2, 3)]
    return dict(
        costs=total,
        extra=excess,
        aligned=not excess[0],
        indels=not excess[1],
        solutions=solutions,
    )


def review(target, r, guess, words, gl):
    if "id" not in guess:
        return dict(called=False)
    i = guess["start"] - 1
    u = words[guess["id"]][i : i + guess["n"]]
    m = min(2, r["width"])
    z = r["width"]
    assert (
        h(u) == guess["sequence"] and h(u[:3]) == guess["first3"] and h(u[:-m]) == guess["body"]
    )
    assert r["pin"] != guess["id"]
    equal = target == u
    wc = costs(target, u)[0]
    cc = costs("".join(target), "".join(u))[0]
    return dict(
        called=True,
        source=guess["id"],
        start=i + 1,
        n=len(u),
        sequence=equal,
        body=u[:-m] == target[:-m],
        novel=u[:-z] == target[:-z],
        first3=target[:3] == u[:3],
        right=sum(x == y for x, y in zip(u, target)),
        body_right=sum(x == y for x, y in zip(u[:-m], target[:-m])),
        words=wc,
        letters_cc=cc,
        close=not equal and (wc <= 5 or cc <= 5),
        credit=equal and gl["aligned"],
        credit3=target[:3] == u[:3] and gl["aligned"],
    )


def summary(items):
    out = {}
    for t in (8, 5, 3):
        eligible = [r for r in items if r["flank"] == t and r["primary_size"]]
        repeated = [r for r in eligible if r["width"]]
        ok = [r for r in eligible if r["check"]["aligned"]]
        sums = {}
        for key in ("length", "unknown"):
            for selector in ("context", "frequency"):
                label = key + "_" + selector
                sums[label] = dict(
                    calls=sum(r[label]["called"] for r in repeated),
                    exact=sum(r[label].get("sequence", False) for r in repeated),
                    exact_counting_only_aligned=sum(
                        r[label].get("credit", False) for r in repeated
                    ),
                    first3_counting_only_aligned=sum(
                        r[label].get("credit3", False) for r in repeated
                    ),
                )
        out[str(t)] = dict(
            local=len(eligible),
            aligned=len(ok),
            repeated=len(repeated),
            repeated_aligned=sum(r["width"] > 0 for r in ok),
            width3_aligned=sum(r["width"] >= 3 for r in ok),
            near_alignment=sum(r["check"]["extra"][0] == 1 for r in eligible),
            calls=sums,
        )
    return out


def run(folder, src, det, calls):
    tests = check()
    data = json.loads(Path(det).read_text())
    guesses = json.loads(Path(calls).read_text())["items"]
    predict = {(str(r["flank"]), r["row"]): r for r in guesses}
    assert set(predict) == {(t, j) for t, j, r in rows(data)}
    words = partial(folder)[0]
    work = {k: (x, y) for k, _, x, y in aligned(folder, src, Counter())}
    out = []
    total = {}
    for t in ("8", "5", "3"):
        for j, r in enumerate(data["comparisons"][t]["items"]):
            if not 5 <= r["n"] <= 60:
                continue
            k = r["pin"]
            x, y = work[k]
            if k not in total:
                total[k] = costs(x, y)
            if r["longer"] == "BRL":
                x, y = y, x
            start = r["long_cut"] - 1
            target = x[start : start + r["n"]]
            assert h(target) == r["span"]
            gl = globalcheck(x, y, int(t), r, total[k])
            it = dict(
                flank=int(t),
                row=j,
                pin=k,
                longer=r["longer"],
                long_cut=r["long_cut"],
                n=r["n"],
                width=r["width"],
                primary_size=r["width"] < r["n"] and not r["tandem"] and k not in SKIP,
                check=gl,
            )
            if r["width"]:
                g = predict[t, j]
                assert (g["pin"], g["n"], g["width"]) == (k, r["n"], r["width"])
                for key in ("length", "unknown"):
                    for sel in ("context", "frequency"):
                        it[key + "_" + sel] = review(
                            target, r, g.get(key, {}).get(sel, {}), words, gl
                        )
            out.append(it)
    return dict(
        description="Full unit-cost Levenshtein and insertion/deletion optimality. For each possible anchored deletion the last two entries in solutions are additional costs, following the 1-based first removed word and join count. Zero extra means some minimum-cost alignment has this gap, ties possible. Credit requires zero extra in the unit model. Word and letter edits are minima, letters omit spaces. Novel excludes all shared endpoint words, body excludes at most two. Coverage divides by all cases with repeated endings.",
        oracle_tests=tests,
        call_sha256=sha256(Path(calls).read_bytes()).hexdigest(),
        summary=summary(out),
        items=out,
    )


if __name__ == "__main__":
    write(run(*sys.argv[1:5]), sys.argv[5])
