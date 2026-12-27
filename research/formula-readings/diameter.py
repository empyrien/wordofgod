"""Check two arcs of a circular prayer, using measured positions and two independent corpora.
Usage: python3 -B diameter.py RAW OLDER PM OUT PRIVATE
Text and angular judgements are inputs, not blind measurements from image analysis.
"""

import csv
import re
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby, product
from math import atan2, cos, pi, sin
from pathlib import Path

from four_given import books, write
from heading import ET, lines
from thirty import canon

D = Path(__file__).parent / "data"
N = 2800
HALF = N // 2
COORD = "diameter-positions"
TOKEN = "اسالك اسئلك احفظ".split()
VERBS = {p + t for p in ("", "و", "ف") for t in TOKEN}
TARGET = "BH09399"
ENDINGS = {
    "BH07690": (284, "الذين ما ارادوا", "ملكوت"),
    "BH08851": (354, "من خلقك والفاجرين", "شئونات"),
    "BH08016": (355, "والاصطبار في حبك", "الانصاف"),
}


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def prepared(terms):
    return [t for v in terms if (t := re.sub("[^ء-غف-يپچژگٴ]", "", canon(v)))]


def attach(w):
    out = []
    prefix = ""
    for t in w:
        if t == "و":
            prefix += "و"
            continue
        out.append(prefix + t)
        prefix = ""
    if prefix:
        out.append(prefix)
    return out


def letters(w):
    return len("".join(w))


def official(file):
    data = file.read_bytes()
    assert (
        sha256(data).hexdigest()
        == "e4452ac6ec6e88f61b39fdfc209b537721aff1857a118aac6ff3ba4efc10c092"
    )
    z = defaultdict(list)
    h = 0
    for label, s in lines(ET.fromstring(data)):
        if s.strip().isdecimal():
            h = int(s)
        elif h and label:
            z[h].extend(prepared(s.split()))
    assert set(z) == set(range(1, 185))
    for h, w in sorted(z.items()):
        yield f"PM{h:03}", w


def sample(raw, older, pm):
    for p, f, l, w, ref in books(raw, older):
        if p.startswith(("BH", "BB", "AB")):
            yield p, w
    yield from official(pm)


def summarize(ws, terms):
    w = attach(terms)
    i = next((k for k, s in enumerate(w[:100]) if s in VERBS), -1)
    prior = w[:i] if i >= 0 else []
    actual = next((k for k, s in enumerate(terms) if s in VERBS), -1)
    matched = 0
    for a, b in zip(prior, ws):
        if a != b:
            break
        matched += 1
    # Give the literal extent as well as a class of short devotional headings.
    lead = w[0] if w else ""
    kind = (
        "bism"
        if lead.startswith("بسم")
        else "hu"
        if lead.startswith("هو")
        else "glory"
        if lead == "سبحانك"
        else "other"
    )
    return [
        len(w),
        len(terms),
        kind,
        i,
        letters(prior) if i >= 0 else -1,
        actual,
        matched,
        int(i == 32),
        int(i >= 0 and letters(prior) == 152),
        int(i == 32 and letters(prior) == 152),
    ]


def half(w):
    j = len(w) // 2
    return [
        len(w),
        int(len(w) % 2 == 0),
        w[j],
        int(len(w) % 2 == 0 and w[j] in VERBS),
        letters(w[:j]),
        letters(w[j:]),
        min([abs(k - j) for k, x in enumerate(w) if x in VERBS] + [999]),
    ]


def counts(raw, older, pm, out, priv, ws):
    panels = []
    compare = []
    controls = []
    byscope = defaultdict(Counter)
    hist = Counter()
    joints = defaultdict(Counter)
    title_counts = defaultdict(Counter)
    notes = []
    lookup = []
    for p, t in sample(raw, older, pm):
        if not t:
            byscope[p[:2], "all", "all"]["empty"] += 1
            continue
        info = summarize(ws, t)
        n, n2, kind, pos, a, lit, common, u, v, both = info
        w = attach(t)
        if p in ENDINGS:
            page, stop, antipode = ENDINGS[p]
            loc = " ".join(w).index(stop)
            a1 = " ".join(w)[:loc].strip().split()
            if p == "BH08016":
                assert a1[0] == "هوالله"
                a1 = ["هو", "الله", *a1[1:]]
            controls.append([page, p, *half(a1), antipode])
            notes.append([page, p, " ".join(a1)])
        if p in ("PM142", TARGET):
            k = w.index("اليك") + 1
            b = w[:k]
            braw = t[: t.index("اليك") + 1]
            idx = next(i for i, s in enumerate(braw) if s in VERBS)
            compare.append(
                [
                    p,
                    len(b),
                    pos,
                    len(b) - pos,
                    letters(b[:pos]),
                    letters(b[pos:]),
                    idx,
                    len(braw) - idx,
                ]
            )
            if p == "PM142":
                assert b == ws[3:], [(x, y) for x, y in zip(b, ws[3:]) if x != y]
            if p == TARGET:
                assert b[:32] == ws[:32]
        if p.startswith("PM") or pos >= 0 or p in ENDINGS:
            panels.append([p, *info])
        for size in ["all"] + (["60-125"] if 60 <= n <= 125 else []):
            for k in ("all", kind):
                key = (p[:2], size, k)
                C = byscope[key]
                C["works"] += 1
                C["starts"] += int(pos >= 0)
                C["words"] += u
                C["letters"] += v
                C["both"] += both
                if pos >= 0:
                    hist[(*key, "length", pos)] += 1
                    hist[(*key, "letters", a)] += 1
        if pos >= 0:
            joints[p[:2]][pos, a] += 1
            # The exposed title in a given comparator may not actually be three
            # words. Match the literal first three to test that condition.
            category = (
                "exact_title"
                if w[:3] == ws[:3]
                else (
                    "similar_title"
                    if w[:1] == ws[:1] and len(w) >= 3 and all(s.startswith("ال") for s in w[1:3])
                    else "other"
                )
            )
            for group in ["all"] + (["60-125"] if 60 <= n <= 125 else []):
                title_counts[p[:2], group, category].update(starts=1, words=u, letters=v, both=both)
        if u or v:
            lookup.append([p, " ".join(w[: pos + 4])])
    controls.append([285, TARGET, *half(ws), "قدرته/اسالك"])
    assert len(controls) == 4
    write(
        out,
        "diameter-rings",
        "page work count even later_word exact first_letters second_letters cue_distance opposite",
        sorted(controls),
    )
    write(priv, "diameter-lines", "page work first", sorted(notes))
    write(
        out,
        "diameter-texts",
        "work total left right letters_a letters_b separate_a separate_b",
        sorted(compare),
    )
    write(
        out,
        "diameter-starts",
        "work words separate title_kind before letters literal common w32 l152 both",
        sorted(panels),
    )
    write(priv, "diameter-found", "work sample", sorted(lookup))
    write(
        out,
        "diameter-histogram",
        "panel size heading field value frequency",
        [[*k, n] for k, n in sorted(hist.items())],
    )
    write(
        out,
        "diameter-joint",
        "panel eligible combinations unique_works",
        [
            [p, sum(c.values()), len(c), sum(i == 1 for i in c.values())]
            for p, c in sorted(joints.items())
        ],
    )
    write(
        out,
        "diameter-titles",
        "panel size title starts words letters both",
        [
            [*k, *(c[u] for u in ("starts", "words", "letters", "both"))]
            for k, c in sorted(title_counts.items())
        ],
    )
    first = "".join(ws[:32])
    write(
        out,
        "diameter-spelling",
        "reading words letters",
        [
            ["with_heading", 32, len(first)],
            ["without_detached_hamza", 32, len(first.replace("ء", ""))],
            ["بسم", 32, len(first) - 1],
            ["باسمه", 32, len(first) + 1],
            ["without_heading", 29, letters(ws[3:32])],
            ["pairs", 20, letters(ws[12:32])],
            ["request", 32, letters(ws[32:])],
        ],
    )
    fields = "works empty starts words letters both".split()
    write(
        out,
        "diameter-summary",
        "panel size heading " + " ".join(fields),
        [[*k, *(x[u] for u in fields)] for k, x in sorted(byscope.items())],
    )


def longest(mask):
    return max([sum(g) for a, g in groupby(mask) if a] + [0])


def ray(v, dx, dy):
    # Rectified writing midline, 1308 x 1750 image. Perturb the centre without moving the lettering.
    a = 2 * pi * v / N
    x = 370 * sin(a) - dx
    y = -362 * cos(a) - dy
    return (N * atan2(x / 370, -y / 362) / (2 * pi) - 96) % N + 96


def span(points, start, k):
    s = points[start] - points[(start + k) % 64]
    return s % N


def angles(rows, ws, out):
    cuts = [int(r["leading"]) for r in rows]
    E = [int(r["trailing"]) for r in rows]
    assert E == cuts[1:] + [cuts[0] - N]
    assert all(a > b for a, b in zip(cuts, E))
    values = []
    chosen = []
    summ = []
    scale = 1308 / 741
    for dx, dy in product((-2, 0, 2), repeat=2):
        for mode in ("traversed", "nearest", "opus"):
            mid = [int(row["centre" if mode != "opus" else "opus"]) for row in rows]
            adj = lambda v: ray(v, dx * scale, dy * scale)
            pts = [adj(x) for x in cuts]
            centers = [adj(x) for x in mid]
            for start, k in ((0, 32), (12, 20)):
                h = span(pts, start, k)
                windows = [span(pts, i, k) for i in range(64)]
                within = sum(abs(t - HALF) <= N * 5 / 360 for t in windows)
                if mode == "traversed":
                    values.append(
                        [
                            dx,
                            dy,
                            start + 1,
                            k,
                            round(h * 360 / N, 3),
                            round(letters(ws[start : start + k]) * 360 / letters(ws), 3),
                            int(abs(h - HALF) <= 5 * N / 360),
                            within,
                        ]
                    )

            def dist(x, y):
                return abs((x - y + HALF) % N - HALF)

            def through(x):
                if mode == "traversed":
                    # The beginning of rank 1 is an inclusive edge. Positions decrease while reading.
                    return min(range(64), key=lambda i: (pts[i] - x) % N)
                return min(range(64), key=lambda i: dist(centers[i], x))

            test = [
                (cuts[i] + E[i + 1]) / 2 if mode == "traversed" else (mid[i] + mid[i + 1]) / 2
                for i in range(12, 32, 2)
            ]
            raypoints = [adj(x) for x in test]
            mask = [int(w.endswith("ك")) for w in ws]
            indices = [through(a + HALF) for a in raypoints]
            bin0 = [mask[k] for k in indices]
            n = sum(bin0)
            run = longest(bin0)
            if dx == dy == 0:
                for i, (a, k) in enumerate(zip(raypoints, indices)):
                    chosen.append(
                        [
                            mode,
                            i + 1,
                            round(a % N, 2),
                            round((a + HALF) % N, 2),
                            k + 1,
                            ws[k],
                            mask[k],
                            round(min(dist(a + HALF, x) for x in pts), 2),
                        ]
                    )
                patterns = [[mask[through(a + s)] for a in raypoints] for s in range(N)]
                same = sum(sum(x) >= n for x in patterns)
                aslong = sum(longest(x) >= run for x in patterns)
                anyfive = sum(longest(x) >= 5 for x in patterns)
            else:
                same = aslong = anyfive = -1
            opp = through(pts[0] + HALF)
            summ.append(
                [
                    dx,
                    dy,
                    mode,
                    n,
                    run,
                    same,
                    aslong,
                    anyfive,
                    opp + 1,
                    ws[opp],
                    round(dist(pts[0] + HALF, pts[32]) * 360 / N, 3),
                ]
            )
    write(
        out,
        "diameter-arcs",
        "dx dy first count degrees letter_share_degrees hit similar_windows",
        sorted(values),
    )
    write(
        out, "diameter-opposites", "mode pair source opposite rank word kaf margin", sorted(chosen)
    )
    write(
        out,
        "diameter-rotations",
        "dx dy mode kaf run matching matching_runs reach_five title_opposite other_word degrees_off",
        sorted(summ),
    )


def main(raw, older, pm, out, priv):
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    rows = read(D / (COORD + ".csv"))
    ws = [r["word"] for r in rows]
    assert len(ws) == 64 and letters(ws[:32]) == 152 and letters(ws[12:32]) == 100
    counts(raw, older, pm, out, priv, ws)
    angles(rows, ws, out)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
