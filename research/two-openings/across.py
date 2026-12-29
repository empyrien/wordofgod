"""Run the three tests in parallel-plan.md. RAW is a pinned number-readings cache."""

import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / x) for x in ("open-passages", "fragments")]
from sample import lang
from strips import PIN, panels, records, source_map, tag, write

METHODS = ("residue", "sound", "sum19")
PANELS = (("BH", "ar"), ("BH", "fa"), ("BB", "ar"), ("BB", "fa"))
SKIP = {"BB00003", "BH02252"}


def vocab(raw):
    for n, digest in PIN.items():
        assert sha256((raw / n).read_bytes()).hexdigest() == digest
    forms = {}
    values = {}
    with (raw / "forms-index.tsv").open() as h:
        for s in h:
            i, x, f = s.split()
            forms[int(i)] = f
            values[int(i)] = int(x)
    return forms, values


def paras(b, w):
    a = 0
    for j, z in enumerate(b, 1):
        if z > a:
            yield j, a, w[a:z]
        a = z


def grams(seq):
    return zip(seq, seq[1:], seq[2:])


def usual(raw):
    # One occurrence per distinct family, across both authors. Packed integer triples.
    counts = Counter()
    multi = defaultdict(set)
    families = Counter(f for p, f, *_ in records(raw, ("BH", "BB")))
    for p, f, _, b, w in records(raw, ("BH", "BB")):
        seen = set()
        for _, _, v in paras(b, w):
            seen.update(pack(a, c, d) for a, c, d in grams(v))
        if families[f] > 1:
            multi[f].update(seen)
        else:
            counts.update(seen)
    for seen in multi.values():
        counts.update(seen)
    return {k for k, n in counts.items() if n >= 4}


def pack(a, b, c):
    return a << 40 | b << 20 | c


def subtract(v, common):
    remove = set()
    for i, g in enumerate(grams(v)):
        if pack(*g) in common:
            remove.update((i, i + 1, i + 2))
    return [i for i in range(len(v)) if i not in remove]


def other_end(v):
    pairs = [(i, f[-2:]) for i, f in enumerate(v) if len(f) >= 4]
    ends = Counter(e for _, e in pairs).most_common(2)
    if len(ends) < 2 or ends[1][1] < 3:
        return []
    a, b = ends[0][0], ends[1][0]
    keep = []
    start = 0
    for i, e in pairs:
        if e == b:
            keep.extend(range(start, i + 1))
        if e == a or e == b:
            start = i + 1
    return keep


def masks(indices, n):
    if len(indices) < 30:
        return
    main = indices[:30]
    cuts = [i for i, (a, b) in enumerate(pairwise(main), 1) if a + 1 != b]
    if sum(c < 12 for c in cuts) < 2 or sum(c >= 12 for c in cuts) < 2:
        return
    if max(b - a for a, b in pairwise([0, *cuts, 30])) > 9:
        return
    d = 1 if main[-1] + 1 < n else -1
    if main[0] + d < 0:
        return
    return main, [i + d for i in main], 12, 12


def join_clauses(seq):
    if len(seq) < 6:
        return
    seq = seq[:6]
    if any(x[2][-1] + 1 == y[2][0] for x, y in pairwise(seq)):
        return
    return sum((x[2] for x in seq), []), sum(len(x[2]) for x in seq[:3])


def gather(raw):
    forms, values = vocab(raw)
    assert max(forms) < 2**20
    common = usual(raw)
    print("Table of common triples:", len(common), flush=True)
    counts = defaultdict(Counter)
    offers = []
    spans = []
    for p, f, _, b, w in records(raw, ("BH", "BB")):
        bins = defaultdict(list)
        per = {}
        for j, a, v in paras(b, w):
            words = [forms[x] for x in v]
            l = lang(words)
            if l not in ("ar", "fa"):
                continue
            for name in ("residue", "sound"):
                if name == "sound" and l != "ar":
                    continue
                c = counts[name, p[:2], l]
                c["paragraphs"] += 1
                if len(v) < 34:
                    continue
                idx = subtract(v, common) if name == "residue" else other_end(words)
                c["long"] += int(len(idx) >= 30)
                q = masks(idx, len(v))
                if not q:
                    continue
                c["eligible"] += 1
                x, y, i, k = q
                per.setdefault(name, (l, j, [a + t for t in x], [a + t for t in y], i, k))
            c = counts["sum19", p[:2], l]
            c["paragraphs"] += 1
            gaps = [i for i, s in enumerate(words) if s == "و"]
            for s, t in pairwise(gaps):
                if not 3 <= t - s - 1 <= 7:
                    continue
                x = [values[i] for i in v[s + 1 : t]]
                if min(x) < 0:
                    continue
                c["spans"] += 1
                r = sum(x) % 19
                if r not in (0, 1):
                    continue
                c["hits" + str(r)] += 1
                bins[l, r].append((j, sum(x), list(range(a + s, a + t))))
        possible = []
        for l in ("ar", "fa"):
            c = counts["sum19", p[:2], l]
            c["long"] += int(len(bins[l, 0]) >= 6)
            one = join_clauses(bins[l, 0])
            two = join_clauses(bins[l, 1])
            if one:
                c["primary"] += 1
            if one and two:
                x, i = one
                y, k = two
                c["eligible"] += 1
                possible.append((x[0], l, bins[l, 0][0][0], x, y, i, k))
        if possible:
            per["sum19"] = min(possible)[1:]
        for name, (l, j, x, y, i, k) in per.items():
            c = counts[name, p[:2], l]
            c["works"] += 1
            if p in SKIP:
                continue
            offers.append((name, p, f, l, j, x, y, i, k))
            if name == "sum19":
                for r in (0, 1):
                    for ix, (par, total, idx) in enumerate(bins[l, r][:6], 1):
                        spans.append((p, r, ix, par, idx[0] + 1, idx[-1] + 1, total))
    return counts, offers, spans


def choose(items, name):
    pool = defaultdict(list)
    for q in items:
        method, p, f, l = q[:4]
        if method == name:
            pool[p[:2], l].append((tag(name + "/" + f), p, q))
    for v in pool.values():
        v.sort(reverse=True)
    used = set()
    out = []
    while len(out) < 6:
        before = len(out)
        for g in PANELS:
            while pool[g]:
                _, _, q = pool[g].pop()
                if q[2] in used:
                    continue
                used.add(q[2])
                out.append(q)
                break
            if len(out) == 6:
                break
        if len(out) == before:
            break
    return out


def packet(out, private, cards, start, end):
    early = []
    later = []
    for group, p, x, y, i, k, words in cards:
        prose = list(range(x[0], x[0] + len(x)))
        assert len(prose) == len(x) and prose[-1] < len(words)
        mixed = sorted(x[:i], key=lambda j: tag(f"word-order/{group}/{p}/{j}"))
        assert mixed != x[:i]
        for key, idx, n in [
            ("rule", x, i),
            ("match", y, k),
            ("prose", prose, i),
            ("random", mixed, i),
        ]:
            assert len(idx) == len(set(idx))
            if key != "random":
                assert idx == sorted(idx)
            text = [words[j] for j in idx]
            early.append((group, key, p, idx[:n], text[:n]))
            if key != "random":
                later.append((group, key, p, idx, text))
    panels(early, start, 4, private, out)
    panels(later, end, 3, private, out)


def main(raw, out, private):
    out.mkdir(exist_ok=True, parents=True)
    private.mkdir(exist_ok=True, parents=True)
    counts, offers, spans = gather(raw)
    selected = [q for m in METHODS for q in choose(offers, m)]
    all_p = {q[1] for q in selected}
    data = source_map(raw, all_p)
    use = {(q[0], q[1]) for q in selected}
    fields = "paragraphs spans hits0 hits1 long primary eligible works"
    rows = []
    for (name, a, l), c in sorted(counts.items()):
        chosen = sum(q[0] == name and q[1][:2] == a and q[3] == l for q in selected)
        rows.append([name, a, l, *[c[k] for k in fields.split()], chosen])
    write(out, "census", "method author language " + fields + " chosen", rows)
    write(
        out,
        "offers",
        "method work family language paragraph one_from one_to one_size one_cut two_from two_to two_size two_cut selected",
        [
            (
                m,
                p,
                f,
                l,
                j,
                x[0] + 1,
                x[-1] + 1,
                len(x),
                i,
                y[0] + 1,
                y[-1] + 1,
                len(y),
                k,
                int((m, p) in use),
            )
            for m, p, f, l, j, x, y, i, k in offers
        ],
    )
    write(
        out,
        "sums",
        "work residue part paragraph start stop value",
        [r for r in spans if ("sum19", r[0]) in use],
    )
    for m in METHODS:
        print(m, [q[1] for q in selected if q[0] == m])
        group = [
            (m + "-" + p, p, x, y, i, k, data[p][2])
            for name, p, f, l, j, x, y, i, k in selected
            if name == m
        ]
        if group:
            packet(out, private, group, m + "Start", m + "Long")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
