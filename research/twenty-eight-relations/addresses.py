"""Cover the three gate series. Keep explicit clause anchors separate from running count."""

from bisect import bisect_right
from collections import Counter
from pathlib import Path
from itertools import groupby
import re
import sys
from gates import gates
from names import write
from sources import inv

PERSIAN = [
    [24, 40, 52, 54, 56, 58, 60, 62, 64, 66, 68, 70, 72, 74, 76, 80, 82, 84, 86],
    [88, 145, 156, 163, 180, 189, 199, 211, 251, 269, 275, 286, 295, 304, 317, 328, 365, 393, 398],
    [406, 416, 426, 435, 440, 443, 447, 456, 479, 484, 496, 499, 518, 544, 552, 562, 572, 580, 586],
    [591, 612, 620, 633, 644, 659, 688, 694, 704, 710, 722, 737, 743, 748, 756, 759, 778, 781, 796],
    [802, 807, 814, 823, 837, 846, 857, 863, 873, 879, 888, 899, 905, 914, 925, 931, 941, 947, 950],
    [
        960,
        980,
        995,
        1002,
        1015,
        1025,
        1035,
        1070,
        1084,
        1093,
        1101,
        1111,
        1117,
        1149,
        1159,
        1170,
        1182,
        1185,
        1189,
    ],
    [
        1196,
        1205,
        1220,
        1225,
        1231,
        1237,
        1246,
        1252,
        1262,
        1274,
        1282,
        1296,
        1302,
        1309,
        1315,
        1327,
        1334,
        1339,
        1348,
    ],
    [
        1375,
        1383,
        1401,
        1420,
        1430,
        1436,
        1447,
        1455,
        1459,
        1469,
        1472,
        1485,
        1492,
        1497,
        1510,
        1518,
        1523,
        1542,
        1556,
    ],
    [1569, 1575, 1582, 1594, 1604, 1612, 1620, 1626, 1632, 1643],
]
# Unit I not segmented like II–XI in this transcription. IX.10 is marked twice.
ARABIC = [
    [],
    list(range(18, 37)),
    list(range(40, 59)),
    list(range(61, 80)),
    list(range(82, 101)),
    [105, *range(107, 125)],
    list(range(127, 146)),
    list(range(148, 167)),
    [169, *range(172, 181), *range(182, 191)],
    list(range(194, 213)),
    list(range(215, 234)),
]
UNITS = [1, 16, 37, 59, 80, 103, 125, 146, 167, 191, 213]
KEYS = ["BB00001", "BB00020", "BB00035"]
YEAR = re.compile("سنة|سنه|سنين|سنوات|سنتين|سنتان|سنيكم|سال|حول|عام|اعوام")
DIFF = re.compile("فرق|تفاوت|فاصل")
BOUND = re.compile("قائم|قايم|قيوم|باب|ابواب")


def indices(k, raw):
    if k == KEYS[-1]:
        return {n: (u, s, a["primary"]) for u, s, n, h, b, t, a, *_ in gates(raw)}
    group = PERSIAN if k == KEYS[0] else ARABIC
    assert all(len(t) == 19 for t in group if t and t[0] != 1569)
    return {n: (u, s, s) for u, seq in enumerate(group, 1) for s, n in enumerate(seq, 1)}


def full(k, raw):
    starts = indices(k, raw)
    keys = sorted(starts)
    for n, p in enumerate(inv.paragraphs(raw), 1):
        w = inv.normalize(p).split()
        a = bisect_right(keys, n)
        if k == KEYS[-1]:
            address = starts.get(n, (0, 0, 0))
        elif k == KEYS[0]:
            address = starts[keys[a - 1]] if a else (0, 0, 0)
        else:
            u = bisect_right(UNITS, n)
            address = starts.get(keys[a - 1], (0, 0, 0)) if a else (0, 0, 0)
            if address[0] != u:
                address = (u, 0, 0)
        yield n, address, w


def sources(folder):
    for k, _, raw in inv.records(Path(folder)):
        if k in KEYS:
            yield k, raw


def main(folder, explore=False):
    catalog = []
    screen = []
    other = []
    for k, raw in sources(folder):
        by = Counter()
        for (u, s, r), group in groupby(full(k, raw), key=lambda row: row[1]):
            rs = list(group)
            if s:
                catalog.append((k, u, s, r, rs[0][0], rs[-1][0]))
            for n, _, w in rs:
                for i, t in enumerate(w):
                    for name, matcher in (("year", YEAR), ("difference", DIFF)):
                        if not matcher.search(t):
                            continue
                        by[name] += 1
                        view = " ".join(w[max(0, i - 4) : i + 5])
                        screen.append((k, u, s, r, n, i + 1, name, t))
                        if explore:
                            print(k[-2:], f"{u}.{s}", f"{n}.{i + 1}", name[0], view)
                    if BOUND.search(t):
                        other.append((k, u, s, r, n, i + 1, t, " ".join(w[i + 1 : i + 4])))
    write("gate-addresses.csv", "work unit slot label start end", catalog)
    write("gate-candidates.csv", "work unit slot label p token type form", screen)
    write("gate-terms.csv", "work unit slot label p token term next", other)


if __name__ == "__main__":
    main(*sys.argv[1:])
