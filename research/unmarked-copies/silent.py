#!/usr/bin/env python3
"""When a short work stands whole inside a longer one, do the next words belong to it?

python3 -B silent.py --check                      toy check, needs no data
python3 -B silent.py RAW OUT                      first pass, split 4 withheld
python3 -B silent.py RAW OUT2 OUT/summary.json    split 4, only after SUPPORT

Standard library, Python 3.9+. Writes coordinates and counts, never the text.
"""
import csv
import hashlib
import json
import math
import os
import random
import re
import sys
import unicodedata
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import lru_cache

# Fixed before any run. Changing one of these makes a different experiment.
S_MIN, S_MAX = 40, 600        # words in a short work
HOST_EXTRA = 100              # host has 2x the short work and 100 words more
G = 8                         # words in an anchor
HEAD = (0, 4, 8, 12)          # anchor offsets, so a heading of 12 words may differ
OWNERS = 500                  # opening anchors shared by more short works are dropped
COVER = 0.90                  # share of the short work found in order in the host
PRE = 20                      # host words required before the short work
NEXT = 12                     # following words used to look for a third work
LEFT = 8                      # words before the join that the third work must share
LOOK, CLOSE = 12, 3           # windows searched for an announcement
FORMULA = 10                  # following words found in more works are a formula
OUT_MIN = 40                  # words a third work must have of its own
OUT_SHARE, OUT_SHARED = 0.10, 40   # most it may share with the host elsewhere
RUN, STRIDE, COMMON = 30, 40, 30   # ordinary stops: shared run, sampling, formula cap
STOP_CAP = 1000               # ordinary stops kept per author
GAP = 12                      # a second short work must begin this soon
UNITS, HITS, RATIO, P_MAX = 20, 5, 2.0, 0.01
PLANTS, RECALL = 20, 0.80
SEALED, SEED = 4, 25
PANELS = ("BB", "BH", "AB")
EXPOSED = set("BH00018 BH00085 BH00383 BH01084 BH04461 BH08825 BH00038 BH01109 "
              "AB00003".split())

PIN = re.compile(r"\b(?:BB|BH|AB)\d{5}\b")
PRAYER = re.compile(r"\bprayer|supplicat|mun[aá]j[aá]t", re.I)
FOLD = str.maketrans({"ٱ": "ا", "ى": "ي", "ی": "ي",
                      "ک": "ك", "ة": "ه", "ە": "ه",
                      "ء": "ا", "ـ": None, "‌": None, "‍": None})


def fold(word):
    word = unicodedata.normalize("NFKD", word)
    return "".join(c for c in word if not unicodedata.combining(c)).translate(FOLD)


# Words that introduce a quotation. They only set cases aside, never select them.
STRONG = {fold(w) for w in """قال قوله يقول قلنا قلت نزل نزلت نزلنا نزلناه انزل انزلت
انزلنا انزلناه نازل نازله كتبنا كتبناه ارسلنا ارسلناه مرقوم اقرا اقرء اقرئوا يقرا يقرء
تقرا تقرء تلاوت قرائت بخوان بخوانيد بخوانند دعا دعاء الدعا الدعاء مناجات مناجاة المناجاة
صورة صورت صورته سواد نسخه فرمود فرموده فرمودند فرمايد فرمايند ميفرمايد ميفرمايند""".split()}
NEAR = {fold(w) for w in "قل قولوا بگو بگوئيد بگوييد هذا هذه اين ذكر لوح".split()}


class Work:
    __slots__ = ("pin", "fam", "panel", "split", "ends", "tok", "raw", "extract",
                 "links", "prayer", "coords", "known")

    def __init__(self, pin, fam, panel, split, ends, tok):
        self.pin, self.fam, self.panel, self.split = pin, fam, panel, split
        self.ends, self.tok, self.raw = ends, tok, tok.tobytes()
        self.extract, self.links, self.prayer = False, frozenset(), False
        self.coords, self.known = True, None


def gram(w, i, n):
    return w.raw[4 * i:4 * (i + n)]


def grams(w):
    return {w.raw[i:i + 4 * G] for i in range(0, len(w.raw) - 4 * G + 1, 4)}


def at(w, i):
    """Paragraph:word, both from 1."""
    if not 0 <= i < len(w.tok):
        return ""
    p = bisect_right(w.ends, i)
    return "%d:%d" % (p + 1, i - (w.ends[p - 1] if p else 0) + 1)


def run(a, i, b, j, step, cap):
    n = 0
    while n < cap and 0 <= i < len(a) and 0 <= j < len(b) and a[i] == b[j]:
        n, i, j = n + 1, i + step, j + step
    return n


SKIPS = sorted(((x, y) for x in range(4) for y in range(4) if x or y), key=sum)


def reach(a, i, b, j, cap):
    """End in a of an agreement that may skip up to three words and resume for four."""
    first = i
    while i - first < cap:
        n = run(a, i, b, j, 1, cap)
        i, j = i + n, j + n
        for x, y in SKIPS:
            if run(a, i + x, b, j + y, 1, 4) == 4:
                i, j = i + x, j + y
                break
        else:
            break
    return min(i, first + cap)


def apart(w, net, lo, hi):
    """Is w a separate work once the shared stretch lo..hi is set aside?"""
    lo, hi = max(lo, 0), min(hi, len(w.tok))
    if lo + len(w.tok) - hi < OUT_MIN:
        return False
    spots = list(range(0, lo - G + 1)) + list(range(hi, len(w.tok) - G + 1))
    shared = sum(gram(w, i, G) in net for i in spots)
    return shared <= min(OUT_SHARED, OUT_SHARE * len(spots))


def linked(a, b):
    return a.pin in b.links or b.pin in a.links


def exposed(w, ctx):
    if w.known is None:
        g = grams(w)
        w.known = (w.pin in EXPOSED or w.fam in ctx["fams"]
                   or bool(g) and 2 * len(g & ctx["grams"]) >= len(g))
    return w.known


def scan(works, keys, n):
    hits, size = defaultdict(list), 4 * n
    for t, w in enumerate(works):
        raw = w.raw
        for i in range(0, len(raw) - size + 1, 4):
            k = raw[i:i + size]
            if k in keys:
                hits[k].append((t, i >> 2))
    return hits


def row(kind, src, host, start, end, skip, cover):
    return {"kind": kind, "src": src, "host": host, "start": start, "end": end,
            "len": end - start, "skip": skip, "cover": cover, "state": "", "silent": 0,
            "cue": 0, "result": "none", "others": 0, "cross": 0, "third": None,
            "third_at": 0, "left": 0, "right": 0, "next": None}


def seam(r, works):
    return gram(works[r["host"]], r["end"] - LEFT, LEFT + NEXT)


def tag(r, works):
    """An order that ignores the outcome."""
    place = "%s:%d" % (works[r["host"]].pin, r["end"])
    return hashlib.sha256(seam(r, works) + place.encode()).hexdigest()


def embeddings(works):
    """Short works found whole in a longer work by the same author."""
    heads, tails = defaultdict(list), defaultdict(list)
    for s, w in enumerate(works):
        if S_MIN <= len(w.tok) <= S_MAX:
            for o in HEAD:
                heads[gram(w, o, G)].append((s, o))
            tails[gram(w, len(w.tok) - G, G)].append(s)
    for k in [k for k, v in heads.items() if len(v) > OWNERS]:
        del heads[k]
    found = []
    for h, host in enumerate(works):
        size, raw = len(host.tok), host.raw
        if size < S_MIN + HOST_EXTRA:
            continue
        starts, stops = defaultdict(list), []
        for i in range(0, len(raw) - 4 * G + 1, 4):
            k = raw[i:i + 4 * G]
            if k in heads:
                for s, o in heads[k]:
                    starts[s].append((i >> 2, o))
            if k in tails:
                stops.append((k, (i >> 2) + G))
        for k, e in stops:
            for s in tails[k]:
                if s == h or s not in starts:
                    continue
                src = works[s]
                n = len(src.tok)
                if src.panel != host.panel or size < max(2 * n, n + HOST_EXTRA):
                    continue
                fits = [(abs((e - p) - (n - o)), o, p) for p, o in starts[s] if p < e]
                fits = [f for f in fits if f[0] <= max(5, n // 10)]
                if not fits:
                    continue
                _, o, p = min(fits)
                a, b = list(src.tok[o:]), list(host.tok[p:e])
                cover = 1.0 if a == b else sum(
                    m.size for m in SequenceMatcher(None, a, b, False).get_matching_blocks()
                ) / len(a)
                if cover >= COVER:
                    found.append(row("embed", s, h, p, e, o, cover))
    return found


def screen(r, works, ctx):
    s, h = works[r["src"]], works[r["host"]]
    before = h.tok[max(0, r["start"] - LOOK):r["start"]]
    told = (any(t in ctx["strong"] for t in before)
            or any(t in ctx["near"] for t in before[-CLOSE:]))
    r["silent"] = int(not told)
    r["cue"] = int(any(t in ctx["strong"] for t in h.tok[r["end"]:r["end"] + CLOSE]))
    if exposed(s, ctx) or exposed(h, ctx):
        return "exposed"
    if s.extract or linked(s, h):
        return "editorial"
    if r["start"] < PRE:
        return "opening"
    if r["end"] + NEXT > len(h.tok):
        return "closing"
    return "announced" if told else "eligible"


def chain(rows, works):
    """Does another complete short work begin where this one ends?"""
    by_host = defaultdict(list)
    for r in rows:
        by_host[r["host"]].append(r)
    for r in rows:
        near = [q for q in by_host[r["host"]] if q["src"] != r["src"]
                and r["end"] <= q["start"] <= r["end"] + GAP
                and not works[q["src"]].extract]
        if near:
            q = min(near, key=lambda q: (q["start"], -q["len"], q["src"]))
            r["next"] = (q["src"], q["start"])


def ordinary(works, ctx, nets, taken, only):
    """Places where two longer works agree for 30 words or more, then part for good."""
    size, keys, rows = S_MIN + HOST_EXTRA, {}, {}
    for x, w in enumerate(works):
        if len(w.tok) >= size and (only is None or w.split == only):
            for i in range(STRIDE, len(w.tok) - G + 1, STRIDE):
                keys.setdefault(gram(w, i, G), (x, i))
    for k, places in scan(works, keys, G).items():
        if len(places) > COMMON:
            continue
        x, i = keys[k]
        a = works[x]
        for h, j in places:
            b = works[h]
            if h == x or a.panel != b.panel or len(b.tok) < size:
                continue
            lo = run(a.tok, i - 1, b.tok, j - 1, -1, S_MAX + 1)
            hi = run(a.tok, i, b.tok, j, 1, S_MAX + 1)
            u, e = i + hi, j + hi
            if (not RUN <= lo + hi <= S_MAX or u + NEXT > len(a.tok)
                    or e + NEXT > len(b.tok) or (h, e) in taken or (h, e) in rows
                    or reach(a.tok, u, b.tok, e, S_MAX) > u):
                continue
            rows[h, e] = row("stop", x, h, j - lo, e, 0, 1.0)
            rows[h, e]["own"] = (i - lo, u)
    kept, used, seen = [], Counter(), set()
    for r in sorted(rows.values(), key=lambda r: tag(r, works)):
        panel, mark = works[r["host"]].panel, seam(r, works)
        if used[panel] >= STOP_CAP or mark in seen:
            continue
        r["state"] = screen(r, works, ctx)
        if r["state"] == "eligible" and apart(works[r["src"]], nets(r["host"]), *r["own"]):
            seen.add(mark)
            used[panel] += 1
            kept.append(r)
    return kept


def follow(rows, works, ctx, nets):
    """Look for the next twelve words of the host in a third work."""
    live = [r for r in rows if r["end"] + NEXT <= len(works[r["host"]].tok)]
    keys = {gram(works[r["host"]], r["end"], NEXT) for r in live}
    hits = scan(works, keys, NEXT)
    for r in live:
        h, e = works[r["host"]], r["end"]
        places = [(t, p) for t, p in hits.get(gram(h, e, NEXT), ())
                  if t not in (r["src"], r["host"])]
        r["others"] = len({t for t, _ in places})
        if r["others"] > FORMULA:
            r["result"] = "formula"
            continue
        best = None
        for t, p in places:
            w = works[t]
            if w.panel != h.panel:
                r["cross"] += 1
                continue
            left = run(w.tok, p - 1, h.tok, e - 1, -1, S_MAX)
            right = run(w.tok, p, h.tok, e, 1, 5000)
            free = (not w.extract and not linked(w, h)
                    and (r["state"] == "exposed" or not exposed(w, ctx))
                    and apart(w, nets(r["host"]), p - r["len"] - 10,
                              reach(w.tok, p, h.tok, e, S_MAX)))
            rank = (free and left >= LEFT, free, left, right, -t, -p)
            if best is None or rank > best:
                best = rank
        if best:
            r["result"] = "joined" if best[0] else "loose" if best[1] else "dependent"
            r["left"], r["right"], r["third"], r["third_at"] = (
                best[2], best[3], -best[4], -best[5])


def pipeline(works, ctx, stops=True, only=None):
    nets = lru_cache(maxsize=16)(lambda i: grams(works[i]))
    rows = embeddings(works)
    chain(rows, works)
    taken = {(r["host"], r["end"]) for r in rows}
    if only is not None:
        rows = [r for r in rows if works[r["src"]].split == only]
    for r in rows:
        r["state"] = screen(r, works, ctx)
    usual = ordinary(works, ctx, nets, taken, only) if stops else []
    follow(rows + usual, works, ctx, nets)
    return rows, usual


def units(rows, works, family):
    """One row per independent case, chosen without looking at the outcome."""
    up = {}

    def find(x):
        up.setdefault(x, x)
        while up[x] != x:
            up[x] = up[up[x]]
            x = up[x]
        return x

    for r in rows:
        s = works[r["src"]]
        a, b = find(("seam", seam(r, works))), find(("from", s.fam if family else s.pin))
        up[a] = b
    groups = defaultdict(list)
    for r in rows:
        groups[find(("seam", seam(r, works)))].append(r)
    return sorted((min(g, key=lambda r: tag(r, works)) for g in groups.values()),
                  key=lambda r: tag(r, works))


def exact(table):
    """One-sided exact test, stratified by author. Rows: hits, n, other hits, other n."""
    dist, seen = {0: 1.0}, 0
    for k1, n1, k0, n0 in table:
        good, total, new = k1 + k0, n1 + n0, defaultdict(float)
        seen += k1
        for k in range(max(0, n1 - (total - good)), min(good, n1) + 1):
            p = math.comb(good, k) * math.comb(total - good, n1 - k) / math.comb(total, n1)
            for d, q in dist.items():
                new[d + k] += p * q
        dist = new
    return min(1.0, sum(q for d, q in dist.items() if d >= seen))


def compare(embeds, stops, works, family):
    a, b = units(embeds, works, family), units(stops, works, family)
    by_author, table = {}, []
    for panel in PANELS:
        x = [r["result"] == "joined" for r in a if works[r["host"]].panel == panel]
        y = [r["result"] == "joined" for r in b if works[r["host"]].panel == panel]
        by_author[panel] = {"embed_joined": sum(x), "embeds": len(x),
                            "stop_joined": sum(y), "stops": len(y)}
        if x and y:
            table.append((sum(x), len(x), sum(y), len(y)))
    hits, n1, n0 = (sum(t[i] for t in table) for i in (0, 1, 3))
    expected = sum(t[1] * t[2] / t[3] for t in table)
    p = exact(table)
    return {"by_author": by_author, "hits": hits, "embeds": n1, "stops": n0,
            "expected": round(expected, 3),
            "ratio": round(hits / expected, 3) if expected else None, "p": p,
            "enough": n1 >= UNITS and n0 >= UNITS,
            "passes": hits >= HITS and hits >= RATIO * expected and p <= P_MAX}


def insert(w, piece):
    """Put words at the paragraph end nearest the middle or after it."""
    q = w.ends[bisect_left(w.ends, len(w.tok) // 2)]
    tok = w.tok[:q] + piece + w.tok[q:]
    ends = [e if e < q else e + len(piece) for e in w.ends]
    return Work(w.pin, w.fam, w.panel, w.split, ends, tok), q


def plants(works, ctx, good):
    """Hide real short works in real hosts. With good=False the third work goes elsewhere."""
    rng, deck, want, fresh = random.Random(SEED), [], [], -10 ** 9
    for panel in PANELS:
        mine = [w for w in works if w.panel == panel]
        short = [w for w in mine if S_MIN <= len(w.tok) <= S_MAX]
        large = [w for w in mine if 1300 <= len(w.tok) <= 8000]
        rng.shuffle(short)
        rng.shuffle(large)
        for k in range(min(PLANTS, len(short), len(large) // 4)):
            s, (h, t, d, e) = short[k], large[4 * k:4 * k + 4]
            go, other = d.tok[50:90], e.tok[50:90]
            copy = s.tok[:]
            for i in range(10, len(copy) - G, 25):   # one word in 25 is altered
                fresh += 1
                copy[i] = fresh
            host, q = insert(h, copy + go)
            third, _ = insert(t, s.tok[-30:] + (go if good else other))
            want.append((len(deck), len(deck) + 1, q, q + len(copy)))
            deck += [Work(s.pin, s.fam, s.panel, s.split, s.ends, s.tok), host, third]
    rows = {(r["src"], r["host"], r["start"], r["end"]): r
            for r in pipeline(deck, ctx, stops=False)[0]}
    got = [rows[w] for w in want if w in rows]
    return {"planted": len(want), "embedding_found": len(got),
            "joined": sum(r["result"] == "joined"
                          and (not good or r["third"] == r["host"] + 1) for r in got),
            "announcement_by_chance": sum(not r["silent"] for r in got)}


def toy():
    """Known answers on made-up words. Any slip stops the program."""
    rng = random.Random(SEED)

    def w(n):
        return [rng.randrange(100, 60100) for _ in range(n)]

    works, name = [], {}

    def add(pin, tok):
        name[pin] = len(works)
        works.append(Work(pin, pin, "BH", 0, [len(tok) // 2, len(tok)], array("i", tok)))

    s, c = [w(60) for _ in range(7)], [w(40) for _ in range(5)]
    for k in range(7):
        add("S%d" % k, s[k])
    for k in range(4):
        add("H%d" % k, w(200) + s[k] + c[k] + w(200))
    add("H4", w(195) + [1] + w(4) + s[4] + c[4] + w(200))
    add("H5", w(200) + s[5] + s[6] + w(200))
    add("T0", w(150) + s[0][-20:] + c[0] + w(150))
    add("T1", w(150) + c[1] + w(150))
    twin = list(works[name["H2"]].tok)
    twin[10], twin[420] = 60200, 60201
    add("T2", twin)
    add("T4", w(150) + s[4][-20:] + c[4] + w(150))
    shared, more = w(35), w(40)
    add("X7", w(100) + shared + w(100))
    add("H7", w(150) + shared + more + w(100))
    add("T7", w(80) + shared[-20:] + more + w(80))
    ctx = {"strong": {1}, "near": {2}, "fams": set(), "grams": set()}
    rows, usual = pipeline(works, ctx)

    def one(pool, src, host):
        r = [r for r in pool if (r["src"], r["host"]) == (name[src], name[host])]
        if len(r) != 1:
            sys.exit("toy check failed: %s in %s found %d times" % (src, host, len(r)))
        return r[0]

    results = ("joined", "loose", "dependent", "none", "joined", "dependent")
    for k, result in enumerate(results):
        r = one(rows, "S%d" % k, "H%d" % k)
        state = "announced" if k == 4 else "eligible"
        if (r["start"], r["end"], r["state"], r["result"]) != (200, 260, state, result):
            sys.exit("toy check failed: case %d gave %r" % (k, r))
    first, fifth, stop = one(rows, "S0", "H0"), one(rows, "S5", "H5"), one(usual, "X7", "H7")
    if ((first["third"], first["third_at"], first["left"], first["right"])
            != (name["T0"], 170, 20, 40) or fifth["next"] != (name["S6"], 260)
            or (stop["end"], stop["result"]) != (185, "joined")
            or at(works[name["H0"]], 260) != "2:11"
            or len(units([first, fifth], works, True)) != 2
            or abs(exact([(5, 5, 0, 5)]) - 1 / 252) > 1e-12):
        sys.exit("toy check failed: third work, next work, stop, coordinates or test")


def load(raw, open_sealed):
    def path(name):
        return os.path.join(raw, name)

    if array("i").itemsize != 4:
        sys.exit("this Python does not use 4-byte integers")
    known, ctx = set(), {"strong": set(), "near": set(), "fams": set(), "grams": set()}
    with open(path("forms-index.tsv"), encoding="utf-8") as f:
        for line in f:
            c = line.rstrip("\r\n").split("\t")
            if len(c) < 3 or not c[2].strip():
                continue
            i, w = int(c[0]), fold(c[2].strip())
            forms = {w, w[1:]} if w[:1] in ("و", "ف") else {w}
            known.add(i)
            if forms & STRONG:
                ctx["strong"].add(i)
            if forms & NEAR:
                ctx["near"].add(i)
    panels, unknown = {}, 0
    with open(path("records.csv"), encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            panels[r["pin"]] = r["panel"]
            unknown += int(r["unknown"] or 0)
    csv.field_size_limit(10 ** 8)
    notes, flags = {}, Counter()
    with open(path("catalog.csv"), encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            pin, mark = (r["PIN"] or "").strip(), (r.get("Extract") or "").strip()
            text = " ".join(v for v in r.values() if isinstance(v, str))
            about = " ".join(r.get(k) or "" for k in ("Title", "Subjects", "Abstracts", "Notes"))
            flag = mark.lower() not in ("", "0", "n", "no", "false", "none", "-")
            notes[pin] = flag, frozenset(PIN.findall(text)) - {pin}, bool(PRAYER.search(about))
            flags[mark if len(mark) <= 12 else "(longer)"] += 1
    marked = sum(v[0] for v in notes.values())
    usable = 0 < marked <= len(notes) / 2
    works, lost, info = [], 0, Counter()
    with open(path("records.tsv"), encoding="utf-8") as f:
        for line in f:
            v = line.split()
            if not v:
                continue
            n = int(v[4])
            ends, total = [int(x) for x in v[5:5 + n]], int(v[5 + n])
            if not total:
                info["empty"] += 1
                continue
            tok = array("i", map(int, v[6 + n:]))
            if len(tok) != total or not ends or ends[-1] != total or ends != sorted(ends):
                sys.exit("records.tsv: unexpected layout at " + v[0])
            odd = set(tok) - known
            if odd:                                  # unknown words never match
                for i, t in enumerate(tok):
                    if t in odd:
                        lost += 1
                        tok[i] = -lost
            w = Work(v[0], v[1], panels.get(v[0]) or v[0][:2], int(v[3]), ends, tok)
            if w.pin in EXPOSED:                     # used only to exclude
                ctx["fams"].add(w.fam)
                ctx["grams"] |= grams(w)
            if w.split == SEALED and not open_sealed:
                info["withheld"] += 1
                continue
            flag, w.links, w.prayer = notes.get(w.pin, (False, frozenset(), False))
            w.extract = flag and usable
            works.append(w)
    by_pin, seen = {w.pin: w for w in works}, Counter()
    with open(path("forms.tsv"), encoding="utf-8") as f:
        for line in f:
            c = line.rstrip("\r\n").split("\t")
            if len(c) < 3 or c[0] not in by_pin:
                continue
            w, p, k = by_pin[c[0]], int(c[1]), sum(1 for x in c[2:] if x.strip())
            if not k:
                continue
            seen[w.pin] += k
            if not 1 <= p <= len(w.ends) or k != w.ends[p - 1] - (w.ends[p - 2] if p > 1 else 0):
                w.coords = False
    for w in works:
        w.coords = w.coords and seen[w.pin] == len(w.tok)
    families = Counter(w.fam for w in works)
    info.update(works=len(works), words=sum(len(w.tok) for w in works),
                unindexed_words=lost, unknown_in_records_csv=unknown,
                coordinates_unconfirmed=sum(not w.coords for w in works),
                largest_family=max(families.values(), default=0),
                in_exposed_families=sum(w.fam in ctx["fams"] for w in works),
                marked_extract=marked)
    return works, ctx, dict(info), {"used": usable, "values": flags.most_common(6)}


COLUMNS = ("kind panel state result source source_family source_words host host_family "
           "skipped cover start last_shared next_word paragraph_end silent cue third "
           "third_family third_next_word left right other_works other_author next_work "
           "next_start noted prayer coordinates_ok").split()


def describe(r, works):
    s, h = works[r["src"]], works[r["host"]]
    t = works[r["third"]] if r["third"] is not None else None
    trio = [w for w in (s, h, t) if w]
    n = r["next"]
    return [r["kind"], h.panel, r["state"], r["result"], s.pin, s.fam, len(s.tok), h.pin,
            h.fam, r["skip"], "%.3f" % r["cover"], at(h, r["start"]), at(h, r["end"] - 1),
            at(h, r["end"]), int(r["end"] in h.ends), r["silent"], r["cue"],
            t.pin if t else "", t.fam if t else "", at(t, r["third_at"]) if t else "",
            r["left"], r["right"], r["others"], r["cross"], works[n[0]].pin if n else "",
            at(h, n[1]) if n else "",
            int(any(linked(a, b) for a in trio for b in trio if a is not b)),
            int(s.prayer), int(all(w.coords for w in trio))]


def write(path, head, lines):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for line in [head] + lines:
            f.write("\t".join(map(str, line)) + "\n")


def main(argv):
    toy()
    if argv[1:] == ["--check"]:
        print("toy check passed")
        return
    if len(argv) not in (3, 4):
        sys.exit(__doc__)
    raw, out = argv[1:3]
    with open(os.path.abspath(__file__), "rb") as f:
        me = hashlib.sha256(f.read()).hexdigest()
    if len(argv) == 4:
        with open(argv[3], encoding="utf-8") as f:
            first = json.load(f)
        if (first.get("stage"), first.get("verdict"), first.get("script")) != (
                "first pass", "SUPPORT", me):
            sys.exit("split 4 stays closed: it needs a first pass by this same script "
                     "with verdict SUPPORT")
    if os.path.exists(out) and (not os.path.isdir(out) or os.listdir(out)):
        sys.exit("OUT must be a new or empty directory")
    os.makedirs(out, exist_ok=True)
    only = SEALED if len(argv) == 4 else None
    works, ctx, info, extract = load(raw, only is not None)
    right, wrong = plants(works, ctx, True), plants(works, ctx, False)
    rows, stops = pipeline(works, ctx, only=only)
    embeds = [r for r in rows if r["state"] == "eligible"]
    by_work = compare(embeds, stops, works, False)
    by_family = compare(embeds, stops, works, True)
    if not right["planted"] or right["joined"] < RECALL * right["planted"] or wrong["joined"]:
        verdict = "CONTROL FAILED"
    elif not (by_work["enough"] and by_family["enough"]):
        verdict = "TOO FEW"
    elif by_work["passes"] and by_family["passes"]:
        verdict = "SUPPORT"
    else:
        verdict = "STOP"

    cases = units(embeds, works, True)
    joined = [r for r in cases if r["result"] == "joined"]
    strict = sum(works[r["third"]].fam not in (works[r["src"]].fam, works[r["host"]].fam)
                 for r in joined)
    write(os.path.join(out, "rows.tsv"), COLUMNS,
          sorted((describe(r, works) for r in rows + stops),
                 key=lambda d: (d[0], d[1], d[2], d[3], d[4], d[7], d[13])))
    pick = ([("joined end", r) for r in joined[:15]]
            + [("other end", r) for r in cases if r["result"] != "joined"][:15]
            + [("ordinary stop", r) for r in units(stops, works, True)[:15]])
    random.Random(SEED).shuffle(pick)
    cards, key = [], []
    for n, (label, r) in enumerate(pick, 1):
        h = works[r["host"]]
        cards.append([n, h.pin, at(h, max(0, r["end"] - 20)), at(h, r["end"]),
                      at(h, min(len(h.tok), r["end"] + 40) - 1)])
        key.append([n, label, works[r["src"]].pin, h.pin, r["result"]])
    write(os.path.join(out, "cards.tsv"), ["card", "work", "from", "mark_before", "to"], cards)
    write(os.path.join(out, "key.tsv"), ["card", "label", "source", "host", "result"], key)
    summary = {
        "verdict": verdict, "stage": "split 4" if only is not None else "first pass",
        "script": me, "input": info, "extract_column": extract,
        "control": {"right_continuation": right, "wrong_continuation": wrong},
        "embeddings": dict(sorted(Counter(
            "%s %s %s" % (works[r["host"]].panel, r["state"], r["result"]) for r in rows).items())),
        "test_by_work": by_work, "test_by_family": by_family,
        "joined_cases": len(joined), "joined_third_in_other_family": strict,
        "eligible_cases_followed_by_another_short_work": sum(bool(r["next"]) for r in cases),
        "eligible_cases_with_cue_after": sum(r["cue"] for r in cases),
        "exposed_sources_refound": sorted({works[r["src"]].pin for r in rows} & EXPOSED)}
    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)
        f.write("\n")
    print("%s: %d of %d cases joined, %.2f expected, p = %.4g (by family)" % (
        verdict, by_family["hits"], by_family["embeds"], by_family["expected"], by_family["p"]))


if __name__ == "__main__":
    main(sys.argv)
