"""Allow every spelling-equivalent location of the Persian words; search from the middle."""
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
import sys

from after import ab, inv, save, string, phrase, h
from first_scan import inputs
from lists import texts, next_six
from whole_editions import library

PIN = "BH00002"
ORIGINAL = (1313,1319,1584,1590,1703,1709,2049,2055,2119)
CASES = {5: ORIGINAL[4:], 6: ORIGINAL[2:8], 7: ORIGINAL[2:], 9: ORIGINAL}


def reach(allowed, alphabet):
    """DP even for hypothetical letter streams, prior to checking the actual archives."""
    active = set(allowed[0])
    yield len(active)
    for slot in allowed[1:]:
        active = {x+step for x in active for step in alphabet if step > 0 and x+step in slot}
        yield len(active)


def address(values, index, first):
    """Find the one possible lead using all immediately preceding positive values."""
    total = 0
    for i in range(index-1, -1, -1):
        if values[i] <= 0:
            break
        total += values[i]
        if total >= first:
            return i+1 if total == first else ""
    return ""


def around(values, mid, left, starts, ends):
    """Expand from an occurrence of the two central words at a permissible distance."""
    forward = [left]
    for j, acceptable in enumerate(ends):
        if mid+j >= len(values) or values[mid+j] <= 0:
            break
        p = forward[-1] + values[mid+j]
        if p not in acceptable:
            break
        forward.append(p)
    if len(forward) < 4:
        return
    backward = []
    right = left
    for j, acceptable in enumerate(starts, 1):
        if mid < j or values[mid-j] <= 0:
            break
        right -= values[mid-j]
        if right not in acceptable:
            break
        backward.append(right)
    for n, positions in CASES.items():
        a = positions.index(1703)
        b = n-a
        if len(backward) >= a and len(forward) >= b:
            yield n, mid-a, tuple(reversed(backward[:a])) + tuple(forward[:b])


def record(book, edition, pin, ends, values, n, i, positions):
    start = address(values, i, positions[0])
    hit = dict(case=n, unit="word", source=pin, index=i+1, positions=string(positions), start=start)
    j = i+n-1
    trailing = values[j:j+18]
    tail = []
    end = "ok"
    for k in range(0,18,6):
        added, end = next_six(trailing[k:k+6], tail[-1] if tail else positions[-1], len(book))
        tail.extend(added)
        if end != "ok":
            break
    before = tuple(accumulate(values[start-1:i])) if start else ()
    assert not start or before[-1] == positions[0]
    assert tuple(accumulate(values[i:j],initial=positions[0])) == positions
    all_positions = before[:-1] + positions + tuple(tail)
    identical = phrase(book, positions) == phrase(book, CASES[n])
    norm = lambda words: inv.normalize(phrase(words, all_positions))
    par = bisect_right(ends, i)
    detail = dict(hit, first_gap_paragraph=par+1,
                  first_gap_word=i+1-(ends[par-1] if par else 0),
                  known_positions=int(positions==CASES[n]), same_spelling=int(identical),
                  direct=int(start == i), lead=string(before[:-1]), steps=string(values[i:j]),
                  after=string(trailing[:len(tail)]), follow=string(tail), stop=end,
                  library_matches=int(norm(edition) == norm(book)),
                  digest=h(phrase(book, all_positions)))
    return hit, detail


def run(raw, volumes, out):
    book = texts(raw)["fa1"]
    edition = next(w for code,w,_ in library(volumes) if code == "fa1")
    assert len(book) == len(edition) and inv.normalize(string(book)) == inv.normalize(string(edition))
    norm = [inv.normalize(word) for word in book]
    locations = defaultdict(set)
    for i, t in enumerate(norm, 1):
        locations[t].add(i)
    allowed = {p:locations[norm[p-1]] for p in ORIGINAL}
    feasibility = []
    for n, p in CASES.items():
        counts = list(reach([allowed[i] for i in p], set(ab.values())))
        assert counts[-1] == 0, "Some letter sequences possible. Scan the source letters too."
        feasibility.append(dict(case=n, locations=string([len(allowed[i]) for i in p]),
                                reachable_by_letter=string(counts)))
    anchor = defaultdict(list)
    for x in sorted(allowed[1703]):
        for y in sorted(allowed[1709]):
            if y > x:
                anchor[y-x].append(x)
    left = [allowed[q] for q in ORIGINAL[:4][::-1]]
    right = [allowed[q] for q in ORIGINAL[5:]]
    rows = []
    coverage = defaultdict(Counter)
    for pin, family, ends, stops, streams in inputs(raw):
        if family == PIN:
            continue
        values = streams["word"]
        c = coverage[pin[:2]]
        c["records"] += 1
        c["tokens"] += len(values)
        c["letters"] += len(streams["letter"])
        for mid, gap in enumerate(values):
            for x in anchor.get(gap, ()):
                c["anchors"] += 1
                for n, i, p in around(values, mid, x, left, right):
                    rows.append(record(book, edition, pin, ends, values, n, i, p))
    assert sum(c["records"] for c in coverage.values()) == 12311
    rows.sort(key=lambda z:tuple(z[0][f] for f in ("case","unit","source","index","positions")))
    out.mkdir()
    save(out/"letters.csv", feasibility)
    save(out/"coverage.csv", [dict(author=author, **c) for author,c in sorted(coverage.items())])
    save(out/"expected.csv", [x for x,y in rows], ("case","unit","source","index","positions","start"))
    save(out/"sites.csv", [y for x,y in rows])
    print("Eligible internal matches", len(rows), flush=True)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
