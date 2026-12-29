"""Self/Thou pairs across prayers and independent works.
python3 -B exchange.py RAW OLDER QURAN SIMPLE BRL OUT PRIVATE
"""

import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from invocations import alphabet, tag
from sahar import KEY, books, prayer, write

MY, THY = "ي", "ك"
CUE = {"اجعل", "فاجعل", "واجعل"}
LINKS = set("عند في من الي علي مع دون لدي عن قبل بعد بين".split())
STANDARD = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VAL = {ch: (i % 9 + 1) * 10 ** (i // 9) for i, ch in enumerate(STANDARD)}
VAL.update({"ء": 1, "ة": 5, "پ": 2, "چ": 3, "ژ": 7, "گ": 20, "ؤ": 6, "ئ": 10, "ٴ": 1})


@lru_cache(None)
def value(t):
    try:
        return sum(VAL[x] for x in t)
    except KeyError:
        return None


@lru_cache(None)
def stems(t):
    if not (3 <= len(t) <= 14 and t[-1] in (MY, THY)):
        return ()
    v = t[:-1]
    if v[-1] in ("ؤ", "ئ"):
        v = v[:-1] + "ء"
    return tuple(x for x in dict.fromkeys((v, v.removeprefix("و"))) if 2 <= len(x) <= 12)


def paired(a, b):
    if not stems(a) or not stems(b) or a[-1] == b[-1]:
        return ""
    return next((u for u in stems(a) if u in stems(b)), "")


def ngrams(w, ref, p, arithmetic):
    hits = []
    v = [value(t) for t in w]
    for h in (1, 2):
        cs = arithmetic[p[:2], h]
        for j in range(len(w) - h):
            k = j + h
            if p == KEY and prayer(ref(j)) != prayer(ref(k)):
                continue
            q, r = v[j], v[k]
            num = None if q is None or r is None else q - r
            if num is not None:
                cs["usable"] += 1
            a, b = w[j], w[k]
            z = paired(a, b)
            if num in (-10, 10):
                cs["ten"] += 1
                cs["yes"] += int(bool(z))
            if z:
                cs["allpairs"] += 1
                cs["uncounted"] += int(num is None)
                cs["expected"] += int(num == (10 if a[-1] == THY else -10))
                hits.append(
                    (j, k, z, a[-1], num, ref(j), ref(k), prayer(ref(j)) if p == KEY else 0)
                )
    return sorted(hits)


def sequences(allpairs, w, boundary, mode):
    out = []
    for t in allpairs:
        j, k, z, a, x, r, s, pr = t
        if boundary == "paragraph" and r != s:
            continue
        if k - j == 2 and (mode == "adjacent" or (mode == "fixed" and w[j + 1] not in LINKS)):
            continue
        if out and j <= out[-1][-1][1]:
            continue
        if (
            not out
            or j - out[-1][-1][0] > 8
            or a != out[-1][-1][3]
            or pr != out[-1][-1][7]
            or (boundary == "paragraph" and r != out[-1][-1][5])
        ):
            out.append([])
        out[-1].append(t)
    return out


def lcs(a, b):
    q = [0] * (len(b) + 1)
    for x in a:
        r = [0]
        for i, y in enumerate(b):
            r.append(q[i] + 1 if x == y else max(q[i + 1], r[-1]))
        q = r
    return q[-1]


def main(raw, older, quran, simple, brl, out, priv):
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    nums, forms = alphabet(raw)
    assert all(value(x) == n or (value(x) is None and n < 0) for n, x in zip(nums[1:], forms[1:]))
    arith = defaultdict(Counter)
    ds = []
    loops = []
    candidate = []
    details = []
    ctx = []
    summary = defaultdict(Counter)
    for p, f, l, w, ref in books(raw, older, quran, simple, brl):
        hits = ngrams(w, ref, p, arith)
        if not hits:
            continue
        for boundary in ("paragraph", "work"):
            for mode in ("fixed", "adjacent", "wide"):
                gs = sequences(hits, w, boundary, mode)
                ok = []
                for group in gs:
                    roots = [z[2] for z in group]
                    j, k = group[0][0], group[-1][1]
                    pr = group[0][7]
                    a = group[0][3]
                    pilot = p == KEY and pr == 7
                    label = "prayer7" if pilot else p[:2]
                    N = summary[label, boundary, mode, a]
                    N["length"] = max(N["length"], len(group))
                    N["distinct"] = max(N["distinct"], len(set(roots)))
                    if len(set(roots)) < 3:
                        continue
                    ok.append((group, roots))
                    guide = next(
                        (
                            j - b
                            for b in range(j - 1, max(-1, j - 4), -1)
                            if w[b] in CUE and (boundary == "work" or ref(b) == ref(j))
                        ),
                        0,
                    )
                    stream = [
                        w[e[1] + 1]
                        if e[1] + 1 < len(w) and (boundary == "work" or ref(e[1] + 1) == ref(j))
                        else "∅"
                        for e in group
                    ]
                    count = sum(x != "∅" for x in stream)
                    N["runs"] += 1
                    N["guided"] += int(bool(guide))
                    N["long"] += int(len(group) >= 12)
                    N["stream"] = max(N["stream"], count)
                    item = [
                        p,
                        f,
                        pr,
                        ref(j),
                        ref(k),
                        j + 1,
                        k + 1,
                        boundary,
                        mode,
                        a,
                        len(group),
                        len(set(roots)),
                        guide,
                        len(set(stream)),
                        count,
                        tag(" ".join(stream)),
                    ]
                    ds.append(item)
                    ctx.append(item + [" ".join(w[max(0, j - 6) : k + 4]), " ".join(stream)])
                    if boundary == "paragraph" and mode in ("fixed", "adjacent"):
                        for n, (start, end, root, q, v, _, _, _) in enumerate(group, 1):
                            details.append(
                                [
                                    p,
                                    pr,
                                    ref(start),
                                    j + 1,
                                    mode,
                                    n,
                                    start + 1,
                                    end + 1,
                                    q,
                                    v if v is not None else "",
                                    tag(root),
                                ]
                            )
                for i, (g, a) in enumerate(ok):
                    for h, b in ok[i + 1 :]:
                        j, k = g[-1][1], h[0][0]
                        if k - j > 250:
                            break
                        if g[0][3] == h[0][3] or g[0][-1] != h[0][-1]:
                            continue
                        if boundary == "paragraph" and ref(j) != ref(k):
                            continue
                        both = set(a) & set(b)
                        snippet = w[j + 1 : k]
                        a1 = [s for s in a if s in both]
                        b1 = [s for s in b if s in both]
                        row = [
                            p,
                            g[0][-1],
                            boundary,
                            mode,
                            ref(j),
                            ref(k),
                            j + 1,
                            k + 1,
                            g[0][3],
                            len(both),
                            int(a1 == b1),
                            lcs(a, b),
                            int(
                                any(v.removeprefix("و").removeprefix("ف") == "بدل" for v in snippet)
                            ),
                            int(any(v in CUE for v in snippet)),
                            tag(" ".join(snippet)),
                        ]
                        loops.append(row)
                        candidate.append(row + [" ".join(a), " ".join(snippet), " ".join(b)])
    fields = "work family prayer paragraph end first last boundary mode initial length distinct marker types available digest"
    write(out, "exchange-runs", fields, sorted(ds))
    write(priv, "exchange-words", fields + " text stream", sorted(ctx))
    cols = "work prayer boundary mode left right stop start initial shared same_order common_length replace make digest"
    write(out, "exchange-turns", cols, sorted(loops))
    write(priv, "exchange-bridge", cols + " first words second", sorted(candidate))
    write(
        out,
        "exchange-pairs",
        "work prayer paragraph first mode rank left right initial delta base_digest",
        sorted(details),
    )
    keys = "usable ten yes allpairs expected uncounted".split()
    write(
        out,
        "exchange-ten",
        "author gap " + " ".join(keys),
        [[*k, *(cs[x] for x in keys)] for k, cs in sorted(arith.items())],
    )
    keys = "length distinct runs guided long stream".split()
    totals = []
    for label in sorted({k[0] for k in arith} | {"prayer7"}):
        for b in ("paragraph", "work"):
            for m in ("adjacent", "fixed", "wide"):
                for direction in (MY, THY):
                    k = (label, b, m, direction)
                    totals.append([*k, *(summary[k][x] for x in keys)])
    write(out, "exchange-totals", "panel boundary mode initial " + " ".join(keys), totals)
    assert any(
        r[0] == KEY and r[1] == 7 and r[2:4] == ["paragraph", "fixed"] and r[9] >= 3 for r in loops
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
