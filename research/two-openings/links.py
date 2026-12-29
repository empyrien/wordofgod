"""Resolve Arabic parts in catalogue order under three rules. No supplied target."""

import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

from across import lang, paras, tag, vocab, write
from scales import corpus, pack

ASK = {"اسالك", "اسئلك"}
TYPES = {"petition": [0, 1, 2], "consequence": [0, 1, 0, 1]}
ARMS = {"rule": 0, "match": 1, "order": None}


def cut(t, i, a, b, delim):
    v = next((j for j in range(i + 1, min(len(t), i + b + 1)) if t[j] == delim), len(t))
    if a <= v - i <= b:
        return v


def parts(t, n):
    for i, x in enumerate(t):
        if n == "petition" and x in ASK:
            j = cut(t, i, 3, 12, "ان")
            if not j or j == len(t):
                continue
            k = cut(t, j, 4, 15, "انك")
            if not k or k == len(t) or any(s in ASK for s in t[i + 1 : k]):
                continue
            m = cut(t, k, 3, 9, "و")
            if m:
                yield i, j, k, m
        if n == "consequence" and x == "و" and t[i : i + 2] == ["و", "من"]:
            j = cut(t, i, 4, 11, "فقد")
            if not j or "و" in t[i + 1 : j] or j == len(t):
                continue
            k = cut(t, j, 3, 10, "و")
            if k:
                yield i, j, k


def units(raw, forms, values):
    pool = defaultdict(list)
    sizes = {}
    for p, b, w in corpus(raw):
        sizes[p] = len(w)
        for j, a, v in paras(b, w):
            t = [forms[i] for i in v]
            if lang(t) != "ar":
                continue
            for kind in TYPES:
                for bounds in parts(t, kind):
                    if not all(values[x] > 0 for x in v[bounds[0] : bounds[-1]]):
                        continue
                    chain = []
                    for s, e in zip(bounds, bounds[1:]):
                        lead = s + (2 if t[s] == "و" else 1)
                        chain.append((p, a + s + 1, a + e, values[v[lead]], values[v[e - 1]]))
                    pool[kind, p[:2]].append((j, chain))
    return pool, sizes


def readpart(x):
    p, a, b, *_ = x
    return [(p, i) for i in range(a, b + 1)]


def paths(n, seq):
    lookup = defaultdict(list)
    for _, parts_ in seq:
        for j, h in enumerate(parts_):
            lookup[j, h[3] % 19].append(h)
            lookup[j, None].append(h)
    docs = {k: [r[0] for r in sub] for k, sub in lookup.items()}
    for i, (_, st) in enumerate(seq):
        reads = {}
        for mode, d in ARMS.items():
            units_ = [st[0]]
            for slot in TYPES[n][1:]:
                p, _, _, _, last = units_[-1]
                key = (slot, None if d is None else (last + d) % 19)
                j = bisect_right(docs.get(key, []), p)
                if j >= len(lookup[key]):
                    break
                units_.append(lookup[key][j])
            if len(units_) == len(TYPES[n]):
                reads[mode] = units_
        yield i, st[0], reads


def run(raw, out, priv):
    forms, values = vocab(raw)
    pool, sizes = units(raw, forms, values)
    positions = []
    cases = []
    counts = []
    chosen = {}
    evidence = []
    for n in TYPES:
        for author in ["BB", "BH"]:
            seq = pool[n, author]
            c = Counter()
            examples = {}
            for h, (para, ss) in enumerate(seq):
                for i, part in enumerate(ss):
                    positions.append([n, author, h + 1, para, i + 1, *part])
            for i, origin, reads in paths(n, seq):
                p, a, b, _, _ = origin
                c.update(reads.keys())
                if len(reads) < 3:
                    continue
                c["all"] += 1
                q = sum(len(readpart(v)) for v in reads["rule"])
                if a + q - 1 > sizes[p]:
                    continue
                c["room"] += 1
                if p not in examples:
                    examples[p] = (i, reads, q)
            rank = sorted(examples, key=lambda p: (tag(n + "/" + p), p))
            for j, p in enumerate(rank):
                i, reads, length = examples[p]
                cases.append([n, p, i + 1, j + 1, int(j < 3)])
                if j >= 3:
                    continue
                group = n + "-" + p
                opts = {}
                for key, us in reads.items():
                    assert len({s[0] for s in us}) == len(us)
                    idx = sum((readpart(u) for u in us), [])
                    stop = len(readpart(us[0])) + len(readpart(us[1]))
                    opts[key] = (idx, stop)
                    for l, part in enumerate(us):
                        delta = (part[3] - us[l - 1][4]) % 19 if l else ""
                        if l and key != "order":
                            assert delta == ARMS[key]
                        evidence.append([group, key, l + 1, *part, delta])
                a = opts["rule"][0][0][1]
                opts["prose"] = ([(p, t) for t in range(a, a + length)], opts["rule"][1])
                chosen[group] = opts
            counts.append(
                [
                    n,
                    author,
                    len(seq),
                    len(set(u[0][0] for j, u in seq)),
                    *[c[q] for q in ("rule", "match", "order", "all", "room")],
                    len(rank),
                    min(len(rank), 3),
                ]
            )
    write(
        out,
        "links-census",
        "method author units works rule match order triple room eligible selected",
        counts,
    )
    write(
        out, "links-parts", "method author unit paragraph slot work start end entry exit", positions
    )
    write(out, "links-work", "method work unit rank selected", cases)
    write(
        out,
        "links-evidence",
        "group kind slot work start end entry exit difference_mod19",
        evidence,
    )
    print(counts)
    if chosen:
        pack(chosen, "links", priv, out, raw)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
