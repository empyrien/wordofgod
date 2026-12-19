"""An actual named ascent, its return and the limits of transfer."""

from bisect import bisect_right, bisect_left
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import chain
import re
import sys

from amounts import NUMS, VALUES
from school import samples
from sources import save, table
from voice import all_works
from forecast import brl

ABC = {**VALUES, "ء": 1}
STATES = {"B": "بهي", "Q": "قدوس", "M": "مستغفر", "A": "بهاء", "J": "جد", "W": "واو"}
LOOK = {p + a + v: k for k, v in STATES.items() for p in ("", "و", "ف") for a in ("", "ال")}
MORE = {
    p + a + v: k
    for k, v in zip("mxsy", ("مستغفرين", "بها", "سبوح", "قدس"))
    for p in ("", "و", "ف")
    for a in ("", "ال")
}
MOVE = re.compile(r"ترق|صعد|صعود|عروج|عرج|نز[لو]|تنزل|هبوط|هبط|ارتق|نازل")
HIGH = re.compile(r"ترق|صعد|صعود|عروج|عرج|ارتق")
LOW = re.compile(r"نزل|نزول|تنزل|هبوط|هبط|نازل")
DETAIL = re.compile(
    "رتب|اسم|هندس|رقم|رقوم|احاد|عشرات|مات|ميه|مئات|الوف|ابجد|اقتر|نقطع|نقطه|نقطة|نقط|وصل|طرح|واحد|ثمان|منزل"
)
FA = re.compile("^[وفب]?(?:ال)?فاء$")
SEAS = re.compile(
    r"^[وف]?[بلك]?(?:ال|ل)?(?:بحر|بحار|ابحر|بحور|دريا|درياي)(?:ين|ان|ي|كم|ك|ه|ها|هايي|هايش|ا|نا)?$"
)
WASH = re.compile("غسل|اغتسل|شستشو")
BATH = re.compile("غمس|انغماس|يغوص|اغتمس|غوص|دخول|دخل|ورود|اغرق|استغراق|غرق|سبحوا")
IDENTITY = re.compile("^(?:[وف])?(?:ال|ب|بال)?(?:اسم|رتبه|رتبة|مقام|منزله|منزلة|منزل|نام|مرتب[هة])$")
UNIT = {p + t: n for n, ws in NUMS.items() for t in ws.split() for p in ("", "و", "ف", "ال", "ب")}
FLOW = {("B", "U"): "Q", ("Q", "U"): "M", ("Q", "D"): "B", ("M", "D"): "Q"}


@lru_cache(maxsize=200000)
def weight(t):
    if t.startswith(("وال", "فال")):
        t = t[3:]
    elif t.startswith("ال"):
        t = t[2:]
    if len(t) < 3:
        return 0
    try:
        return sum(ABC[c] for c in t)
    except KeyError:
        return 0


def motion(t):
    return "U" if HIGH.search(t) else "D" if LOW.search(t) else ""


def names(x, events, stats, rows):
    w = x.w
    author = x.author if x.key[0].isupper() else "BRL"
    primary = [(i, k) for i, k in events if k in "BQM"]
    for n, (i, k) in enumerate(primary):
        after = primary[n + 1] if n + 1 < len(primary) else (len(w), "-")
        at = next((j for j in range(i + 1, min(i + 21, after[0])) if motion(w[j])), None)
        cue = motion(w[at]) if at is not None else "-"
        expected = FLOW.get((k, cue), "-")
        mark = at if at is not None else i
        actual = after[1] if after[0] - mark <= 40 else "-"
        count = stats[author + "/starts/" + k + "/" + cue]
        count["all"] += 1
        count["next_" + actual] += 1
        if expected != "-":
            count["guess"] += 1
            count["right"] += int(actual == expected)
            count["anywhere"] += any(
                s == expected and f <= mark + 40 for f, s in primary[n + 1 : n + 41]
            )
        if cue != "-" or actual not in ("-", k):
            rows["calls"].append(
                [
                    x.key,
                    x.loc(i),
                    w[i],
                    k,
                    cue,
                    x.loc(at) if at is not None else "",
                    w[at] if at is not None else "",
                    expected,
                    actual,
                    x.loc(after[0]) if actual != "-" else "",
                    int(actual == expected) if expected != "-" else "",
                ]
            )
    for mode, stream in (
        ("precise", primary),
        ("wash", [(i, k) for i, k in events if k in "BAJW"]),
        ("control", [(i, k) for i, k in events if k in "BQMmxsy"]),
    ):
        groups = []
        for i, k in stream:
            if groups and groups[-1][0] == k:
                groups[-1][1].append(i)
            else:
                groups.append((k, [i]))
        for z, (k, g) in enumerate(groups):
            p = g[-1]
            for b in range(z + 1, min(len(groups), z + 5)):
                other = groups[b]
                if other[1][0] - p >= 1000:
                    break
                seq = "".join(r[0] for r in groups[z : b + 1])
                places = [p] + [h for _, f in groups[z + 1 : b] for h in f] + [other[1][0]]
                if mode == "control" and not any(s.islower() for s in seq):
                    continue
                if mode == "wash" and len(set(seq)) < 3 and "B" not in seq:
                    continue
                if mode == "control" and len(seq) > 2 and len(set(seq)) < 3:
                    continue
                span = places[-1] - p + 1
                for limit in (250, 1000):
                    if span <= limit:
                        stats[author + "/" + mode + "/" + str(limit)][seq] += 1
                if (
                    len(seq) > 2
                    or mode == "precise"
                    or (mode == "wash" and "B" in seq)
                    or x.key == "BB00047"
                ):
                    mid = range(p + 1, places[-1])
                    rows["links"].append(
                        [
                            x.key,
                            mode,
                            seq,
                            span,
                            x.refs(places),
                            " ".join(w[t] for t in places),
                            " ".join(w[t] for t in mid if motion(w[t])),
                            " ".join(w[t] for t in mid if FA.fullmatch(w[t]) or UNIT.get(w[t]) == 80),
                        ]
                    )
    if x.key == "BB00047":
        for j, t in enumerate(w):
            if 42 <= x.at[j][0] <= 50 and (
                t in LOOK
                or FA.fullmatch(t)
                or t in UNIT
                or motion(t)
                or SEAS.fullmatch(t)
                or IDENTITY.fullmatch(t)
                or WASH.search(t)
            ):
                rows["key"].append(
                    [x.key, x.loc(j), j + 1, t, LOOK.get(t, ""), UNIT.get(t, ""), motion(t)]
                )


def waters(x, i, rows, stats):
    w = x.w
    for mode, rx in (("wash", WASH), ("enter", BATH)):
        act = [j for j in range(max(0, i - 25), min(len(w), i + 9)) if rx.search(w[j])]
        if not act:
            continue
        nums = [j for j in range(max(0, i - 3), min(i + 4, len(w))) if w[j] in UNIT]
        source = [j + 1 for j in range(max(0, i - 50), i - 1) if IDENTITY.fullmatch(w[j])]
        dest = [j + 1 for j in range(i + 1, min(i + 51, len(w) - 1)) if IDENTITY.fullmatch(w[j])]
        sc = stats[x.author + "/waters/" + mode]
        sc["all"] += 1
        sc["num"] += bool(nums)
        sc["next"] += bool(nums and dest)
        sc["both"] += bool(nums and dest and source)
        if mode == "wash" or nums or x.key == "BB00047":
            rows["waters"].append(
                [
                    x.key,
                    mode,
                    x.loc(i),
                    w[i],
                    x.refs(act),
                    " ".join(w[j] for j in act),
                    " ".join(w[j] for j in nums),
                    x.loc(source[-1]) if source else "",
                    w[source[-1]] if source else "",
                    x.loc(dest[0]) if dest else "",
                    w[dest[0]] if dest else "",
                ]
            )


def regular(x, rows, stats):
    """First forward match at each required value. Same form on return."""
    w = x.w
    groups = defaultdict(list)
    for j, t in enumerate(w):
        n = weight(t)
        if n and (n <= 100 or n % 10 == 0):
            groups[n].append(j)
    ct = stats[x.author + "/ordinary"]
    for n, start in groups.items():
        if n > 100 or n * 10 not in groups or n * 100 not in groups:
            continue
        second = groups[10 * n]
        third = groups[100 * n]
        for i in start:
            z = bisect_right(second, i)
            if z == len(second) or second[z] - i >= 250:
                continue
            j = second[z]
            b = bisect_right(third, j)
            if b == len(third) or third[b] - i >= 250:
                continue
            a = third[b]
            ct["three"] += 1
            dest = next(
                (
                    v
                    for v in second[bisect_right(second, a) : bisect_left(second, i + 250)]
                    if w[v] == w[j]
                ),
                None,
            )
            if dest is None:
                continue
            ct["four"] += 1
            last = next(
                (
                    v
                    for v in start[bisect_right(start, dest) : bisect_left(start, i + 250)]
                    if w[v] == w[i]
                ),
                None,
            )
            if last is None:
                continue
            ct["five"] += 1
            p = [i, j, a, dest, last]
            up = [u for u in range(max(0, i - 20), a) if HIGH.search(w[u])]
            down = [v for v in range(a + 1, last + 1) if LOW.search(w[v])]
            ct["both"] += int(bool(up and down))
            rows["ordinary"].append(
                [
                    x.key,
                    n,
                    x.refs(p),
                    " ".join(w[q] for q in p),
                    " ".join(w[q] for q in up),
                    " ".join(w[q] for q in down),
                ]
            )


def main(path, extra, simple, early, schoolpath, volumes):
    stats = defaultdict(Counter)
    rows = defaultdict(list)
    for x in chain(all_works(path, extra, simple, early), samples(schoolpath), brl(volumes)):
        ev = []
        for j, t in enumerate(x.w):
            if t in LOOK:
                ev.append((j, LOOK[t]))
            if t in MORE:
                ev.append((j, MORE[t]))
            if ("بح" in t or "دريا" in t) and SEAS.fullmatch(t):
                waters(x, j, rows, stats)
        if ev:
            names(x, ev, stats, rows)
        regular(x, rows, stats)
    for k, h in {
        "calls": "source at word state motion trigger cue guess result location correct",
        "links": "source set states span places words direction fa",
        "key": "source at index word label number movement",
        "waters": "source mode where sea acts verbs numbers before prior after next",
        "ordinary": "source base positions words up down",
    }.items():
        table("ladder-" + k + ".csv", h, rows[k])
    numeric = {}
    for hamza in (0, 1):
        for shadda in (0, 1):
            d = {**ABC, "ء": hamza}
            vals = {
                k: sum(d[c] for c in word) + shadda * {"B": 10, "Q": 4, "J": 4}.get(k, 0)
                for k, word in STATES.items()
            }
            vals["W_glyph"] = 6
            numeric[str(hamza) + "/" + str(shadda)] = dict(
                bare=vals, article={k: 31 + v for k, v in vals.items() if k != "W_glyph"}
            )
    save("ladder.json", dict(counts=stats, values=numeric))
    print({k: len(r) for k, r in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
