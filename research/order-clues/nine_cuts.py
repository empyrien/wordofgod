"""A deterministic collision search. Source is any 9-word run in a Quran chapter.
Target is exactly 4 consecutive single words in the same paragraph. No residual
offsets, substitutions, permutations or repeated shadda. Every possible positive
four-way partition of the source is tested. See remaining-plan and ikhlas-plan.
"""

import sys
from collections import Counter, defaultdict
from itertools import combinations
import numpy as np
from kawthar import load
from end361 import collected, qrows, hexid
from positions import val
from number_lookup import write
from remaining import Q, B, blocks
from book_titles import heads, title_set, NAME

CUTS = list(combinations(range(1, 9), 3))
P = (2, 3, 4)
FOCUS = CUTS.index(P)
SPECIAL = (114, 76, 50, 311)
SCHEMES = (
    "all",
    "focus",
    "end",
    "end_focus",
    "lower",
    "lower_focus",
    "lowtotal",
    "lowtotal_focus",
    "trailing",
    "specific",
)


def pack(a):
    # Collision-free four fields of 16 bits each. Disallow zero or invalid
    # values. All query sums fit, checked separately.
    b = a.astype(np.uint64)
    return (b[:, 0] << 48) | (b[:, 1] << 32) | (b[:, 2] << 16) | b[:, 3]


def unpack(code):
    return tuple((int(code) >> u) & 65535 for u in [48, 32, 16, 0])


def parts(words, cuts):
    return ["".join(words[i:j]) for i, j in zip((0,) + cuts, cuts + (9,))]


def convert(values):
    x = np.asarray(values, dtype=np.int32)
    return (
        np.lib.stride_tricks.sliding_window_view(x, 4)
        if len(x) >= 4
        else np.empty((0, 4), np.int32)
    )


def rules(cuts, ends, b):
    focus = cuts == P
    c = np.ones(len(b), dtype=bool)
    lo = np.max(b, axis=1) <= 311
    few = b.sum(axis=1) <= 551
    last = (b[:, 2] == 50) & (b[:, 3] == 311)
    return (
        c,
        c & focus,
        ends,
        ends & focus,
        lo,
        lo & focus,
        few,
        few & focus,
        last,
        last & (b[:, 0] == 114) & (b[:, 1] == 76),
    )


def signals(cuts, end, t):
    focus = cuts == P
    allowed = (
        True,
        focus,
        end,
        end and focus,
        max(t) <= 311,
        max(t) <= 311 and focus,
        sum(t) <= 551,
        sum(t) <= 551 and focus,
        t[-2:] == SPECIAL[-2:],
        t == SPECIAL,
    )
    return [k for k, s in zip(SCHEMES, allowed) if s]


class Queries:
    def __init__(self, q):
        words = []
        self.starts = []
        self.edges = []
        self.raw = {}
        self.chapters = defaultdict(list)
        for c, w, ends, at in collected(qrows(q)):
            self.raw[c] = w
            for j in range(len(w) - 8):
                self.chapters[c].append(len(words))
                words.append(tuple(w[j : j + 9]))
                self.starts.append((c, j + 1, at(j), at(j + 8)))
                self.edges.append(j + 9 == len(w))
        self.words = words
        self.n = len(words)
        self.x = x = np.array([[val(u) for u in v] for v in words], np.int32)
        assert x.min() > 0
        self.cum = np.column_stack((np.zeros(len(x), np.int32), np.cumsum(x, axis=1)))
        assert self.cum.max() < 65536
        self.sums = []
        self.stats = {}
        edge = np.array(self.edges, dtype=bool)
        counts = np.zeros((len(CUTS), len(SCHEMES)), np.int64)
        possible = defaultdict(set)
        for i, cut in enumerate(CUTS):
            m = self.vectors(cut)
            predicates = rules(cut, edge, m)
            counts[i] = [v.sum() for v in predicates]
            self.sums.append(pack(m))
            for k, mask in zip(SCHEMES, predicates):
                possible[k].update(np.flatnonzero(mask).tolist())
        self.stats = dict(
            starts=self.n,
            distinct=len(set(words)),
            endings=sum(self.edges),
            fields=list(SCHEMES),
            per_cut=counts.tolist(),
            trials=dict(zip(SCHEMES, map(int, counts.sum(axis=0)))),
            opportunities={k: len(possible[k]) for k in SCHEMES},
            distinct_opportunities={k: len({words[u] for u in possible[k]}) for k in SCHEMES},
        )
        a = np.concatenate(self.sums)
        self.keys = a
        self.order = np.argsort(a, kind="stable")
        self.ascending = np.concatenate((a[self.order], np.array([2**64 - 1], np.uint64)))
        self.stats["distinct_keys"] = int(1 + np.count_nonzero(np.diff(self.ascending[:-1])))

    def vectors(self, cut, selection=None):
        c = self.cum if selection is None else self.cum[selection]
        return np.diff(c[:, (0,) + cut + (9,)], axis=1)

    def match(self, t):
        # Traversing keys in order keeps the full-corpus pass inexpensive.
        idx = np.argsort(t, kind="stable")
        where = np.searchsorted(self.ascending, t[idx])
        for j in np.flatnonzero(t[idx] == self.ascending[where]):
            i = int(where[j])
            while self.ascending[i] == t[idx[j]]:
                ci, z = divmod(int(self.order[i]), self.n)
                yield int(idx[j]), ci, z
                i += 1

    def example(self, z, ci, v, k, r, u):
        w = self.words[z]
        cut = CUTS[ci]
        groups = parts(w, cut)
        a = tuple(map(val, groups))
        assert a == tuple(map(val, v)) == unpack(self.keys[ci * self.n + z])
        same = any(x == y for x, y in zip(groups, v))
        shared = bool(set(w) & set(v))
        flags = []
        if not same:
            flags.append("different")
        if not shared:
            flags.append("unshared")
        if not shared and not same:
            flags.append("strict")
        if self.edges[z]:
            flags.append("ending")
        if cut == P:
            flags.append("focus")
        if w == tuple(Q):
            flags.append("112")
        if list(v) == B:
            flags.append("B")
        if self.starts[z][2][1] == 1 and (self.edges[z] or self.starts[z + 1][3][1] == 1):
            flags.append("whole_verses")
        return [z, ci, k, r, u, hexid(v), flags]


def chunks(rows, stats, capacity=130000):
    words = []
    records = []
    total = 0

    def batch():
        x = np.fromiter((val(y) if y is not None else 0 for y in words), np.int32, len(words))
        m = convert(x)
        assert m.max(initial=0) < 65535
        valid = np.flatnonzero(np.all(m > 0, axis=1))
        stats["eligible"] += len(valid)
        entries = [item[0] for item in records]

        def at(i):
            from bisect import bisect_right

            j = int(valid[i])
            off, k, num = records[bisect_right(entries, j) - 1]
            return k, num, j - off + 1, tuple(words[j : j + 4])

        return pack(m[valid]), at

    for k, r, w in rows:
        if len(w) < 4:
            continue
        stats["windows"] += len(w) - 3
        records.append((total, k, r))
        words.extend(w)
        words.append(None)
        total += len(w) + 1
        if total >= capacity:
            yield batch()
            words = []
            records = []
            total = 0
    if words:
        yield batch()


def description(hits, q, limit):
    stats = defaultdict(lambda: defaultdict(set))
    cuts = defaultdict(Counter)
    titles = Counter()
    by_source = Counter()
    vals = Counter()
    target_cases = []
    overview = []
    for z, ci, k, r, u, ts, flags in hits:
        v = unpack(q.keys[ci * q.n + z])
        cut = CUTS[ci]
        group = signals(cut, q.edges[z], v)
        sha = hexid(q.words[z])
        c = q.starts[z][0]
        if "strict" in flags:
            by_source[c] += 1
            vals[v] += 1
        for cls in ("all", "different", "unshared", "strict"):
            if cls != "all" and cls not in flags:
                continue
            cuts[cls][ci] += 1
            for g in group:
                rec = stats[cls + "." + g]
                rec["start"].add(z)
                rec["source"].add(sha)
                rec["target"].add(ts)
                rec["destination"].add((k, r, u))
                rec["query"].add((z, ci))
                rec["vectors"].add(v)
                rec["pairs"].add((z, ci, k, r, u))
        row = [q.starts[z], cut, v, [k, r, u], sha, ts, flags]
        if "112" in flags or "B" in flags:
            target_cases.append(row)
        elif ("strict" in flags or "focus" in flags or "ending" in flags) and len(
            overview
        ) < limit:
            overview.append(row)
        if k == NAME:
            titles[c] += 1
    return dict(
        counts={g: {k: len(t) for k, t in x.items()} for g, x in stats.items()},
        per_cut={cls: [y[i] for i in range(len(CUTS))] for cls, y in cuts.items()},
        strict_sources=by_source,
        book_of_names=titles,
        most_common_strict=vals.most_common(10),
        observed=target_cases,
        other_examples=overview,
    )


def coverage(book, sets, q):
    # Denominators include named and unnamed groups individually. Neither
    # chapter labels nor isolated starts without enough words are targets.
    cuts = defaultdict(Counter)
    for c, p in sum([sets[t] for t in ("manual", "uncertain")], []):
        idx = q.chapters[c]
        cuts[p][str(c)] = [len(idx), len(idx) * 56, len(book[p])]
    return cuts


def batch_run(queries, paths, headings, titles, rule):
    slot = {i: p for p, e, _, _, _ in headings for i in range(p + 1, e + 1)}
    stats = defaultdict(Counter)
    book = defaultdict(list)
    matched = defaultdict(lambda: defaultdict(list))

    def usable():
        for k, r, w in blocks(paths, rule):
            tag = k[:2]
            stats[tag]["windows"] += max(0, len(w) - 3)
            run = 0
            for word in w:
                if val(word) > 0:
                    run += 1
                    continue
                stats[tag]["eligible"] += max(0, run - 3)
                run = 0
            stats[tag]["eligible"] += max(0, run - 3)
            if k == NAME and r in slot:
                book[slot[r]].extend(
                    (r, u + 1, tuple(w[u : u + 4]))
                    for u in range(len(w) - 3)
                    if all(val(s) > 0 for s in w[u : u + 4])
                )
            yield k, r, w

    totals = Counter()
    for keys, at in chunks(usable(), totals):
        for lab, q in queries.items():
            for i, ci, z in q.match(keys):
                k, r, u, v = at(i)
                matched[lab][k[:2]].append(q.example(z, ci, v, k, r, u))
    assert sum(z["windows"] for z in stats.values()) == totals["windows"]
    assert sum(z["eligible"] for z in stats.values()) == totals["eligible"]
    result = dict(totals=totals, targets=stats)
    for lab, q in queries.items():
        out = {}
        for g in stats:
            hits = sorted(matched[lab][g], key=lambda h: (h[0], h[1], h[2], h[3], h[4]))
            out[g] = description(hits, q, 100)
            if g == "BB":
                main = [h for h in hits if h[2] == NAME and h[3] in slot]
                out["book"] = description(main, q, 50)
                out["book"]["matches"] = [
                    [q.starts[z], CUTS[ci], slot[r], r, u, ts, flags]
                    for z, ci, k, r, u, ts, flags in main
                ]
                out["book"]["scope"] = coverage(book, titles, q)
                for label, v in titles.items():
                    ok = [h for h in main if [q.starts[h[0]][0], slot[h[3]]] in v]
                    out["book"][label] = description(ok, q, 10)
            print(
                rule,
                lab,
                g,
                len(hits),
                out[g]["counts"].get("strict.all"),
                out[g]["counts"].get("strict.focus"),
            )
        result[lab] = out
    return result


def run(main, uth, full, cache, more, it, folder, qpath):
    queries = {}
    for f, p, lab in [(main, full, "simple"), (uth, uth, "uthmani")]:
        q, _ = load(f, p, lab)
        queries[lab] = Queries(q)
        print(lab, queries[lab].stats["trials"])
    headings, _ = heads(folder)
    titles = title_set(headings, qpath)
    out = {
        "method": "Per cut and per source location. A position within each work is 1-based. Source gives chapter, first word within chapter, first and last [verse,word]. Target gives work, paragraph and first word. Cuts are boundaries after words. Sha256 prefixes cover the words with spaces. Different excludes a group identical to its corresponding single word. Unshared excludes all overlaps between source and target tokens. Strict imposes both. Lower bounds every group above by 311. Lowtotal bounds the sum by 551. Trailing requires final groups 50 and 311. Focus cuts after 2,3,4. Opportunities count distinct possible starts, and trials all possible assignments of cuts. Counts never cross chapters or target paragraphs. Absent bins are zero.",
        "cuts": CUTS,
        "sources": {k: q.stats for k, q in queries.items()},
        "paired": titles,
    }
    for rule in ("source", "space", "word"):
        out[rule] = batch_run(queries, (cache, more, it), headings, titles, rule)
    return out


if __name__ == "__main__":
    write(run(*sys.argv[1:9]), sys.argv[9])
