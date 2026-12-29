"""Catalogue calendar headwords without disclosing intervening predicates.
python3 -B sahar.py RAW OLDER QURAN SIMPLE BRL OUT PRIVATE
"""

import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

from heading import anthology
from thirty import KEY, canon, corp, write

FIRST = (2, 34, 60, 83, 135, 157, 180, 203, 219, 239, 265, 289, 307, 330)
BASE = "بهاء جلال جمال عظمة نور رحمة كلمات كمال اسماء عزة مشية علم قدرة قول مسائل شرف سلطان ملك علاء".split()
# The last two traditional calls do not have a single unvarying orthography.
EXTRA = "قوة امثال علو كمالات فضل منن ايات ظهورات تجليات مقامات".split()
LUT = {s: i + 1 for i, s in enumerate(BASE + EXTRA)}
HEAD = {i: s for s, i in LUT.items()}
CAL = tuple(range(1, 20))
DAWN = (1, 3, 2, 4, 5, 6, 7, 8, 9, 10, 11, 13, 12, 14, 15, 16, 17, 18, 22)
TAIL = CAL[11:18]
ALT = (13, 12) + TAIL[2:]
OTHER = lambda t: t.replace("ة", "ت")


def marked(s):
    if s.endswith("اء"):
        return [s, s[:-1] + "ئ", s[:-1] + "ؤ"]
    return [OTHER(s)]


def spellings():
    out = {}
    for s, j in LUT.items():
        for a in ("ك", "ه", "bare", "article"):
            heads = (
                [h + a for h in marked(s)]
                if len(a) == 1
                else (["ال" + s] if a == "article" else [s])
            )
            for t in heads:
                for pref in ("", "و", "ب", "وب", "ف"):
                    tok = pref + t
                    value = (j, a, pref)
                    if tok in out and out[tok] != value:
                        raise ValueError(tok, value, out[tok])
                    out[tok] = value
    return out


FORMS = spellings()


def books(raw, older, quran, simple, brl):
    yield from corp(raw, older, quran, simple)
    for k, ps, _ in anthology(brl):
        words = []
        loc = []
        for h, (label, line) in enumerate(ps, 1):
            for y in line.split():
                a = re.sub(r"[^ء-غف-يپچژگٴ]", "", canon(y))
                if a:
                    words.append(a)
                    loc.append(h)
        p = f"BR{k:03}"
        if words:
            yield p, p, "mixed", words, lambda i: loc[i]


def prayer(n):
    return bisect_right(FIRST, n) if 2 <= n < 330 else 0


def blocks(hits, gap):
    current = []
    for h in hits:
        if current and (h[0] - current[-1][0] > gap or current[-1][2] != h[2]):
            yield current
            current = []
        current.append(h)
    if current:
        yield current


def find(w, ref, p):
    return [
        (j, t[0], prayer(ref(j)) if p == KEY else 0, t[1], t[2])
        for j, u in enumerate(w)
        if (t := FORMS.get(u))
    ]


def runs(seq, pattern):
    position = {v: i for i, v in enumerate(pattern)}
    first = 0
    for i in range(1, len(seq) + 1):
        if (
            i == len(seq)
            or seq[i] not in position
            or seq[i - 1] not in position
            or position[seq[i]] != position[seq[i - 1]] + 1
        ):
            if i - first >= 3:
                yield first, i
            first = i


def seqstr(seq):
    return " ".join(map(str, seq))


def scan(p, f, w, ref, mode, hits, same, limit, out, details, queries, count):
    order = "paragraph" if same else "work"

    def keep(x):
        return x[3] == "ك" if mode == "thy" else x[4] != "ف"

    t = [x for x in hits if keep(x)]
    # Head families not accepted into a particular rank template still block.
    program = [("calendar", CAL), ("dawn", DAWN)]
    for section, items in groupby(t, lambda r: ref(r[0]) if same else 0):
        for g in blocks(items, limit):
            seq = tuple(x[1] for x in g)
            inds = [h[0] for h in g]
            pid = g[0][2]
            if mode == "thy" and not same:
                for n in range(len(seq) - 1):
                    if seq[n : n + 2] not in ((12, 13), (13, 12)):
                        continue
                    expected = TAIL if seq[n] == 12 else ALT
                    k = 0
                    while k < len(expected) and n + k < len(seq) and seq[n + k] == expected[k]:
                        k += 1
                    da = inds[n : n + min(8, len(seq) - n)]
                    queries.append(
                        [
                            p,
                            f,
                            pid,
                            ref(inds[n]),
                            inds[n] + 1,
                            seq[n],
                            k,
                            seqstr(seq[n : n + 8]),
                            seqstr(j + 1 for j in da),
                        ]
                    )
            for name, pattern in program:
                for i, k in runs(seq, pattern):
                    a, b = inds[i], inds[k - 1]
                    span = tuple(x[1] for x in g[i:k])
                    opens = seqstr(z + 1 for z in inds[i:k])
                    item = [
                        p,
                        f,
                        pid,
                        ref(a),
                        ref(b),
                        mode,
                        order,
                        name,
                        k - i,
                        span[0],
                        span[-1],
                        opens,
                        seqstr(span),
                    ]
                    out.append(item)
                    details.append(
                        item + [" ".join(w[a : b + 1]), " ".join(w[z] for z in inds[i:k])]
                    )
                    key = (p[:2], mode, order, name)
                    count[key]["n"] += 1
                    count[key]["longest"] = max(count[key]["longest"], k - i)
                    count[key]["works"].add(p)
                    count[key]["families"].add(f)


def main(raw, older, quran, simple, brl, out, priv):
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    found = []
    details = []
    queries = []
    count = defaultdict(lambda: dict(n=0, longest=0, works=set(), families=set()))
    panels = Counter()
    cached = []
    lone = []
    for p, f, l, w, ref in books(raw, older, quran, simple, brl):
        panels[p[:2]] += 1
        if p == KEY:
            for j, t in enumerate(w):
                cached.append([ref(j), j + 1, t])
        h = find(w, ref, p)
        if p == KEY:
            for j, t, b, a, pref in h:
                lone.append([ref(j), b, j + 1, t, w[j], a, pref])
        if len(h) < 2:
            continue
        for key, lim in [("thy", 30), ("wide", 19)]:
            for same in (True, False):
                scan(p, f, w, ref, key, h, same, lim, found, details, queries, count)
    cols = (
        "work family prayer paragraph end mode boundary template length first last indices sequence"
    )
    write(out, "sahar-runs", cols, sorted(found))
    write(priv, "sahar-contents", cols + " span heads", sorted(details))
    write(
        out,
        "sahar-pairs",
        "work family prayer paragraph start first length sequence indices",
        sorted(queries),
    )
    write(priv, "sahar-book", "paragraph place word", cached)
    write(priv, "sahar-heads", "paragraph prayer place id word suffix prefix", lone)
    write(out, "sahar-panels", "panel works", sorted(panels.items()))
    summary = []
    for p in sorted(panels):
        for a in ("thy", "wide"):
            for b in ("paragraph", "work"):
                for c in ("calendar", "dawn"):
                    r = count[p, a, b, c]
                    summary.append(
                        [p, a, b, c, r["n"], len(r["works"]), len(r["families"]), r["longest"]]
                    )
    write(out, "sahar-summary", "author mode boundary order runs works families max", summary)
    # Retain rows only if an actual form existed at every asserted position.
    assert panels["BR"] > 850
    assert any(
        r[0] == KEY and r[2] == 12 and r[3] == 302 and r[5] == "wide" and r[8] == 19 for r in found
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
