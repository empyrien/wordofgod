"""Enumerate all exact word-sum chains ending on any verse, regardless of length.
Source groups never cross chapter boundaries, targets never cross paragraphs.
An inverted index stores eligible final two blocks. Since all weights are
positive, the preceding cuts are forced, so there is no beam search or cap.
"""

import sys
from collections import Counter, defaultdict
from itertools import accumulate
from bisect import bisect_right
from positions import val
from kawthar import load
from end361 import collected, hexid, qrows
from number_lookup import write
from remaining import blocks, B, READINGS
from book_titles import heads, title_set, NAME


class Chapter:
    def __init__(self, c, w, ends):
        self.c = c
        self.w = w
        self.ends = ends
        self.n = len(w)
        self.open = {0, *ends}
        self.x = list(accumulate(map(val, w), initial=0))
        self.at = {v: i for i, v in enumerate(self.x)}
        assert len(self.x) == len(self.at) and self.x == sorted(self.x)

    def pos(self, ix):
        v = bisect_right(self.ends, ix)
        return v + 1, ix + 1 - (self.ends[v - 1] if v > 0 else 0)

    def earlier(self, j, possible, cap):
        z = self.x
        for i in range(j - 1, -1, -1):
            v = z[j] - z[i]
            if v > cap:
                break
            if v in possible:
                yield i, v


def index(q, vocab):
    tab = defaultdict(list)
    upper = max(vocab)
    for c in q.values():
        for e in c.ends:
            for b, x in c.earlier(e, vocab, upper):
                if b < 3:
                    continue
                for a, y in c.earlier(b, vocab, upper):
                    if a >= 2:
                        tab[x, y].append((c, a, b, e))
    return dict(tab)


def fresh():
    return dict(
        paragraphs=0,
        eligible_final_words=0,
        maximum=Counter(),
        terminal=Counter(),
        strict=Counter(),
        cases=[],
        prefixes=[],
        keys=Counter(),
        prefix_totals=Counter(),
        before_totals=Counter(),
    )


def strict(d, c, cuts, k, r, v, j, end, labels):
    # Each element of cuts (backward) is a source word boundary, the first
    # its endpoint and the last the current beginning.
    left = cuts[-1]
    finish = cuts[0]
    source = c.w[left:finish]
    target = v[j:end]
    if set(source) & set(target):
        return False
    ordered = cuts[::-1]
    if any("".join(c.w[a:b]) == t for a, b, t in zip(ordered, ordered[1:], target)):
        return False
    assert all(c.x[b] - c.x[a] == val(t) for a, b, t in zip(ordered, ordered[1:], target))
    a = c.pos(left)
    b = c.pos(finish - 1)
    full = left in c.open
    terminal = finish == c.n
    flags = ["all"]
    if terminal:
        flags.append("chapter_end")
    if full:
        flags.append("complete")
        if b[0] > a[0]:
            flags.append("several")
            if terminal:
                flags.append("several_final")
        if terminal:
            flags.append("complete_final")
    if len(source) >= 9:
        flags.append("nine_or_more")
    if len(source) == 9:
        flags.append("nine")
    if k == NAME:
        flags.append("book")
        flags += labels.get((c.c, r), [])
    n = end - j
    d["strict"][n] += 1
    d["keys"].update(flags)
    d["cases"].append(
        [
            c.c,
            a,
            b,
            len(source),
            [x - left for x in ordered[1:-1]],
            k,
            r,
            j + 1,
            n,
            hexid(source),
            hexid(target),
            flags,
        ]
    )
    return True


def observe(d, k, r, w, weights, lookup, labels):
    d["paragraphs"] += 1
    for end in range(4, len(w) + 1):
        if weights[end - 4] <= 0 or weights[end - 3] <= 0:
            continue
        x = weights[end - 1]
        y = weights[end - 2]
        if min(x, y) <= 0:
            continue
        d["eligible_final_words"] += 1
        for c, a, b, e in lookup.get((x, y), ()):
            z = c.at
            prefix = c.x
            p = z.get(prefix[a] - weights[end - 3])
            if not p:
                continue
            u = z.get(prefix[p] - weights[end - 4])
            if u is None:
                continue
            seq = [e, b, a, p, u]
            j = end - 4
            good = True
            while True:
                if good:
                    good = strict(d, c, seq, k, r, w, j, end, labels)
                if not u or not j or weights[j - 1] <= 0:
                    break
                u = z.get(prefix[u] - weights[j - 1])
                if u is None:
                    break
                j -= 1
                seq.append(u)
            d["maximum"][end - j] += 1
            if e == c.n:
                d["terminal"][end - j] += 1


def earlier(d, c, k, r, w):
    z = c.x
    # The first six words precede Q112:3. Every immediate suffix.
    group = [z[6] - y for y in z[:6]]
    for i in range(len(w) - 3):
        if w[i : i + 4] == B:
            d["prefix_totals"]["main"] += 1
            if i:
                v = val(w[i - 1])
                d["prefixes"].append([k, r, i + 1, w[i - 1], v, [v - s for s in group]])
        if w[i + 1 : i + 4] != ["قبل", "كل", "شيء"]:
            continue
        target = list(map(val, w[i : i + 4]))
        d["before_totals"]["all"] += 1
        if w[i] == "كائنا":
            d["before_totals"]["same"] += 1
        for e in range(4, 7):
            j = e
            for u in reversed(target):
                j = c.at.get(z[j] - u)
                if j is None:
                    break
            if j is not None:
                d["before_totals"]["matched"] += 1


def summarize(d):
    def cumulative(hist):
        return {
            i: sum(v for n, v in hist.items() if n >= i)
            for i in range(4, max(hist, default=3) + 1)
        }

    d["all_chains"] = cumulative(d["maximum"])
    d["chapter_chains"] = cumulative(d["terminal"])
    d["distinct_hashes"] = dict(
        source=len({row[9] for row in d["cases"]}), target=len({row[10] for row in d["cases"]})
    )
    d["by_flag"] = {}
    for flag in d["keys"]:
        z = [row for row in d["cases"] if flag in row[-1]]
        d["by_flag"][flag] = [len(z), len({row[9] for row in z}), len({row[10] for row in z})]
    return d


def run(main, uth, full, cache, more, it, folder, qpath):
    h, _ = heads(folder)
    sets = title_set(h, qpath)
    end = {p: b for p, b, _, _, _ in h}
    labels = defaultdict(list)
    for kind, items in sets.items():
        for c, p in items:
            for i in range(p + 1, end[p] + 1):
                labels[c, i].append(kind)
    out = {
        "method": "An inverted index of the last two groups tests every possible span ending on a Quran verse. Maximum gives counts at the greatest target depth achieved for each pair of endpoints. All_chains includes every shorter depth >=4. Cases lists strict hits only. No source word is shared and no concatenated group is identical to its paired token. Flags can overlap. Several means at least two whole verses, several_final requires chapter end too. A record gives chapter, first and last [verse, word], length, interior cuts, target work, paragraph, word, length, source and target SHA256 prefixes and flags. By flag gives positions, distinct source and distinct target strings."
    }
    paths = (cache, more, it)
    vocabulary = set()
    for k, i, w in blocks(paths, "source"):
        vocabulary.update(map(val, w))
    vocabulary.update([val(p + "كل") for p in ("", "و", "ف", "ل", "ب", "ك")])
    vocabulary.discard(-1)
    for f, p, lab in [(main, full, "simple"), (uth, uth, "uthmani")]:
        q = load(f, p, lab)[0]
        chapters = {c: Chapter(c, w, ends) for c, w, ends, _ in collected(qrows(q))}
        out[lab] = {}
        for rule in READINGS:
            # Exact bounds for all eligible primary tokens and all tokens
            # created by this policy. Expansion adds no out-of-range items.
            possible = vocabulary.copy()
            if rule != "source":
                from remaining import R

                for _, _, w in blocks(paths, "source"):
                    if "كل" not in "".join(w):
                        continue
                    for m in R.finditer(" ".join(w)):
                        possible.add(val(m[1] + "كل"))
                        possible.add(val(m[2].replace(" ", "") if rule == "space" else "شيء"))
            possible.discard(-1)
            lookup = index(chapters, possible)
            result = defaultdict(fresh)
            for k, r, w in blocks(paths, rule):
                z = result[k[:2]]
                weights = list(map(val, w))
                assert all(v <= 0 or v in possible for v in weights)
                if k.startswith("BB") and "شيء" in w:
                    earlier(z, chapters[112], k, r, w)
                observe(z, k, r, w, weights, lookup, labels)
            out[lab][rule] = {tag: summarize(d) for tag, d in result.items()}
            print(
                lab,
                rule,
                {
                    k: (v["strict"], v["keys"]["chapter_end"], v["keys"]["several_final"])
                    for k, v in result.items()
                },
            )
            del lookup
    return out


if __name__ == "__main__":
    write(run(*sys.argv[1:9]), sys.argv[9])
