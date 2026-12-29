"""Where is an order specified? Lexical signals only. Inspect the referenced passages.
python3 -B precedence.py RAW OLDER OUT PRIVATE
"""

import re
import sys
from collections import Counter
from functools import cache
from hashlib import sha256
from pathlib import Path

from four_given import PANELS, books
from numeral_advice import write

PREFIX = "(?:[وف]?[بلك]?(?:ال|ل)?)"
SUFFIX = "(?:ه|ها|هم|هما|ي|كم|نا|ك|هن)?"
LEX = {
    "T": "توحيد|وحداني[ةهت]|احدي[ةهت]",
    "P": "نبو[ةهت]",
    "H": "ولاي[ةهت]",
    "F": "شيع[ةهت]|تشيع",
    "3": "ثالث|ثالث[هةت]|ثلت|ثالثا|ثالثي|سوم",
    "2": "ثاني|ثان|ثاني[هةت]|ثانيا|دوم",
    "A": "علي|عليا|عليي",
    "M": "محمد|محمدا|محمدي",
    "N": "اسم|اسماء|نام|اسمي",
    "W": "كلمة|كلمه|كلمت|حرف|لفظ|كلمات|اسم|اسمه|نام",
}
LEX = {k: re.compile(PREFIX + "(?:" + s + ")" + SUFFIX + "$") for k, s in LEX.items()}
REL = {
    "before": r"[وفب]?(?:من)?(?:قبل(?:ه|ها|هما|هم)?|قبلا|پيش|پيشتر|مقدم|مقدما)",
    "after": r"[وفب]?(?:من)?(?:بعد(?:ه|ها|هما|هم)?|بعدا|پس|موخر|متاخر)",
    "rank": r"[وف]?(?:ال)?(?:تقديم|تقدم|تقدمت|اقدم|قدمت|قدمنا|يقدم|يقدمون|قدم|يقدمن|قدموا|مقدمه|مقدمة|سبقت|سبق|اسبق|يسبق|تسبق|سبقه|تفضيل|يفضل|اخرت|اخرنا|تاخير|تاخر|يوخر|يؤخر|تؤخر|تقدمه|مسبوق)",
}
REL = {k: re.compile(s + "$") for k, s in REL.items()}


@cache
def tag(x):
    return {k for k, y in {**LEX, **REL}.items() if y.fullmatch(x)}


def cue(tags, i, j):
    d = []
    for k in range(max(0, i - 8), min(len(tags), j + 6)):
        for r in REL:
            # Most before/after forms name the second object directly. Also test
            # predicative uses on the right or preposed comparatives separately.
            if r in tags[k] and (
                i < k < j or r == "rank" or k >= j and k <= j + 3 or k < i and k >= i - 4
            ):
                d.append((0 if i < k < j else 1, min(abs(i - k), abs(j - k)), r, k))
    if not d:
        return "", -1
    _, _, r, k = min(d)
    return r, k


def scan(w):
    n = len(w)
    tags = list(map(tag, w))
    # Record every tight, independent four-abstract series regardless of order.
    ts = [(i, k) for i, t in enumerate(tags) if t for k in "TPHF" if k in t]
    for (a, x), (b, y), (c, z), (d, v) in zip(ts, ts[1:], ts[2:], ts[3:]):
        if d - a <= 40 and len({x, y, z, v}) == 4:
            yield "four", x + y + z + v, a, d, "", -1
    for i, t in enumerate(tags):
        if not t:
            continue
        for typ, a, b in [("ordinal", "2", "3"), ("office", "P", "H"), ("person", "A", "M")]:
            if a not in t and b not in t:
                continue
            x, y = (a, b) if a in t else (b, a)
            for j in range(i + 1, min(n, i + (11 if typ == "person" else 21))):
                if y not in tags[j]:
                    continue
                r, k = cue(tags, i, j)
                if typ == "ordinal" and not r:
                    continue
                if typ == "person":
                    # Prepared علي can also be a preposition. Keep ambiguous candidates for inspection.
                    if not r and not (
                        j - i <= 3 and any("N" in u for u in tags[max(i - 4, 0) : j + 3])
                    ):
                        continue
                    if not (
                        i < k < j
                        or j - i <= 3
                        or any(u & {"N", "P", "H"} for u in tags[max(i - 8, 0) : j + 9])
                    ):
                        continue
                yield typ, x + y, i, j, r, k


def run(raw, older, out, priv):
    for folder in out, priv:
        folder.mkdir(parents=True, exist_ok=True)
    rows = []
    read = []
    tot = Counter()
    sizes = Counter()
    for p, f, l, w, ref in books(raw, older):
        g = p[:2]
        sizes[g] += 1
        sizes[g + "words"] += len(w)
        xs = list(scan(w))
        roles = [(i, j) for typ, s, i, j, _, _ in xs if typ == "office"]
        for typ, s, i, j, r, k in xs:
            lo = max(0, min(i, k if k >= 0 else i) - 16)
            hi = min(len(w), max(j, k) + 17)
            tt = [tag(u) for u in w[lo:hi]]
            name = int(any("N" in q for q in tt))
            name2 = int(any("N" in tag(u) for u in w[max(0, i - 3) : j + 1]))
            close = int(any(u >= i - 120 and v <= j + 120 for u, v in roles))
            # Allow distant same-case references in a work for a second review.
            related = int(bool(roles))
            ins = int(i < k < j)
            excerpt = " ".join(w[lo:hi])
            label = typ + "-" + p + "-" + str(i + 1) + "-" + str(j + 1)
            rows.append(
                [
                    label,
                    p,
                    f,
                    l,
                    ref(i),
                    ref(j),
                    i + 1,
                    j + 1,
                    typ,
                    s,
                    r,
                    k + 1,
                    ins,
                    name2,
                    name,
                    close,
                    related,
                    sha256(excerpt.encode()).hexdigest(),
                ]
            )
            read.append(
                [
                    label,
                    p,
                    ref(i),
                    typ,
                    s,
                    r,
                    ins,
                    name2,
                    name,
                    close,
                    related,
                    " ".join(w[i : j + 1]),
                    excerpt,
                ]
            )
            for value in [
                typ,
                typ + "-cue" if r else "",
                typ + "-name" if name and r else "",
                typ + "-close" if close else "",
            ]:
                if value:
                    tot[g, value] += 1
    head = "four ordinal ordinal-cue ordinal-name office office-cue office-name person person-cue person-name person-close"
    write(
        out,
        "before-counts",
        "panel records words " + head,
        [[g, sizes[g], sizes[g + "words"], *[tot[g, t] for t in head.split()]] for g in PANELS],
    )
    write(
        out,
        "before-windows",
        "id work family language para1 para2 start end group order marker at internal name_tight name16 roles120 role_work sha256",
        rows,
    )
    write(
        priv,
        "before-review",
        "id work para group order marker internal name_tight name16 roles120 role_work literal context",
        read,
    )
    assert len({a[0] for a in rows}) == len(rows)
    for p, h, s in [
        ("BB00003", 1459, "32"),
        ("BB00183", 16, "32"),
        ("BB00012", 102, "HP"),
        ("BH00020", 41, "HP"),
        ("BH00020", 41, "AM"),
        ("BB00183", 16, "TPHF"),
    ]:
        assert any(v[1] == p and v[4] == h and v[9] == s for v in rows), (p, h, s)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
