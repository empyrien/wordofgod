"""Character and word boundaries for the last nineteen letters of sura 112.
One length for one fixed spelling. Use all near tolerances only as diagnostics.
"""

import sys
from collections import Counter, defaultdict
from itertools import groupby
from hashlib import sha256
from bisect import bisect_right
from stage import read
from kawthar import load, groups, data, repeat
from balance_score import openiti
from positions import val
from circle_text import conjunctions
from number_lookup import write

LAST = "يولد ولم يكن له كفوا احد"
LAST19 = LAST.replace(" ", "")
assert len(LAST19) == 19 and val(LAST19) == 361


def panels(cache, more, it):
    for source in (read(cache), read(more), openiti(it)):
        for k, i, t in source:
            yield k, i, conjunctions(t).split()


def qrows(q):
    for tag, w in q.items():
        n, i = tag.split(".")
        yield int(n), int(i), w


def collected(raw):
    seen = set()
    for k, b in groupby(raw, key=lambda r: r[0]):
        assert k not in seen
        seen.add(k)
        nums = []
        offsets = []
        words = []
        for _, i, w in b:
            if not w:
                continue
            nums.append(i)
            offsets.append(len(words))
            words += w

        def at(j):
            p = bisect_right(offsets, j) - 1
            return nums[p], j + 1 - offsets[p]

        yield k, words, offsets[1:] + [len(words)], at


def field():
    return dict(
        rows=0,
        words=0,
        invalid=0,
        eligible=Counter(),
        near_bins=defaultdict(Counter),
        exact_total=Counter(),
        distinct=set(),
        flags=Counter(),
        split=Counter(),
        samples=[],
        ends=[],
        other=[],
    )


def hexid(w):
    return sha256(" ".join(w).encode()).hexdigest()[:16]


def count(rec, k, w, ends, at, ws=None, ls=None):
    a = list(map(val, w)) if ws is None else ws
    l = list(map(len, w)) if ls is None else ls
    rec["rows"] += len(ends)
    rec["words"] += len(w)
    rec["invalid"] += sum(x < 1 for x in a)
    ending = set(ends)
    # Check ALL contiguous spans totaling 361. For the side band of sums
    # (356..366) keep only lengths 14..24, and record equal-length opportunities
    # even for large sums. Include internal paragraph and verse boundaries.
    histogram = rec["near_bins"]
    choices = rec["eligible"]
    n = len(w)
    for i in range(n):
        total = letters = 0
        cut = None
        for z in range(i, n):
            if a[z] < 1:
                break
            total += a[z]
            letters += l[z]
            if total == 50:
                cut = z + 1
            if total > 366 and letters > 24:
                break
            if 14 <= letters <= 24:
                choices[letters] += 1
                if 356 <= total <= 366:
                    histogram[letters][total] += 1
            if total != 361:
                continue
            j = z + 1
            rec["exact_total"][letters] += 1
            if cut is not None:
                rec["split"][letters] += 1
                if len(rec["other"]) < 20:
                    rec["other"].append([k, at(i), cut - i, j - cut, letters, hexid(w[i:j])])
            if letters != 19:
                continue
            key = hexid(w[i:j])
            rec["distinct"].add(key)
            first, last = at(i), at(z)
            end = ["all"]
            if i == 0 or i in ending:
                end.append("start_unit")
            if j in ending:
                end.append("end_unit")
            if j == n:
                end.append("end_work")
            if first[0] != last[0]:
                end.append("internal_boundary")
            if j - i == 6:
                end.append("six_words")
            if cut is not None:
                end.append("split")
            if cut == i + 1 and l[i] == 4:
                end.append("4_letters_then_15")
            if "".join(w[i:j]) == LAST19:
                end.append("same_letters")
            if " ".join(w[i:j]) == LAST:
                end.append("same_spacing")
            rec["flags"].update(end)
            sample = [k, first, last, key, end[1:]]
            if len(rec["samples"]) < 50:
                rec["samples"].append(sample)
            if j in ending or cut is not None:
                rec["ends"].append(sample)


def finish(d):
    d["distinct"] = len(d["distinct"])
    return d


def run(main, uth, full, cache, more, it):
    out = {
        "details": "No spans across works. Unit is verse or inventory paragraph. First and last are [unit,word] one-based. Split gives sums 50 + 311 with a word boundary. Length means letters after normalization. Other shows up to 20 splits [id, first, width 1, width 2, length, hash]. SHA-256 prefix of space-separated words."
    }
    for f, p, kind in [(main, full, "simple"), (uth, uth, "uthmani")]:
        q, r = load(f, p, kind)
        out[kind] = {}
        for spelling, seat, rule in [
            ("written", False, "written"),
            ("hamza", True, "written"),
            ("shadda", False, "all"),
            ("lexical", False, "lexical"),
        ]:
            g = groups(data(q, r, seat, rule))
            lens = groups(
                {
                    k: [len(a) + len(repeat(a, b, rule)) for a, b in zip(w, r[k])]
                    for k, w in q.items()
                }
            )
            d = field()
            for c, w, e, at in collected(qrows(q)):
                count(d, c, w, e, at, g[c], lens[c])
            d["last6_112"] = [sum(g[112][-6:]), sum(lens[112][-6:])]
            out[kind][spelling] = finish(d)
    sets = defaultdict(field)
    for k, w, ends, at in collected(panels(cache, more, it)):
        count(sets[k[:2]], k, w, ends, at)
    out["inventory"] = {k: finish(v) for k, v in sets.items()}
    return out


if __name__ == "__main__":
    write(run(*sys.argv[1:7]), sys.argv[7])
