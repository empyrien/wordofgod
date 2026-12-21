"""Form-first lists. Compare orders in the absence of preselected names."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import chain
import re
import sys
from directions import DOWN, UP, BACK, DOT
from crossed import INVERT
from voice import all_works
from sources import save, table
from school import samples


@dataclass(frozen=True)
class Group:
    family: str
    frame: str
    start: int
    end: int
    ps: tuple
    terms: tuple
    parent: int

    def distinct(self):
        return len(set(self.terms)) == len(self.terms)

    def same_type(self, other):
        return self.family == other.family


def waw(w):
    """Maximal eligible chains. مع and ثم do not link two items."""
    series = []
    for i, t in enumerate(w):
        if t == "و":
            continue
        link = i > 0 and w[i - 1] == "و"
        if not link and len(t) >= 4 and t.startswith("و"):
            t = t[1:]
            link = True
        if series and (not link or len(t) < 3 or i - series[-1][0] > 1 + int(w[i - 1] == "و")):
            if len(series) > 1:
                yield series
            series = []
        if len(t) >= 3:
            series.append((i, t))
    if len(series) > 1:
        yield series


def wlist(w):
    for z in waw(w):
        n = len(z)
        for length in range(2, min(5, n) + 1):
            for q in range(n - length + 1):
                ps, terms = zip(*z[q : q + length])
                yield Group("waw", "-", ps[0], ps[-1], ps, terms, n)


def marker(t):
    return t[1:] if len(t) >= 3 and t[0] == "و" else t


def framed(w):
    # A marker occurrence without an eligible partner breaks a run.
    # Re-use of a marker as its own partner is visible in the output.
    ids = [i for i, t in enumerate(w) if t != "و"]
    chains = {}

    def forms(k, positions):
        for inc, label in ((1, "before"), (-1, "after")):
            start = 0
            for j in range(len(positions) + 1):
                if j < len(positions):
                    p = positions[j] + inc
                    if 0 <= p < len(ids) and len(w[ids[p]]) >= 3:
                        continue
                if j - start >= 2:
                    ks = positions[start:j]
                    ps = tuple(ids[z + inc] for z in ks)
                    yield Group(
                        label,
                        k,
                        min(ps[0], ids[ks[0]]),
                        max(ps[-1], ids[ks[-1]]),
                        ps,
                        tuple(w[q] for q in ps),
                        len(ks),
                    )
                start = j + 1

    for j, p in enumerate(ids):
        t = marker(w[p])
        if len(t) < 2:
            continue
        if t not in chains:
            chains[t] = [j]
            continue
        z = chains[t]
        if j - z[-1] > 6:
            if len(z) > 1:
                yield from forms(t, z)
            z.clear()
        z.append(j)
    for k, z in chains.items():
        if len(z) > 1:
            yield from forms(k, z)


def flags(w, a, b):
    mid = w[a.end + 1 : b.start]
    left = w[max(0, a.start - 100) : a.end + 1]
    q = []
    up = [j for j, t in enumerate(mid) if UP.search(t)]
    if up:
        q.append("ascent")
        if any(DOWN.search(t) for t in chain(left, mid[: up[-1]])):
            q.append("both")
    if any(BACK.search(t) for t in mid):
        q.append("return")
    if any(INVERT.fullmatch(t) for t in mid):
        q.append("reversal")
    if any(t in ("بالعكس", "وبالعكس", "فبالعكس") for t in mid):
        q.append("converse")
    if any(DOT.fullmatch(t) for t in mid):
        q.append("dot")
    if any("هندس" in t for t in mid) and any("رقم" in t or "رقوم" in t for t in mid):
        q.append("geometry")
    if any("ابجد" in t for t in mid):
        q.append("abjad")
    if any(re.search("كمل|كمال|تمام|اتم|يتم|اكمل|تمت", t) for t in mid):
        q.append("complete")
    return q


def primary(r):
    return r.parent == len(r.terms)


def code(y):
    return len(y.terms), y.family, y.frame, y.ps


def gather(x, items, rule, rows, cnt):
    ls = sorted(items, key=lambda r: (r.start, r.end, code(r)))
    prefixes = defaultdict(list)
    matches = defaultdict(list)
    for item in ls:
        ts = item.terms
        if len(ts) >= 3 and item.distinct():
            matches[item.family, tuple(sorted(ts))].append(item)
        for n in range(2, min(4, len(ts)) + 1):
            prefixes[item.family, ts[:n]].append(item)
    for a in ls:
        n = len(a.terms)
        if n not in (3, 4, 5) or not a.distinct():
            continue
        family = a.family
        c = cnt[x.author + "/" + rule + "/" + family + "/" + str(n)]
        c["all"] += 1
        t = a.terms
        for b in matches[family, tuple(sorted(t))]:
            if b.start <= a.end:
                continue
            gap = b.start - a.end
            if gap > 1000:
                break
            z = "".join(str(t.index(v) + 1) for v in b.terms)
            rev = z == "54321"[-n:]
            eq = z == "12345"[:n]
            desc = flags(x.w, a, b)
            predict = "both" in desc or "converse" in desc
            for limit in (100, 250, 1000):
                if gap <= limit:
                    c[f"{limit}/{z}"] += 1
            rows["orders"].append(
                [
                    x.key,
                    rule,
                    family,
                    n,
                    x.refs(a.ps),
                    x.refs(b.ps),
                    a.frame,
                    b.frame,
                    gap,
                    a.parent,
                    b.parent,
                    z,
                    " ".join(desc),
                    int(predict),
                    int(rev if predict else eq),
                    " ".join(t),
                    " ".join(b.terms),
                ]
            )
            break
        # In a maximal list, do not require the fourth slot even exists.
        # In a sliding chain, prefer the longest window at the same start.
        found = prefixes[family, t[:0:-1]]
        candidates = (b for b in found if 0 < b.start - a.end <= 250)
        b = min(candidates, key=lambda r: (r.start, -len(r.terms), r.end, code(r)), default=None)
        if b is not None:
            last = b.terms[n - 1] if len(b.terms) >= n else "-"
            c["partial"] += 1
            c["right"] += int(last == t[0])
            c["ended"] += int(last == "-")
            rows["ends"].append(
                [
                    x.key,
                    rule,
                    family,
                    n,
                    x.refs(a.ps),
                    x.refs(b.ps[:n]),
                    a.frame,
                    b.frame,
                    b.start - a.end,
                    t[0],
                    last,
                    int(last == t[0]),
                    " ".join(flags(x.w, a, b)),
                    " ".join(t),
                    " ".join(b.terms[:n]),
                ]
            )


def main(path, extra, simple, earlier, schoolpath):
    counts = defaultdict(Counter)
    rows = defaultdict(list)
    for x in chain(all_works(path, extra, simple, earlier), samples(schoolpath)):
        if len(x.w) < 5:
            continue
        ws = list(wlist(x.w))
        gather(x, chain((r for r in ws if primary(r)), framed(x.w)), "maximal", rows, counts)
        gather(x, ws, "windows", rows, counts)
    save("anylist.json", counts)
    table(
        "any-orders.csv.gz",
        "id rule type length first second marker1 marker2 gap size1 size2 order cues flip correct words result",
        rows["orders"],
    )
    table(
        "any-ends.csv",
        "id rule type length first second marker1 marker2 gap guess last correct cues words result",
        rows["ends"],
    )
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
