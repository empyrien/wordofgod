"""Apply the frozen continuation checks to all 478 instances.
python3 -B single_longer.py RAW OUTPUT PRIVATE
"""

import re
import sys
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from pathlib import Path

from name_variants import CORE, find
from numeral_advice import alphabet, records, write
from opening_pair import plain
from stream import representatives

BASE = "الله الذي لا اله الا هو"
P = BASE + " القاهر الظاهر"
A = BASE + " الملك السلطان"
CALL = "اللهم صل علي ذات حروف السبع"
BEFORE = ("العزيز المحبوب", "له الاسما الحسن[يا]", "يسبح")


def trial(s, whole):
    if whole:
        return "[وف]?" + s + r"(?= |$)"
    return "[وف]?" + s.replace(" ", "")


def score(first, after, whole):
    if whole:
        first = " ".join(w for w in first if w != "و")
        after = " ".join(w for w in after if w != "و")
    else:
        first = "".join(w for w in first if w != "و")
        after = "".join(w for w in after if w != "و")

    def has(s):
        return bool(re.match(trial(s, whole), after))

    prev = 0
    for s in BEFORE:
        m = re.search((r"(?:^| )" if whole else "") + trial(s, whole), first[prev:])
        if m is None:
            break
        prev += m.end()
    else:
        prev = -1
    left = prev == -1
    rite = bool(re.search((r"(?:^| )" if whole else "") + trial(CALL, whole), after))
    return list(map(int, [has(BASE), has(P), has(A), left, rite, left and rite]))


def test():
    r = "فالعزيز المحبوب له الاسما الحسنا يسبح له من في السموات".split()
    z = ("را تلاوت اللهم صل علي ذات حروف السبع").split()
    assert score(r, z, True)[-1]
    assert score(r, z, False)[-1]
    assert not score(r[::-1], z, True)[-1]
    assert not score(r[::-1], z, False)[-1]
    assert not score(r, z[:-1], True)[-1]
    assert score([], P.split(), True) == [1, 1, 0, 0, 0, 0]
    assert score([], A.split(), True) == [1, 0, 1, 0, 0, 0]
    assert not score([], ["له"] + P.split(), False)[0]
    assert score([], ["".join(P.split())], False)[1]
    assert not score([], ["".join(P.split())], True)[1]


def run(r, o, d):
    test()
    o.mkdir(parents=True, exist_ok=True)
    d.mkdir(parents=True, exist_ok=True)
    primary = representatives(r)
    _, v = alphabet(r)
    v = [plain(w) for w in v]
    out = []
    sheets = []
    for p, g, l, b, u in records(r, ("BB", "BH")):
        x = [v[t] for t in u]
        hits = list(find(x))
        if not hits:
            continue
        alltext = "".join(x)
        ends = [0]
        for w in x:
            ends.append(ends[-1] + len(w))
        for i, j, pre, longer, exact, letter in hits:
            m = CORE.match(alltext, letter - 1)
            assert m
            begin = bisect_right(ends, letter - 1) - 1
            left = alltext[ends[begin] : letter - 1]
            right = alltext[m.end() : ends[j + 1]]
            before = [w for w in x[:begin] if w != "و"]
            after = [w for w in x[j + 1 :] if w != "و"]
            # Include any residual characters in the same token in the spacing check.
            if left and left != "و":
                before.append(left)
            if right and right != "و":
                after.insert(0, right)
            bef = before[-25:]
            aft = after[:15]
            for mode in ("tokens", "joined"):
                if mode == "tokens" and not exact:
                    continue
                z = score(bef, aft, mode == "tokens")
                out.append(
                    [
                        p,
                        g,
                        int(p in primary),
                        bisect_right(b, i) + 1,
                        i + 1,
                        longer,
                        pre,
                        mode,
                        len(aft),
                        *z,
                        sha256(" ".join(aft).encode()).hexdigest(),
                    ]
                )
                if mode == "joined" and (longer or any(z)):
                    sheets.append((p, i + 1, " ".join(bef), " ".join(aft)))
    assert sum(a[7] == "joined" for a in out) == 478
    for p, k, idx in [("BB00001", 460, 10), ("BB00020", 48, 11), ("BB00020", 15, 14)]:
        assert any(a[0] == p and a[3] == k and a[7] == "joined" and a[idx] for a in out), (
            p,
            k,
            idx,
        )
    write(
        o,
        "longer-all",
        "pin family representative paragraph first living opening mode available base persian arabic before bless both after_hash",
        out,
    )
    write(d, "longer-check", "pin first before after", sheets)
    summary = []
    for prefix in ("BB", "BH"):
        for mode in ("tokens", "joined"):
            for subset in ("all", "others", "long"):
                z = [
                    a
                    for a in out
                    if a[0].startswith(prefix)
                    and a[7] == mode
                    and (
                        subset == "all"
                        or (subset == "long" and a[5])
                        or (subset == "others" and a[0] not in ("BB00001", "BB00020"))
                    )
                ]
                summary.append(
                    [
                        prefix,
                        mode,
                        subset,
                        len(z),
                        len({a[0] for a in z}),
                        sum(a[8] < 8 for a in z),
                        *[sum(a[i] for a in z) for i in range(9, 15)],
                    ]
                )
    write(
        o,
        "longer-summary",
        "panel mode subset rows works short8 base persian arabic before bless both",
        summary,
    )
    print(Counter(a[0] for a in out if a[7] == "joined" and any(a[9:15])))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
