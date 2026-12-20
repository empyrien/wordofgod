"""Which pair is exchanged? Which name stays in front? Literal reported forms at every location."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import permutations, groupby
import re
import sys

from names import inputs, panel, write, dump
from crossed import LABELS
from ladder import ABC
from amounts import NUMWORD, LONG
from echo import NAMES

LEX = {w: v for w, (v, e) in LABELS.items() if v in "1234"}
PLAIN = {pref + name: str(k + 1) for k, name in enumerate(NAMES) for pref in ("", "و", "ف")}
MORE = {
    **LEX,
    **{
        p + t: v
        for p in ["هو", "وهو", "فهو", "هي", "وهي", "في", "وفي", "ب", "بال", "وب", "فب", "ك", "ل"]
        for t, v in LEX.items()
        if t not in ("اخر", "اول") or p not in ("ك", "ل")
    },
}
SUFFIX = {p + "ل" + t[1:]: v for p in ("", "و", "ف") for t, v in PLAIN.items() if t.startswith("ال")}
MORE.update(SUFFIX)
ROLE = {"12": "2143", "34": "2143", "13": "3412", "24": "3412", "14": "4321", "23": "4321"}
MIR = re.compile(
    "مراتين|مرءاتين|(?<![ء-ی])(?:[وفبك]?(?:ال)?مرات)(?![ء-ی])|مراة|مرءاة|مراتان|مرايا|مرئاة|انعكاس|يستعكس|تستعكس|(?<![ء-ی])(?:[وبف]?(?:اينه|ايينه)(?:اي|يي)?)(?![ء-ی])"
)
LETTER = re.compile("حروف|حرف|جفر|اكتب|ابجد")
NUMBER = re.compile("عدد|اعداد|حساب|رقم|ارقام|مراتب|هندس|احسب|نقط")
DIRECTION = re.compile("صعود|تصعد|عروج|عرج|ارتق|ترقي|هبوط|نزل|نزول|تنزل|عكس|تقديم|تاخير")
FOUR = re.compile("اربعة|اربع|چهار")
GLOSSES = dict(mirror=MIR, letter=LETTER, number=NUMBER, direction=DIRECTION, four=FOUR)
FAMILY = {c + d + d + c for c, d in permutations("1234", 2)}


def value(t):
    if not all(c in ABC for c in t):
        return None
    return sum(ABC[c] for c in t)


def relation(ab):
    return ROLE["".join(sorted(ab))]


def cond(x, a, b, r):
    context = " ".join(x.w[max(0, a - r) : b + 1 + r])
    return " ".join(label for label, rx in GLOSSES.items() if rx.search(context))


def join(x, ps):
    return ["".join(x.w[u + 1 : v]) for u, v in zip(ps[::2], ps[1::2])]


def crosses(x, kind, lex, d, all_rows, bundles, windows, counts):
    pairs = [(i, lex[w]) for i, w in enumerate(x.w) if w in lex]
    a = [i for i, _ in pairs]
    s = "".join(ch for _, ch in pairs)
    found = set()
    ns = Counter()
    start = 0
    for n, (j, ch) in enumerate(pairs):
        ns[ch] += 1
        while n >= start and (j - a[start] >= 150 or ns[s[start]] > 2):
            ns[s[start]] -= 1
            start += 1
        if min((ns[z] for z in "1234"), default=0) >= 2:
            seq = s[start : n + 1]
            pos = a[start : n + 1]
            flags = cond(x, pos[0], pos[-1], 0)
            left = cond(x, pos[0], pos[-1], 150)
            windows.append(
                (
                    panel(x),
                    x.key,
                    kind,
                    x.loc(pos[0]),
                    x.loc(pos[-1]),
                    seq,
                    x.refs(pos),
                    pos[-1] - pos[0] + 1,
                    flags,
                    left,
                )
            )
            d["unordered150"] += 1
            ns[s[start]] -= 1
            start += 1
    for i in range(len(s) - 3):
        if a[i + 3] - a[i] >= 150:
            continue
        pair = s[i : i + 4]
        if pair not in FAMILY:
            continue
        pos = a[i : i + 4]
        p, q = pos[0], pos[-1]
        words = " ".join(x.w[k] for k in pos)
        marker = join(x, pos)
        flags = [cond(x, p, q, r) for r in (40, 150)]
        grammar = int(len(set(marker)) == 1)
        all_rows.append(
            (
                panel(x),
                x.key,
                kind,
                pair,
                relation(pair[:2]),
                x.refs(pos),
                q - p + 1,
                int(x.at[p][0] == x.at[q][0]),
                words,
                *marker,
                grammar,
                *flags,
            )
        )
        d["abba"] += 1
        d["same_link"] += grammar
        d["mirror40"] += "mirror" in flags[0]
        d["mirror150"] += "mirror" in flags[1]
        if relation(pair[:2]) == "2143":
            found.add((p, q, pair))
        seq = s[i : i + 8]
        if len(seq) != 8 or a[i + 7] - p >= 150:
            continue
        if seq[4:] not in FAMILY or len(set(seq)) != 4:
            continue
        full = a[i : i + 8]
        words = " ".join(x.w[k] for k in full)
        ps = join(x, full)
        fmt = int(len(set(ps)) == 1)
        assert relation(seq[:2]) == relation(seq[4:6])
        metrics = [cond(x, p, full[-1], r) for r in (40, 150)]
        where = x.refs(full)
        bundles.append(
            (
                panel(x),
                x.key,
                kind,
                seq,
                relation(pair[:2]),
                where,
                full[-1] - p + 1,
                int(x.at[p][0] == x.at[full[-1]][0]),
                words,
                *ps,
                fmt,
                *metrics,
            )
        )
        d["double"] += 1
        d["double_same_link"] += fmt
        d["double_last_first"] += int(seq == "43341221")
        counts[(panel(x), kind, seq)] += 1
    return found


def repeated(x, locations, out, metrics):
    loc = 0
    points = sorted(locations)
    pidx = [v[0] for v in points]
    for t, cluster in groupby(x.w):
        n = sum(1 for _ in cluster)
        i = loc
        loc += n
        if n < 4:
            continue
        # Maximal exact runs. Keep >4 as a separate stratum.
        v = value(t)
        base = t[2:] if t.startswith("ال") else t
        u = value(base)
        hi = min(len(x.w), i + n + 150)
        nxt = [
            (p, q, pair)
            for p, q, pair in points[bisect_left(pidx, i + n) : bisect_right(pidx, hi - 1)]
            if q < hi
        ]
        a = x.w[i + n : hi]
        names = [(i + n + k, MORE[w]) for k, w in enumerate(a) if w in MORE]
        nums = [(i + n + k, NUMWORD[w]) for k, w in enumerate(a) if w in NUMWORD]
        letters = [(i + n + k, LONG[w][0]) for k, w in enumerate(a) if w in LONG]
        first = any(z == "1" for p, z in names)
        back = any(z in MORE and MORE[z] == "1" for z in x.w[max(0, i - 150) : i])
        features = cond(x, i + n, min(len(x.w) - 1, i + n + 149), 0)
        good = bool(v and 4 * v in (68, 680, 6800))
        linked = []
        for p, q, seq in nxt:
            for label in set(seq):
                name = NAMES[int(label) - 1]
                if v and v * 4 == value(name) * 10:
                    linked.append(name)
        out.append(
            (
                panel(x),
                x.key,
                x.loc(i),
                x.loc(loc - 1),
                n,
                t,
                v,
                u,
                v * 4 if v else "",
                u * 4 if u else "",
                int(good),
                int(first),
                int(back),
                int(x.at[i][0] == x.at[loc - 1][0]),
                x.refs([p for p, z in names]),
                "".join(z for p, z in names),
                " ".join(v for p, q, v in nxt),
                " ".join(sorted(linked)),
                features,
                x.refs([p for p, v in nums]),
                " ".join(str(v) for p, v in nums),
                x.refs([p for p, c in letters]),
                "".join(c for _, c in letters),
            )
        )
        group = metrics["four" if n == 4 else "long"]
        group["runs"] += 1
        group["wt"] += int(v is not None)
        group["target"] += int(good)
        group["first_before_after"] += int(good and (first or back))
        group["first_after"] += int(good and first)
        group["leads_to_pair"] += int(bool(nxt))
        group["times_four"] += int(bool(linked))


def main(args):
    rows = []
    bundles = []
    windows = []
    runs = []
    counts = Counter()
    stats = defaultdict(lambda: defaultdict(Counter))
    for x in inputs(args):
        code = panel(x)
        for kind, lex in (("definite", PLAIN), ("expanded", MORE)):
            target = crosses(x, kind, lex, stats[code][kind], rows, bundles, windows, counts)
        repeated(x, target, runs, stats[code])
    write(
        "exchanges.csv.gz",
        "panel id labels order operation positions width same_paragraph tokens link1 link2 same_link cues40 cues150",
        rows,
    )
    write(
        "two-exchanges.csv",
        "panel id labels order operation positions width same_paragraph tokens link1 link2 link3 link4 same_link cues40 cues150",
        bundles,
    )
    write(
        "two-each.csv.gz", "panel id labels first last order positions width within near150", windows
    )
    write(
        "fourfold.csv.gz",
        "panel id first last n token value bare four four_bare target first_after first_before same_paragraph name_positions names adjacent_pairs matched_numbers cues number_positions numbers letter_positions letters",
        runs,
    )
    write(
        "exchange-order.csv", "panel labels order n", [(a, b, c, v) for (a, b, c), v in counts.items()]
    )
    sig = {}
    for raw in (
        "الاول",
        "الاخر",
        "الظاهر",
        "الباطن",
        "قدوس",
        "قددوس",
        "القدوس",
        "القددوس",
        "بهي",
        "مستغفر",
    ):
        sig[raw] = value(raw)
        if raw.startswith("ال"):
            sig[raw[2:]] = value(raw[2:])
            sig["و" + raw] = value("و" + raw)
    assert sig["الاول"] + sig["الاخر"] == 900
    assert sig["قدوس"] * 4 == 10 * sig["الاول"] == 680
    assert any(r[1] == "BB00005" and r[3] == "43341221" and r[13] for r in bundles)
    dump("mirrors.json", dict(counts=stats, sums=sig))


if __name__ == "__main__":
    main(sys.argv[1:])
