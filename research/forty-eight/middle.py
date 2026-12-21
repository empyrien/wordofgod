"""Is the total of six words the square of two middle letters in word three?"""

from collections import Counter, defaultdict
from itertools import combinations
from math import isqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "masud"))
from openings import c, CHS, after, chapters, quran, value, LETTERS  # noqa: E402
from ends import earlier, later  # noqa: E402

INDICES = tuple(combinations(range(4), 2))
PAIR_TAGS = tuple(str(i + 1) + str(j + 1) for i, j in INDICES)
HM = 48 * 48


def units(base, school):
    for k, ps in earlier(school):
        for p, t in ps:
            yield k[:2], k, p, t.replace("ۥ", "").replace("ۦ", "").split()
    for k, ps in later(base):
        for p, t in ps:
            yield k[:2], k, p, t.replace("ۥ", "").replace("ۦ", "").split()


def q_units(q):
    forms = chapters(q)
    for n in range(1, 115):
        block = q[n, 1] + q[n, 2]
        yield "Qtwo", "Q" + str(n), 1, block
        if n in CHS:
            _, v, _ = after(q, n)
            yield "Qstart", "Q" + str(n), 1, [forms[n]] + v
        first = 1
        whole = []
        while (n, first) in q:
            whole.extend(q[n, first])
            first += 1
        yield "Qall", "Q" + str(n), 1, whole


def main(base, school, qfile, out):
    from itertools import chain

    q = quran(qfile)
    summary = defaultdict(Counter)
    control = defaultdict(Counter)
    detail = []
    near = defaultdict(list)
    phrases = defaultdict(set)
    closest = {}
    hmrows = []
    for section, pin, p, words in chain(q_units(q), units(base, school)):
        if len(words) < 6:
            continue
        vals = [value(w) for w in words]
        for j in range(len(words) - 5):
            window = vals[j : j + 6]
            center = words[j + 2]
            if None in window:
                continue
            n = sum(window)
            scopes = ("start", "all") if j == 0 else ("all",)
            for scope in scopes:
                r = summary[section, scope]
                r["six"] += 1
                r["n2304"] += n == HM
            if len(center) != 4:
                continue
            hm = center[1:3] == "حم"
            root = isqrt(n)
            square = root * root == n
            for scope in scopes:
                r = summary[section, scope]
                r["four"] += 1
                r["squares"] += square
                r["four2304"] += n == HM
                if hm:
                    r["hm"] += 1
                    r["hit"] += n == HM
            if not square and not hm:
                continue
            if hm:
                gap = abs(n - HM)
                for scope in scopes:
                    key = (section, scope)
                    if gap and gap <= closest.get(key, 10**7):
                        if closest.get(key, 10**7) > gap:
                            near[key] = []
                        closest[key] = gap
                        near[key].append(
                            dict(
                                section=section,
                                scope=scope,
                                pin=pin,
                                p=p,
                                word=j + 1,
                                third=center,
                                total=n,
                                delta=n - HM,
                            )
                        )
                if n == HM:
                    hmrows.append((pin, p, j + 1))
            if not square:
                continue
            codes = []
            for tag, (a, b) in zip(PAIR_TAGS, INDICES, strict=True):
                if LETTERS[center[a]] + LETTERS[center[b]] != root:
                    continue
                codes.append(tag)
                for scope in scopes:
                    control[section, scope][tag] += 1
                    phrases[section, scope, tag].add(tuple(words[j : j + 6]))
            if not codes:
                continue
            detail.append(
                dict(
                    section=section,
                    pin=pin,
                    p=p,
                    word=j + 1,
                    third=center,
                    inside=center[1:3],
                    root=root,
                    total=n,
                    pairs=" ".join(codes),
                    middle=int("23" in codes),
                    primary=int(j == 0 and hm and n == HM),
                )
            )
    mainrows = []
    comps = []
    for key, r in sorted(summary.items()):
        sec, scope = key
        mainrows.append(
            dict(
                section=sec,
                scope=scope,
                **{
                    s: r[s]
                    for s in (
                        "six",
                        "n2304",
                        "four",
                        "four2304",
                        "squares",
                        "hm",
                        "hit",
                    )
                },
            )
        )
        for tag in PAIR_TAGS:
            comps.append(
                dict(
                    section=sec,
                    scope=scope,
                    indices=tag,
                    hits=control[key][tag],
                    distinct=len(phrases[sec, scope, tag]),
                )
            )
    out.mkdir(parents=True, exist_ok=True)
    c.write(out / "six.csv", mainrows)
    c.write(out / "positions.csv", comps)
    c.write(out / "all-squares.csv", detail)
    c.write(out / "nearest.csv", [r for key in sorted(near) for r in near[key]])
    print("Every hit", hmrows[:36], "count", len(hmrows))
    print("All interior hits", sum(r["middle"] for r in detail))
    return mainrows, comps, detail


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), HERE)
