"""Single-letter and fixed-slot sensitivity analysis for the Tenth Prayer.
python3 -B thirty_near.py RAW OLDER QURAN SIMPLE OUT PRIVATE
Run thirty.py first. No text in the inventory or any witness is edited.
"""

import sys
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from random import Random

from thirty import FAST, KEY, TRIALS, corp, lexicons, plain, rows, write


def cost(a, b):
    """One normalised letter at most. Two is the sentinel for larger distance."""
    if a == b:
        return 0
    if abs(len(a) - len(b)) > 1:
        return 2
    if len(a) == len(b):
        return min(2, sum(u != v for u, v in zip(a, b)))
    shorter, longer = sorted((a, b), key=len)
    i = next((j for j, (u, v) in enumerate(zip(shorter, longer)) if u != v), len(shorter))
    return 1 if shorter[i:] == longer[i + 1 :] else 2


def index(raw, older, quran, simple, vocab):
    # A shared deletion key is necessary, but transpositions fail the actual test.
    def keys(s):
        yield s
        for j in range(2, len(s)):
            yield s[:j] + s[j + 1 :]

    table = defaultdict(set)
    for name in vocab:
        assert name.startswith("ال")
        for k in keys(name):
            table[k].add(name)

    @lru_cache(None)
    def close(u):
        candidates = {a for k in keys(u) for a in table.get(k, ())}
        return tuple(sorted((a, a != u) for a in candidates if cost(u, a) <= 1))

    triples = defaultdict(list)
    allwords = {}
    for p, f, l, w, ref in corp(raw, older, quran, simple):
        if p in (KEY, FAST):
            continue
        hits = [
            (i, r) for i, y in enumerate(w) if (u := plain(y)).startswith("ال") and (r := close(u))
        ]
        for h, (i, a) in enumerate(hits):
            for m in range(h + 1, len(hits)):
                j, b = hits[m]
                if j - i > 10:
                    break
                for n in range(m + 1, len(hits)):
                    k, c = hits[n]
                    if k - j > 10:
                        break
                    for x, cx in a:
                        for y, cy in b:
                            if cx + cy > 1:
                                continue
                            for z, cz in c:
                                d = cx + cy + cz
                                if d <= 1:
                                    triples[x, y, z].append((p, f, (i, j, k), d))
                                    if p not in allwords:
                                        allwords[p] = (w, {s: ref(s) for s, _ in hits})
    return triples, allwords


def paths(tail, w, k, remaining):
    """Yield every maximal branch respecting the edit budget, not only a greedy one."""
    if tail and tail[0] != "?":
        found = False
        for j in range(k + 1, min(len(w), k + 11)):
            if not (v := plain(w[j])).startswith("ال"):
                continue
            d = cost(v, tail[0])
            if d > remaining:
                continue
            found = True
            for path in paths(tail[1:], w, j, remaining - d):
                yield (j,) + path
        if found:
            return
    yield ()


def witness(seq, panel, tab, corpus, mode, record=None, details=None, slot=None):
    p, f, group = panel
    size = len(seq)
    counts = Counter()
    # sequences begin at every donor rank; '?' is a barrier.
    for j in range(size - 2):
        if slot is not None and slot < j:
            break
        cells = tab.get(seq[j : j + 3])
        if not cells:
            continue
        found = Counter()
        for t, h, start, d in cells:
            if f == h or d > mode:
                continue
            w, ref = corpus[t]
            for tail in paths(seq[j + 3 :], w, start[-1], mode - d):
                path = start + tail
                L = len(path)
                if slot is not None and slot >= j + L:
                    continue
                for key in ("all", t[:2]):
                    found[key] = max(L, found[key])
                if record is not None:
                    expected = seq[j : j + L]
                    actual = [plain(w[a]) for a in path]
                    mask = [int(u != v) for u, v in zip(expected, actual)]
                    assert sum(mask) <= mode and sum(
                        cost(a, b) for a, b in zip(expected, actual)
                    ) == sum(mask)
                    adj = any(a == b == 0 for a, b in zip(mask, mask[1:]))
                    edit = mask.index(1) if 1 in mask else None
                    mark = "" if edit is None else j + edit + 1
                    x, y = ("", "") if edit is None else (expected[edit], actual[edit])
                    ids = " ".join(str(a + 1) for a in path)
                    row = [p, group, j + 1, t, h, ref[start[0]], ids, L, mark, x, y, int(adj)]
                    record.append(row)
                    if details is not None:
                        text = " ".join(w[max(0, path[0] - 4) : path[-1] + 6])
                        stream = " ".join(w[a + 1] if a + 1 < len(w) else "∅" for a in path)
                        details.append(row + [" ".join(expected), " ".join(actual), text, stream])
        for k, v in found.items():
            counts[k, "three"] += 1
            counts[k, "four"] += int(v >= 4)
            counts[k, "max"] = max(v, counts[k, "max"])
    return counts


def trial(typ, pop, sequences, tab, corpus):
    rng = Random(int.from_bytes(sha256(("thirty27" + typ + pop).encode()).digest()[:10], "big"))
    comparisons = [(a, m) for a in ("BH", "all") for m in ("three", "four", "max")]
    sums = Counter()
    higher = Counter()
    output = []
    private = []
    for iteration in range(TRIALS + 1):
        total = Counter()
        for g, s in sequences:
            words = list(s)
            if iteration:
                rng.shuffle(words)
            results = witness(
                tuple(words),
                g,
                tab,
                corpus,
                1,
                None if iteration else output,
                None if iteration else private,
            )
            for k, v in results.items():
                total[k] = max(total[k], v) if k[1] == "max" else total[k] + v
        if not iteration:
            reference = total.copy()
        for key in comparisons:
            higher[key] += int(total[key] >= reference[key])
            if iteration:
                sums[key] += total[key]
    stats = [[typ, pop, *k, reference[k], sums[k], higher[k], TRIALS + 1] for k in comparisons]
    return stats, [[typ, pop, *r] for r in output], [[typ, pop, *r] for r in private]


def main(raw, older, quran, simple, out, priv):
    vocab = sorted({u for r in lexicons().values() for u in r if u != "?"})
    families = {r["work"]: r["family"] for r in rows(out, "invocation-clusters")}
    sets = defaultdict(lambda: defaultdict(list))
    for r in rows(out, "thirty-names"):
        p = r["work"]
        li = sets[r["lexicon"]][p, families[p], int(r["group"])]
        li.append(r["name"])
        assert int(r["rank"]) == len(li)
    table, corpus = index(raw, older, quran, simple, vocab + ["المتجلي"])
    fx = []
    allhits = []
    private = []
    extras = []
    variant = []
    wild = []
    summary = []
    for typ, m in sets.items():
        for pop in ("prayer", "others"):
            seqs = [
                (g, s)
                for g, s in sorted(m.items())
                if (g[0] == KEY and g[-1] == 25) == (pop == "prayer")
            ]
            assert len(seqs) == (1 if pop == "prayer" else 51)
            vals, pub, prv = trial(typ, pop, seqs, table, corpus)
            fx.extend(vals)
            allhits.extend(pub)
            private.extend(prv)
            if pop != "prayer":
                continue
            [(g, s)] = seqs
            assert s[10:13] == ["الرحمن", "القدير", "العليم"]
            for i, prior in enumerate(s):
                for fresh in vocab:
                    if fresh == prior:
                        continue
                    records = []
                    new = tuple(s[:i] + [fresh] + s[i + 1 :])
                    a = witness(new, g, table, corpus, 0, records, slot=i)
                    for z in records:
                        wild.append([typ, i + 1, prior, fresh, *z])
                    if a:
                        summary.append(
                            [
                                typ,
                                i + 1,
                                prior,
                                fresh,
                                a["BH", "three"],
                                a["BH", "max"],
                                a["all", "three"],
                                a["all", "max"],
                            ]
                        )
            # Follow-up specific to a separate reader's alternative for the overwritten word.
            assert "المتجلي" not in vocab
            rec = []
            witness(tuple(s[:14] + ["المتجلي"] + s[15:]), g, table, corpus, 0, rec, slot=14)
            variant.extend([[typ, *e] for e in rec])
            records = []
            s2 = tuple(s[:10] + ["الرحيم", "القادر"] + s[12:])
            witness(s2, g, table, corpus, 0, records)
            extras.extend([[typ, *e] for e in records])
    cols = "donor group rank target family paragraph indices length changed expected seen adjacent"
    write(
        out, "near-litany", "lexicon origin panel measure actual null_sum at_least denominator", fx
    )
    write(out, "near-paths", "lexicon origin " + cols, allhits)
    write(
        priv,
        "near-words",
        "lexicon origin " + cols + " forecast actual context successors",
        private,
    )
    write(out, "near-wild", "lexicon place before after " + cols, wild)
    write(out, "near-slots", "lexicon place before after bh_count bh_max anywhere max", summary)
    write(out, "near-extra", "lexicon " + cols, variant)
    write(out, "near-pair", "lexicon " + cols, extras)
    # Independently recheck the unmodified result, including terminals, against the exact search.
    truth = Counter()
    for r in rows(out, "thirty-matches"):
        truth[r["lexicon"], r["donor"], r["group"], r["rank"], r["target"], r["indices"]] += 1
    direct = Counter()
    for typ, m in sets.items():
        for g, s in sorted(m.items()):
            obs = []
            witness(tuple(s), g, table, corpus, 0, obs)
            for p, k, j, t, h, par, idx, *_ in obs:
                direct[typ, p, str(k), str(j), t, idx] += 1
    assert direct == truth


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
