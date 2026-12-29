"""Select words by abjad equality only. Run as scales.py RAW OUT PRIVATE."""

import sys
from collections import Counter, defaultdict
from itertools import accumulate, pairwise
from pathlib import Path

from across import SKIP, lang, paras, records, source_map, tag, vocab, write


def multi(cards, stage, n, priv, out, src):
    entries = []
    packets = defaultdict(list)
    for serial, (group, rows) in enumerate(sorted(cards.items())):
        assert len(rows) == n
        for k, kind in enumerate(sorted(rows, key=lambda s: tag(stage + group + s))):
            i = 1 + (serial + k) % n
            code = tag(f"mask/{stage}/{group}/{kind}")[:8]
            ps = rows[kind]
            txt = " ".join(src[p][2][pos - 1] for p, pos in ps)
            entries.append(
                [code, i, group, kind, ps[0][0], " ".join(f"{a}.{b}" for a, b in ps), tag(txt)]
            )
            packets[i].append((code, txt))
    assert len(set(r[0] for r in entries)) == len(entries)
    write(out, stage + "-key", "id packet group kind work refs sha256", sorted(entries))
    write(priv, stage + "-all", "id text", sorted(sum(packets.values(), [])))
    for k, deck in sorted(packets.items()):
        for panel in (1, 2):
            order = sorted(deck, key=lambda q: tag(f"mix/{stage}/{panel}/{q[0]}"))
            (priv / f"{stage}-{k}-{panel}.txt").write_text("".join(f"{a} {b}\n" for a, b in order))


def pack(rows, name, priv, out, raw):
    docs = {p for g, r in rows.items() for s, (ls, cut) in r.items() for p, i in ls}
    src = source_map(raw, docs)
    first = {}
    full = {}
    for g, opts in rows.items():
        x = {r: t[:k] for r, (t, k) in opts.items()}
        x["random"] = [
            u for i, u in sorted(enumerate(x["rule"]), key=lambda q: tag(f"shuffle/{g}/{q[0]}"))
        ]
        assert x["random"] != x["rule"]
        first[g] = x
        full[g] = {r: t for r, (t, k) in opts.items()}
    multi(first, name + "Start", 4, priv, out, src)
    multi(full, name + "Long", 3, priv, out, src)


def balance(seq):
    complete = sum(seq)
    before = 0
    for i, x in enumerate(seq):
        after = complete - before - x
        if 0 < i < len(seq) - 1 and before - after in (0, 1):
            yield before - after, i, before, after
        before += x


def common(bab, bh, delta):
    left = {z: i for i, z in enumerate(accumulate(bab, initial=delta)) if i}
    prev = (-1, -1)
    for j, total in enumerate(accumulate(bh), 1):
        if total not in left:
            continue
        i = left[total]
        if prev != (i - 1, j - 1):
            yield i, j, total - delta, total
        prev = (i, j)


def corpus(raw):
    first = {}
    for p, f, *_ in records(raw, ("BB", "BH")):
        if p not in SKIP:
            first[f] = min(first.get(f, p), p)
    allowed = set(first.values())
    return sorted((p, b, w) for p, f, _, b, w in records(raw, ("BB", "BH")) if p in allowed)


def study(raw, out, priv):
    forms, values = vocab(raw)
    assert (
        tag((raw / "forms-index.tsv").read_text())
        == "d478db1865cf2487ab338ea490c4dc0f12c21919a032b38d723e7366c51e46bb"
    )
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    docs = corpus(raw)
    rings = defaultdict(list)
    count = defaultdict(Counter)
    events = defaultdict(list)
    details = []
    sizes = {p: len(w) for p, b, w in docs}
    for p, b, w in docs:
        bins = defaultdict(list)
        for j, a, v in paras(b, w):
            vs = [forms[t] for t in v]
            l = lang(vs)
            if l not in ("ar", "fa"):
                continue
            key = "balance-" + p[:2] + "-" + l
            nums = [values[x] for x in v]
            bins[l].append((j, a, nums))
            for m, n in pairwise(i for i, t in enumerate(vs) if t == "و"):
                if n - m < 4:
                    continue
                count[key]["opportunities"] += 1
                inner = nums[m + 1 : n]
                if min(inner) <= 0:
                    continue
                count[key]["used"] += 1
                for d, i, left, right in balance(inner):
                    at = a + m + i + 2
                    details.append((key, d, p, j, at, a + m + 2, a + n, "", "", "", left, right))
                    events[key, d].append((p, at))
        for l, seq in bins.items():
            rings[p[:2], l].append((-sum(len(q) for _, _, q in seq), p, seq))
    for l in ("ar", "fa"):
        key = "common-" + l
        for x, y in zip(sorted(rings["BB", l]), sorted(rings["BH", l])):
            _, q, bb = x
            _, p, bh = y
            count[key]["pairs"] += 1
            for (k, b, left), (j, a, right) in zip(bb, bh):
                count[key]["opportunities"] += 1
                if min(left) <= 0 or min(right) <= 0:
                    continue
                count[key]["used"] += 1
                for d in (0, 1):
                    for i, t, u, v in common(left, right, d):
                        details.append(
                            (key, d, p, j, a + t, a + 1, a + len(right), q, k, b + i, u, v)
                        )
                        events[key, d].append((p, a + t))
    stats = []
    samples = {}
    for key, c in sorted(count.items()):
        x = events[key, 0]
        y = events[key, 1]
        ok = min(len(x), len(y)) >= 24
        stats.append(
            (
                key,
                c["pairs"],
                c["opportunities"],
                c["used"],
                len(x),
                len(y),
                len(x) // 24,
                len(y) // 24,
                len(x) % 24,
                len(y) % 24,
                int(ok),
            )
        )
        if not ok:
            continue
        p, a = x[0]
        if sizes[p] < 24:
            order = list(dict.fromkeys(t for g, d, t, *_ in details if g == key))
            p = next(q for q in order[order.index(p) + 1 :] if sizes[q] >= 24)
            a = 1
        a = min(a, sizes[p] - 23)
        samples[key] = {
            "rule": (x[:24], 12),
            "match": (y[:24], 12),
            "prose": ([(p, t) for t in range(a, a + 24)], 12),
        }
    write(
        out,
        "scales-events",
        "stream delta work paragraph pos start end partner par at left right",
        details,
    )
    write(
        out,
        "scales-counts",
        "stream pairs opportunities valid same one blocks_same blocks_one tail_same tail_one tested",
        stats,
    )
    print(stats, flush=True)
    if samples:
        pack(samples, "scale", priv, out, raw)


if __name__ == "__main__":
    study(*map(Path, sys.argv[1:]))
