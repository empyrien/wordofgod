"""Return from the omitted endpoint. All 2-, 3-, 4-step intervals, standard Eastern abjad."""

from bisect import bisect_left, bisect_right
from collections import defaultdict, Counter
from itertools import permutations, product
import re
import sys
from names import inputs, panel, write, dump
from geometry import ABC
from amounts import VALUES as V, NUMS
from diadem import PREFIX
from second_rank import L
from dal import FIRST, LAST, LETTER


def value(t):
    return sum(V.get(s, 0) for s in t)


def paths():
    for width in (2, 3, 4):
        for a in range(len(ABC) - width):
            for sign in (1, -1):
                path = ABC[a : a + width + 1][::sign]
                source = path[0] + path[-1]
                for label, dest in [
                    ("return", path[:-1][::-1]),
                    ("out", path[1:]),
                    ("to_inner", path[1:][::-1]),
                    ("from_first", path[:-1]),
                ]:
                    yield width, sign, source, label, dest


def expand(stems, prefixes):
    forms = defaultdict(list)
    for s in sorted(stems):
        for q in prefixes:
            forms[q + s].append(s)
    return forms


ROUTES = list(paths())
TABLE = {source: [] for _, _, source, _, _ in ROUTES}
DIRECT = {s for s in TABLE}
for w, sign, s, label, t in ROUTES:
    TABLE[s].append((w, sign, label, t))
OUTPUT = {r[-1] for r in ROUTES}
ALT = {"".join(o) for o in permutations("ملك")}
A = expand(DIRECT, ("", "و", "ف", "ب", "وب", "فب"))
B = expand(OUTPUT | ALT, PREFIX)
TURN = re.compile(
    "انقلب|قلبت|عك[سص]|منكوس|تنكيس|رجوع|رجع|يرجع|ارجع|دارت|طاف|تدور|يدور|صعود|نزول|عروج|ارتق|انحد|گرديد|برگشت|چرخ"
)
Q = {p + t: str(i) for i in (20, 30, 40, 50, 70, 90) for t in NUMS[i].split() for p in PREFIX}
K = {w for w, a in L.items() if a == "ك"}
N = {w for w, a in L.items() if a == "ن"}
POINT = {p + t for t in ("نقطه", "نقطة") for p in PREFIX}


def pairs(s, v, d):
    for i in s:
        for j in v[bisect_left(v, i - d) : bisect_right(v, i + d)]:
            if i != j:
                yield i, j


def road(x, rows, totals, hist, vocab):
    w = x.w
    p = panel(x)
    key = x.key
    if p in ("BB", "BH"):
        vocab[p].update(
            t for t in w if len(t) == 3 and t[-1] == "ك" and value(t) == 90 and set(t) <= set(ABC)
        )
    src = defaultdict(list)
    ends = defaultdict(list)
    for i, t in enumerate(w):
        if t in A:
            for kind in A[t]:
                src[kind].append(i)
        if t in B:
            for kind in B[t]:
                ends[kind].append(i)

    def eq(i, j):
        return x.at[i][0] == x.at[j][0]

    def around(i, j, z):
        return w[max(0, min(i, j) - z) : max(i, j) + z + 1]

    def clues(span):
        return (
            "".join(L[k] for k in span if k in L and L[k] in "كلمنعص"),
            " ".join(t for t in span if t in FIRST or t in LAST or t in LETTER or TURN.search(t)),
            " ".join(t for t in span if t in Q),
        )

    def window(i, j):
        a, b = sorted((i, j))
        return w[max(0, b - 40) : a + 41] if b - a <= 80 else []

    if p in ("BB", "BH", "SK", "SA", "Q", "BRL", "AB"):
        for s, v in src.items():
            for width, sign, label, dest in TABLE[s]:
                total = totals[(p, width, sign, s, label, dest)]
                total[0] += len(v)
                if dest not in ends:
                    continue
                for i, j in pairs(v, ends[dest], 40):
                    if not eq(i, j):
                        continue
                    info = clues(window(i, j))
                    bare = w[i] == s and w[j] == dest
                    total[1] += 1
                    total[2] += int(abs(i - j) <= 12)
                    total[3] += int(j > i)
                    total[4] += int(bare)
                    total[5] += int(bool(any(info)))
                    if width == 3 or (bare and any(info)):
                        rows["walk"].append(
                            (
                                p,
                                key,
                                x.loc(i),
                                x.loc(j),
                                width,
                                sign,
                                s,
                                label,
                                dest,
                                w[i],
                                w[j],
                                j - i,
                                int(bare),
                                *info,
                            )
                        )
    alifs = [i for i, t in enumerate(w) if L.get(t) == "ا"]
    ks = [i for i, t in enumerate(w) if t in K]
    ns = [i for i, t in enumerate(w) if t in N]
    marks = []
    for i, j in pairs(ks, ns, 12):
        if j > i:
            marks.append(i)
        if p in ("BB", "BH", "SA", "SK", "BRL", "AB"):
            rows["names"].append(
                (
                    p,
                    key,
                    x.loc(i),
                    x.loc(j),
                    j - i,
                    *clues(around(i, j, 40)),
                    " ".join(around(i, j, 4)),
                )
            )
    for i in alifs:
        # The first example only states the number. Keep 20 whether or not kaf is named.
        seq = w[max(i - 10, 0) : i + 81]
        if not any(TURN.search(t) for t in seq) or not (
            K.intersection(seq) or any(Q.get(t) == "20" for t in seq)
        ):
            continue
        rows["spin"].append(
            (
                p,
                key,
                x.loc(i),
                w[i],
                *clues(seq),
                " ".join(a for a in seq if a in POINT),
                " ".join(w[max(0, i - 2) : i + 11]),
            )
        )
    if not src.get("كن") and not marks:
        return
    for kind, ins in [("word", src["كن"]), ("named", sorted(set(marks)))]:
        for t in sorted(ALT):
            for i, j in pairs(ins, ends[t], 150):
                near = around(i, j, 12)
                verb = int(
                    i + 1 < len(w)
                    and w[i + 1] in ("فيكون", "فيكونوا", "فيكونان", "فيكونون", "ويكون", "يكون")
                )
                rows["direct"].append(
                    (
                        p,
                        key,
                        kind,
                        x.loc(i),
                        x.loc(j),
                        w[i],
                        t,
                        w[j],
                        j - i,
                        int(eq(i, j)),
                        verb,
                        *clues(near),
                        *clues(around(i, j, 40)),
                    )
                )
                if (
                    t == "ملك"
                    and p in ("BB", "BH", "SK", "SA", "BRL", "AB")
                    and (abs(i - j) <= 40 or kind == "named" or K.intersection(near) or "حرف" in near)
                ):
                    rows["read"].append(
                        (
                            p,
                            key,
                            kind,
                            x.loc(i),
                            x.loc(j),
                            j - i,
                            int(eq(i, j)),
                            verb,
                            " ".join(around(i, j, 6))
                            if abs(i - j) <= 40
                            else " ".join(around(i, i, 6)) + " / " + " ".join(around(j, j, 6)),
                        )
                    )
    if not src.get("كن"):
        return
    counts = Counter(a for a, b in x.at)
    mm = defaultdict(list)
    nn = defaultdict(list)
    for i in src["كن"]:
        mm[x.at[i][0]].append(x.at[i][1])
    for j in ends["ملك"]:
        nn[x.at[j][0]].append(x.at[j][1])
    if not nn:
        return
    groups = defaultdict(list)
    for r, length in counts.items():
        groups[length.bit_length()].append(r)
    for length, block in groups.items():
        left = [r for r in block if mm.get(r)]
        right = [r for r in block if nn.get(r)]
        if not left or not right:
            continue
        for d in (12, 40):
            # The transported lists keep their source word offsets, even in shorter paragraphs.
            # Include coincident offsets as a co-location in the null only.
            counts2 = {
                (u, v): sum(abs(i - j) <= d for i in mm[u] for j in nn[v]) for u in left for v in right
            }
            observed = sum(k for (u, v), k in counts2.items() if u == v)
            expected = sum(counts2.values()) / len(block)
            hist.append(
                (
                    p,
                    key,
                    length,
                    d,
                    len(block),
                    len(left),
                    len(right),
                    observed,
                    sum(counts2.values()),
                    round(expected, 8),
                )
            )


def main(*args):
    rows = defaultdict(list)
    totals = defaultdict(lambda: [0] * 6)
    hist = []
    vocab = defaultdict(Counter)
    for x in inputs(args):
        road(x, rows, totals, hist, vocab)
    write(
        "command-paths.csv",
        "width sign input rule output input_value middle_value output_value",
        [
            (
                *t,
                value(t[2]),
                value(t[4]) - V[t[4][-1] if t[3] in ("return", "out") else t[4][0]],
                value(t[4]),
            )
            for t in ROUTES
        ],
    )
    write(
        "command-totals.csv",
        "panel width sign input rule output sources pairs close12 forward bare with_cue",
        [(*k, *v) for k, v in totals.items()],
    )
    write(
        "command-bins.csv",
        "panel work log2bin radius paragraphs sources targets observed total_possible expected",
        hist,
    )
    for k, f, h in [
        (
            "walk",
            "command-walks.csv.gz",
            "start end width sign input rule output from_word to_word delta bare named markers amounts",
        ),
        (
            "direct",
            "command-direct.csv.gz",
            "kind start end token target word delta same_p following letters12 cues12 nums12 letters40 cues40 nums40",
        ),
        ("read", "command-review.csv.gz", "kind start end delta same_p following context"),
        ("names", "command-names.csv", "kaf nun delta letters cues nums context"),
        ("spin", "command-alif.csv", "start alif letters cues nums point context"),
    ]:
        write(f, "panel work " + h, rows[k])
    candidates = ["".join(t) + "ك" for t in product(ABC, repeat=2) if V[t[0]] + V[t[1]] == 70]
    alternatives = [s for _, _, s, label, d in ROUTES if d == "ملك"]
    assert len(candidates) == 6
    assert (3, 1, "كن", "return", "ملك") in ROUTES
    assert [r[2] for r in ROUTES if r[-1] == "ملك" and r[3] == "return"] == ["كن"]
    assert any(
        r[1] == "BB00657" and r[3].startswith("14.") and r[4].startswith("14.") for r in rows["read"]
    )
    dump(
        "command.json",
        dict(
            vocab=vocab,
            candidates=candidates,
            routes_to_mlk=alternatives,
            permutations=sorted(ALT),
            colocation={
                f"{p}.{d}": dict(
                    records=len({r[1] for r in hist if r[0] == p and r[3] == d and r[4] > 1}),
                    observed=sum(r[7] for r in hist if r[0] == p and r[3] == d and r[4] > 1),
                    expected=round(
                        sum(r[8] / r[4] for r in hist if r[0] == p and r[3] == d and r[4] > 1), 6
                    ),
                )
                for p in ("BB", "BH")
                for d in (12, 40)
            },
        ),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
