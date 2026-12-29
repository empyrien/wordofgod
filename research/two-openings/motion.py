"""Two exploratory Persian linkage tests with their paired continuations."""

import sys
from collections import Counter
from itertools import pairwise
from pathlib import Path

from across import SKIP, lang, packet, paras, records, source_map, tag, vocab, write

V = {"است", "نيست"} | {
    pre + f
    for pre in ("", "ن", "مي", "نمي")
    for f in "بود باشد شد شود گردد نمود نمايد فرمود فرمايد دارد".split()
}
OMIT = set("من ما تو شما".split())
AVOID = V | set("اين خود انچه انكه".split())


def clauses(b, w, forms):
    out = []
    for j, a, v in paras(b, w):
        words = [forms[t] for t in v]
        if lang(words) != "fa":
            continue
        last = 0
        for i, x in enumerate(words):
            if x not in V:
                continue
            length = i - last + 1
            if 4 <= length <= 18 and OMIT.isdisjoint(words[last : i + 1]):
                out.append((j, a + last, words[last : i + 1]))
            last = i + 1
    return out


def destination(words):
    for i, t in enumerate(words[:-1]):
        x = words[i + 1] if t == "به" else t[1:] if t.startswith("ب") else ""
        if len(x) >= 3 and x not in AVOID:
            return x


def start(words, concede):
    for i, t in enumerate(words[:-2]):
        if concede:
            if t in ("اگرچه", "هرچند"):
                return i
            if i + 3 < len(words) and (t, words[i + 1]) in [("اگر", "چه"), ("هر", "چند")]:
                return i
        elif t in ("لكن", "ليكن", "ولكن", "وليكن"):
            return i


def extent(cs, k, first=0):
    j, a, x = cs[k]
    return list(range(a + first, a + len(x)))


def extend(cs, k):
    if k + 1 >= len(cs):
        return []
    j, a, x = cs[k]
    t, z, _ = cs[k + 1]
    if j != t or z != a + len(x):
        return []
    return extent(cs, k + 1)


def pair(cs, kind):
    dest = [destination(t) for j, a, t in cs]
    allow = [start(t, True) for j, a, t in cs]
    but = [start(t, False) for j, a, t in cs]
    for i, (j, a, words) in enumerate(cs):
        if kind == "motion":
            if not dest[i]:
                continue
            first = extent(cs, i)

            def match(pre):
                for k in range(i + 1, len(cs)):
                    _, z, q = cs[k]
                    if z <= first[-1] + 2:
                        continue
                    if (pre, dest[i]) in pairwise(q):
                        return k

            x, y = match("از"), match("در")
            if x is None and y is None:
                yield i, 0, 0, None
                continue
            if x is None or y is None:
                yield i, int(x is not None), int(y is not None), None
                continue
            one, two = extent(cs, x), extent(cs, y)
        else:
            if allow[i] is None:
                continue
            first = extent(cs, i, allow[i])
            tails = [k for k in range(i + 1, len(cs)) if but[k] is not None]
            if len(tails) < 3:
                yield i, int(len(tails) >= 2), 0, None
                continue
            x, y = tails[1:3]
            one, two = extent(cs, x, but[x]), extent(cs, y, but[y])
            if one[0] - first[-1] < 3:
                continue
        if one == two:
            yield i, 1, 1, None
            continue
        yield i, 1, 1, (first, one, two, x, y)


def run(raw, out, priv):
    forms, _ = vocab(raw)
    priv.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    records_kept = []
    seen = []
    c = Counter()
    for p, f, _, limits, w in records(raw, ("BB", "BH")):
        if p in SKIP:
            continue
        cs = clauses(limits, w, forms)
        for name in ("motion", "although"):
            key = (name, p[:2])
            c[key, "clauses"] += len(cs)
            chosen = False
            for i, ok, ctrl, detail in pair(cs, name):
                c[key, "possible"] += 1
                c[key, "main"] += ok
                c[key, "match"] += ctrl
                if not detail:
                    continue
                c[key, "paired"] += 1
                first, one, two, j, k = detail
                x, y = extend(cs, j), extend(cs, k)
                complete = bool(x and y)
                c[key, "extend"] += int(complete)
                seen.append(
                    [name, p, first[0] + 1, one[0] + 1, two[0] + 1, len(x), len(y), int(complete)]
                )
                if not complete or chosen:
                    continue
                chosen = True
                records_kept.append(
                    (
                        name,
                        tag(name + "/" + f),
                        p,
                        f,
                        first + one + x,
                        first + two + y,
                        len(first + one),
                        len(first + two),
                    )
                )
                c[key, "works"] += 1
    chosen = []
    for method in ("motion", "although"):
        used = set()
        for record in sorted(records_kept):
            n, h, p, f, *_ = record
            if n != method or f in used:
                continue
            used.add(f)
            chosen.append(record)
            c[(n, p[:2]), "selected"] += 1
            if len(used) == 6:
                break
    fields = "clauses possible main match paired extend works selected"
    write(
        out,
        "connections",
        "method author " + fields,
        [
            [n, p, *[c[(n, p), f] for f in fields.split()]]
            for n in ("motion", "although")
            for p in ("BB", "BH")
        ],
    )
    write(out, "matched", "method work first option rival following other_following usable", seen)
    write(
        out,
        "eligible",
        "method work family chosen",
        [[t[0], t[2], t[3], int(t in chosen)] for t in records_kept],
    )
    if chosen:
        src = source_map(raw, {t[2] for t in chosen})
        packet(
            out,
            priv,
            [(n + "-" + p, p, x, y, i, k, src[p][2]) for n, h, p, f, x, y, i, k in chosen],
            "carryStart",
            "carryLong",
        )
    print("Selected", [(t[0], t[2]) for t in chosen])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
