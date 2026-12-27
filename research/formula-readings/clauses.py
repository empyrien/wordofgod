"""Registered two, three and four ending exchanges on complete phrases.
Run python3 -B clauses.py RAW OLDER QURAN SIMPLE BRL OUT PRIVATE.
"""

import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from connectors import parse
from invocations import tag
from sahar import KEY, books, prayer, write

CUES = {"كما", "كان", "مثل", "كذلك"}


@lru_cache(maxsize=131072)
def split(u):
    z = parse(u)
    if z:
        return z[0]
    return (u, "")


def trim(s):
    return s.removeprefix("و") if len(s) > 1 else s


def eq(a, b):
    return a == b or a == "و" + b or b == "و" + a


def fits(x, y):
    return x[1] == y[1] and eq(x[0], y[0])


def endings(t, pr, j):
    x, y = t[j][1], t[j + 1][1]
    if not x or not y or x == y or pr[j] != pr[j + 1] or eq(t[j][0], t[j + 1][0]):
        return None
    return (x, y)


def probes(v, pr, t, pairs, j):
    x, y = pairs[j]
    last = min(j + 12, len(t))
    for mode in ("literal", "protect"):
        g = [j, j + 1]
        if mode == "protect" and any(guard(v, pr, i) for i in g):
            continue
        yield mode, tuple(g)
        for k in range(j + 2, last):
            if pr[j] != pr[k]:
                break
            u, z = t[k]
            if z not in (x, y) or (mode == "protect" and guard(v, pr, k)):
                continue
            if z != (x, y)[len(g) % 2] or any(eq(u, t[b][0]) for b in g):
                break
            g.append(k)
            yield mode, tuple(g)
            if len(g) == 4:
                break
    first = True
    for k in range(j + 2, last - 1):
        if pr[j] != pr[k]:
            break
        if pairs.get(k) != (x, y):
            continue
        if all(not eq(t[a][0], t[b][0]) for a in (j, j + 1) for b in (k, k + 1)):
            if first:
                yield "framed", (j, j + 1, k, k + 1)
            yield "all_frames", (j, j + 1, k, k + 1)
        first = False


def guard(v, pr, k):
    return (
        k > 0
        and k + 1 < len(v)
        and pr[k - 1] == pr[k + 1]
        and eq(v[k - 1], "ما")
        and v[k + 1] == "من"
    )


def fastkeys(a):
    base, e = a
    yield base, e
    if base.startswith("و"):
        yield base[1:], e


def match(start, end, slots, t, v, pos, pr, pid, sw, rev, protect):
    x, y = t[start][1], t[start + 1][1]
    alt = {x: y, y: x}
    order = range(end, start - 1, -1) if rev else range(start, end + 1)
    need = tuple((t[i][0], alt[t[i][1]]) if sw and i in slots else t[i] for i in order)
    m = len(need)
    seen = set()
    out = []
    for tok in fastkeys(need[0]):
        loc = pos.get(tok, ())
        lo = bisect_right(loc, end)
        hi = bisect_right(loc, end + 250, lo)
        for k in loc[lo:hi]:
            if k in seen:
                continue
            seen.add(k)
            if k + m > len(t) or pr[k] != pr[k + m - 1] or pid[k] != pid[start]:
                continue
            if all(fits(a, t[k + h]) for h, a in enumerate(need)) and (
                not protect
                or all(not guard(v, pr, k + (end - i if rev else i - start)) for i in slots)
            ):
                out.append(k)
    return sorted(out)


def analyze(p, f, w, ref, stats, details, private, short_copies):
    ix = [j for j, u in enumerate(w) if u != "و"]
    v = [w[i] for i in ix]
    pr = [ref(i) for i in ix]
    t = [split(u) for u in v]
    pid = [prayer(r) if p == KEY else 0 for r in pr]
    pairs = {j: h for j in range(len(v) - 1) if (h := endings(t, pr, j))}
    if not pairs:
        return
    pos = defaultdict(list)
    for h, a in enumerate(t):
        if a[1]:
            for variant in fastkeys(a):
                pos[variant].append(h)
    cs = [i for i, u in enumerate(v) if trim(u) in CUES]
    for j, (x, y) in pairs.items():
        prev = (
            j >= 2
            and pr[j - 2] == pr[j]
            and eq(t[j - 2][0], t[j - 1][0])
            and {t[j - 2][1], t[j - 1][1]} == {x, y}
        )
        panel = (
            "siraj" if p == "BH00006" and pr[j] == 246 or p == "BR632" and pr[j] == 91 else p[:2]
        )
        cache = {}
        for mode, g in probes(v, pr, t, pairs, j):
            k = g[-1]
            m = k - j + 1
            if (g, mode == "protect") not in cache:
                cache[g, mode == "protect"] = [
                    [
                        int(sw),
                        int(rev),
                        match(j, k, g, t, v, pos, pr, pid, sw, rev, mode == "protect"),
                    ]
                    for sw in (True, False)
                    for rev in (False, True)
                ]
            for boundary in ("paragraph", "work"):
                z = min(k + 250, len(t) - m)
                if (
                    z <= k
                    or pid[k + m] != pid[k]
                    or (boundary == "paragraph" and pr[k + m] != pr[k])
                ):
                    continue
                a = bisect_right(cs, k)
                b = bisect_right(cs, k + 12, a)
                cues = [
                    h
                    for h in cs[a:b]
                    if pid[h] == pid[k] and (boundary == "work" or pr[h] == pr[k])
                ]
                first = cues[0] if cues else -1
                anygate = {
                    c + h for c in cues for h in (1, 2) if c + h < len(t) and pr[c] == pr[c + h]
                }
                S = stats[panel, boundary, mode, len(g), int(prev), int(bool(cues))]
                S["starts"] += 1
                S["prefix"] += int(bool(prev))
                if first >= 0 and first + 2 < len(t) and pr[first] == pr[first + 2]:
                    S["next"] += 1
                    for a2 in (1, 2):
                        S[f"word{a2}"] += fits((t[j + a2 - 1][0], (y, x)[a2 - 1]), t[first + a2])
                for sw, rev, hits in cache[g, mode == "protect"]:
                    name = ("swap" if sw else "copy") + ("_reverse" if rev else "")
                    ok = [u for u in hits if boundary == "work" or pr[u] == pr[k]]
                    if not ok:
                        continue
                    S[name] += 1
                    S[name + "_places"] += len(ok)
                    S[name + "_cue"] += int(any(u in anygate for u in ok))
                    S[name + "_first"] += int(first >= 0 and first + 1 in ok)
                    for u in ok:
                        if boundary == "work" and pr[j] == pr[u]:
                            continue
                        item = [
                            p,
                            f,
                            pr[j],
                            pr[u],
                            ix[j] + 1,
                            ix[k] + 1,
                            ix[u] + 1,
                            ix[u + m - 1] + 1,
                            mode,
                            len(g),
                            x,
                            y,
                            m,
                            int(prev),
                            len(cues),
                            int(u in anygate),
                            int(first >= 0 and first + 1 == u),
                            name,
                            tag(" ".join(v[j : k + 1])),
                            tag(" ".join(v[u : u + m])),
                        ]
                        # Ordinary two-word copies outnumber all other rows. Preserve
                        # these complete raw positions in the local replay only.
                        if sw or len(g) >= 4 or prev:
                            details.append(item)
                        else:
                            short_copies.append(item)
                        if sw or len(g) >= 4:
                            private.append(
                                item
                                + [
                                    " ".join(w[ix[j] : ix[k] + 1]),
                                    " ".join(w[ix[u] : ix[u + m - 1] + 1]),
                                ]
                            )


def main(raw, older, quran, simple, brl, out, priv):
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    stats = defaultdict(Counter)
    details = []
    private = []
    short_copies = []
    for p, f, l, w, ref in books(raw, older, quran, simple, brl):
        analyze(p, f, w, ref, stats, details, private, short_copies)
    keys = "starts prefix next word1 word2".split() + [
        name + addition
        for name in ("swap", "copy", "swap_reverse", "copy_reverse")
        for addition in ("", "_places", "_cue", "_first")
    ]
    cols = "work family paragraph second first last other_first other_last mode endings a b length prefix cues gated first_cue test phrase target"
    write(
        out,
        "clause-counts",
        "panel boundary mode endings previous marker " + " ".join(keys),
        [[*k, *(v[name] for name in keys)] for k, v in sorted(stats.items())],
    )
    write(out, "clause-pairs", cols, sorted(details))
    write(priv, "clause-other-copies", cols, sorted(short_copies))
    write(priv, "clause-reading", cols + " a_words b_words", sorted(private))
    ex = {
        r[8]
        for r in details
        if r[0] == "BH00006" and r[2] == 246 and r[4] == 21724 and r[9] == 4 and r[17] == "swap"
    }
    assert "literal" not in ex and {"protect", "framed", "all_frames"} <= ex, ex


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
