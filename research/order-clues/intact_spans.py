"""Extract interrupted phrases without a dictionary, score or projected reading.
All saved positions 1-based, ends inclusive. Internal spans are half-open.
"""

from bisect import bisect_left, bisect_right
from read_streams import family
from verbs import rows
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, groupby
import random
import sys

import gzip
import json
from pathlib import Path


def payload(doc):
    return (json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


def save(obj, path):
    with (
        open(path, "wb") as f,
        gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0, compresslevel=6) as fh,
    ):
        fh.write(payload(obj))


def load(name):
    return json.loads(gzip.decompress(Path(__file__).with_name(name).read_bytes()))


STRANDS = ("BB", "BH", "AB", "IT")
REQUIRE = {2: 2, 1: 4}


def cuts(words, paragraph_starts, w, by_frame=False):
    # Pack identical, disjoint flanking strings in either direction.
    k = 2 * w
    hits = defaultdict(list)
    for lo, hi in zip(paragraph_starts, paragraph_starts[1:]):
        for s in range(lo, hi - k + 1):
            hits[words[s : s + k]].append(s)
    packed = {}
    need = REQUIRE[w]
    for tag, starts in hits.items():
        if len(starts) < need:
            continue
        front = []
        back = []
        for s in starts:
            if not front or s - front[-1] >= k:
                front.append(s)
        if len(front) < need:
            continue
        for s in reversed(starts):
            if not back or back[-1] - s >= k:
                back.append(s)
        assert len(front) == len(back)
        packed[tag] = (front, back[::-1])
    del hits
    # Positions falling on the left and right of a full gapped example can
    # be packed independently. No intact position can touch the gapped example.
    if not packed:
        return ({} if by_frame else []), 0
    groups = defaultdict(list)
    out = []
    count = 0
    for lo, hi in zip(paragraph_starts, paragraph_starts[1:]):
        for b in range(lo + w + 1, hi - w + 1):
            last = words[b : b + w]
            for a in range(max(lo + w, b - 6), b):
                tag = words[a - w : a] + last
                if tag not in packed:
                    continue
                front, back = packed[tag]
                n = bisect_right(front, a - w - k) + len(back) - bisect_left(back, b + w)
                if n >= need:
                    count += 1
                    if by_frame:
                        out = groups[tag]
                    if not out or a > out[-1][1]:
                        out.append((a, b))
    return (dict(groups) if by_frame else out), count


def direct(words, ps, w):
    # Short-case reference. Try explicit sets of intact, nonintersecting spans.
    options = []
    k = 2 * w
    for l, h in zip(ps, ps[1:]):
        for a in range(l + w, h - w):
            for b in range(a + 1, min(h - w, a + 6) + 1):
                t = words[a - w : a] + words[b : b + w]
                pool = [
                    x
                    for u, v in zip(ps, ps[1:])
                    for x in range(u, v - k + 1)
                    if (x + k <= a - w or x >= b + w) and words[x : x + k] == t
                ]
                if any(
                    all(y >= x + k for x, y in zip(p, p[1:]))
                    for p in combinations(pool, REQUIRE[w])
                ):
                    options.append((b, a))
    keep = []
    for b, a in sorted(options):
        if not keep or a > keep[-1][1]:
            keep.append((a, b))
    return keep, len(options)


def check():
    rng = random.Random(103617)
    n = 0
    tests = [
        ("abxycdabcdabcd", [0, 6, 10, 14], 2),
        ("abxycdabcdabcd", [0, 7, 11, 14], 2),
        ("ababababaqqb", [0, 12], 1),
        ("aaaaaaaaaaaaa", [0, 13], 1),
    ]
    for _ in range(1200):
        t = rng.randint(9, 27)
        seq = "".join(rng.choices(rng.choice(["a", "ab", "abbc", "abcd"]), k=t))
        ps = sorted(set([0, t] + [rng.randrange(1, t) for _ in range(rng.randint(0, 3))]))
        tests.extend((seq, ps, w) for w in REQUIRE)
    successes = 0
    for s, ps, w in tests:
        c = cuts(tuple(s), ps, w)
        assert direct(tuple(s), ps, w) == c
        n += 1
        successes += bool(c[0])
    assert cuts(tuple(tests[0][0]), tests[0][1], 2) == ([(2, 4)], 1)
    assert not cuts(tuple(tests[1][0]), tests[1][1], 2)[0]
    return dict(cases=n, cases_with_pieces=successes)


def library(paths, only=None):
    done = set()
    for k, items in groupby(rows(*paths), key=lambda r: r[1]):
        if only is not None and k not in only:
            continue
        assert k not in done
        done.add(k)
        ps = [0]
        words = []
        numbers = []
        for _, _, i, para in items:
            words.extend(para)
            ps.append(len(words))
            numbers.append(i)
        yield k, tuple(words), ps, numbers


def canonical(paths):
    report = {}
    for w in REQUIRE:
        for strand in STRANDS:
            report[str(w) + strand] = dict(
                records=0,
                tokens=0,
                eligible=0,
                alternatives=0,
                pieces=0,
                records_with_any=0,
                chosen=[],
                other_eligible=[],
            )
    for k, words, ps, np in library(paths):
        for w in REQUIRE:
            q = report[str(w) + k[:2]]
            q["records"] += 1
            q["tokens"] += len(words)
            kept, count = cuts(words, ps, w)
            q["alternatives"] += count
            q["pieces"] += len(kept)
            q["records_with_any"] += int(bool(kept))
            if len(kept) < 6:
                continue
            q["eligible"] += 1
            positions = []
            for a, b in kept:
                i = bisect_right(ps, a) - 1
                assert a - w >= ps[i] and b + w <= ps[i + 1]
                positions.append([a + 1, b, np[i], a - ps[i] + 1])
            q["chosen"].append(
                dict(
                    pin=k,
                    family=family(k),
                    blocks=len(kept) // 6,
                    locations=positions,
                    sha256=sha256(
                        " | ".join(" ".join(words[i:j]) for i, j in kept).encode()
                    ).hexdigest(),
                )
            )
    for q in report.values():
        seen = set()
        chosen = []
        for r in sorted(q["chosen"], key=lambda r: r["pin"]):
            if r["family"] in seen:
                q["other_eligible"].append(
                    dict(pin=r["pin"], family=r["family"], pieces=len(r["locations"]))
                )
            else:
                chosen.append(r)
                seen.add(r["family"])
        q["chosen"] = chosen
        q["families"] = len(chosen)
        q["blocks"] = sum(r["blocks"] for r in chosen)
        q["leftovers"] = sum(len(r["locations"]) % 6 for r in chosen)
        q["selected_pieces"] = 6 * q["blocks"] + q["leftovers"]
        q["lengths"] = dict(
            sorted(Counter(b - a + 1 for r in chosen for a, b, _, _ in r["locations"]).items())
        )
    return report


def fetch(paths, panels):
    want = {r["pin"] for q in panels.values() for r in q["chosen"]}
    found = {}
    for k, words, ps, np in library(paths, want):
        found[k] = words
    assert set(found) == want
    return found


def load_pieces(r, words):
    v = [words[a - 1 : b] for a, b, _, _ in r["locations"]]
    assert sha256(" | ".join(" ".join(p) for p in v).encode()).hexdigest() == r["sha256"]
    return v


def show(paths, k, w, first=1, total=0):
    for pin, words, ps, np in library(paths, {k}):
        spans, count = cuts(words, ps, w)
        print(pin, "possible", count, "selected", len(spans))
        assert first >= 1 and total >= 0
        for j, (a, b) in enumerate(spans, 1):
            if j < first or (total and j >= first + total):
                continue
            i = bisect_right(ps, a) - 1
            print(j, a + 1, b, str(np[i]) + ":" + str(a - ps[i] + 1), " ".join(words[a:b]))
        return
    raise ValueError(k)


if __name__ == "__main__":
    if sys.argv[4] == "show":
        show(sys.argv[1:4], sys.argv[5], *map(int, sys.argv[6:]))
    else:
        save(dict(check=check(), panels=canonical(sys.argv[1:4])), sys.argv[4])
