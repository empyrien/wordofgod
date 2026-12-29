"""Retrieve all other forms of 'count' and the explicit collective form.
Work from the prepared BB/BH inventory. Reinsert printed digits for reading.
No arithmetic is used here to choose a word or a context.
"""

import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

from numeral_advice import alphabet, records, write
from witness_cards import h, inv, numeric

P = r"[وف]?(?:[بكل]?(?:ال)?|لل)"
COUNT = re.compile(
    P + r"(?:عد[هة]|عدت(?:ه|ها|هما|هم|هن|ي|كم|كن|نا)|عده(?:اش|شان|مان|تان|ش|اي|ام|ات|ها))"
)
OTHER = re.compile(
    P
    + r"(?:قدرها?|مقدارها?|قيمت(?:ها?|ش)|حساب(?:ها?|ش)|عداد|مجموع|محاسب|حاسب[هة]|ابجد|شمار[هةش]?|تعداد[هي]|عددش)"
)
SECOND = re.compile(r"[وف]?بحروف")
BALANCE = re.compile(P + r"حساب")
FUSED = re.compile(r"عدت(?:هما|هم|ها|ه)")
ALL = re.compile(r"صور(?:ت|ة|ه)(?:ال)?جامع[هة]|صور(?:ت|ة|ه)الجمع(?!ي[هة])")
ADD = re.compile(r"(?:زاد|ازد[اي]د|اضاف|افز[وا]|واحد|يک|يك|زيد|[فوتني]?زد)")
NAME = re.compile(P + r"(?:اسم(?:اء?|ه|ها)?|كلم[هة]|نام(?:ش)?|حرف|حروف|لقب|عدد|مسم[يا])")
DEF = re.compile(r"[وف]?[بك]?ال.{2,}|[وف]?لل.{2,}")
INT = re.compile(
    r"(?:[وفب]?)(?:ال)?(?:[ثت]لاث|ثلث|اربع|خمس|ست|سبع|ثمان|تسع|عشر|واحد|واحده|احد|اثن|اثنت|مئ|ماي|ما[ءئ]|الفين|مات|خمسين|ثمانين|ثمانون|ثمانيه|ثلثم|ثلاثم|اربعما|خمسم|ستم|سبعم|ثمانم|تسعم|ثمن|تسعه|هشتاد|شصت|چهل|سيصد|دويست|هزار|پانصد)"
)
SPEC = re.compile(
    r"عدد|حساب|حرف|حروف|اسم|حس[بپ]|اعداد|الجمل|كبير|صغير|اوسط|ابجد|استنطاق|مراتب|ازدياد|تسع[هة]|بها[ء]?$"
)


def form(w):
    if COUNT.fullmatch(w):
        if w.startswith("وعدت"):
            return "promise"
        if re.fullmatch("[وف]?(?:[بكل]|لل)(?:ال)?عدت.+", w):
            return "prefix"
        if "عدت" in w:
            return "pronominal"
        return "noun"
    if FUSED.search(w):
        return "embedded"
    if OTHER.fullmatch(w) or SECOND.fullmatch(w):
        return "other"
    return ""


def sites(x, indices):
    cuts = []
    n = 0
    for w in x:
        n += len(w)
        cuts.append(n)
    s = "".join(x)
    for i, kind in indices.items():
        yield i, i, kind
    for m in FUSED.finditer(s):
        i = bisect_right(cuts, m.start())
        j = bisect_right(cuts, m.end() - 1)
        if j > i:
            yield i, j, "split"
    for m in ALL.finditer(s):
        i = bisect_right(cuts, m.start())
        j = bisect_right(cuts, m.end() - 1)
        yield i, j, "whole"
    for i, w in enumerate(x):
        if BALANCE.fullmatch(w):
            if i and x[i - 1] in ("در", "ودر"):
                yield i - 1, i, "formula"
            if i + 1 < len(x) and x[i + 1] in ("الجمل", "جمل"):
                yield i, i + 1, "formula"
        if "حسابالجمل" in w or "درحساب" in w:
            yield i, i, "formula"


def shown(x, b, d, a, t, i, z):
    q = []
    for j in range(a, t):
        if j in b and j != a:
            q.append("¶")
        q.extend(d.get(j, ()))
        q.append(("‹" if j == i else "") + x[j] + ("›" if j == z else ""))
    if t == len(x):
        q.extend(d.get(t, ()))
    return " ".join(q)


def collect(r, col):
    _, v = alphabet(r)
    labels = {i: form(w) for i, w in enumerate(v)}
    number = {w for w in v if numeric(w) or INT.match(w)}
    names = {w for w in v if NAME.fullmatch(w)}
    defs = {w for w in v if DEF.fullmatch(w)}
    spec = {w for w in v if SPEC.search(w)}
    add = {w for w in v if ADD.search(w)}
    todo = {}
    for p, f, l, b, u in records(r, ("BB", "BH")):
        x = [v[t] for t in u]
        indices = {i: labels[t] for i, t in enumerate(u) if labels[t]}
        marks = sorted(set(sites(x, indices)))
        if marks:
            todo[p] = (f, l, b, x, marks)
    out = []
    for p, meta, raw in inv.records(col):
        if p not in todo:
            continue
        f, l, b, x, marks = todo.pop(p)
        paras = inv.paragraphs(raw)
        assert len(paras) == len(b)
        digits = defaultdict(list)
        tokens = []
        for k, z in enumerate(paras):
            for s in re.split(r"(\d+)", z):
                if s.isdigit():
                    digits[len(tokens)].append(s)
                else:
                    tokens.extend(inv.normalize(s).split())
            assert len(tokens) == b[k]
        assert tokens == x
        stops = set(b)
        for i, j, kind in marks:
            a = max(0, i - 40)
            t = min(len(x), j + 41)
            body = x[a:t]
            flags = []
            if any(a <= q < t or (q == t == len(x)) for q in digits):
                flags.append("digit")
            if any(w in number for w in body):
                flags.append("number")
            if any(w in defs for w in body):
                flags.append("article")
            if any(w in names for w in body):
                flags.append("name")
            if any(w in spec for w in body):
                flags.append("cue")
            if any(w in add for w in body):
                flags.append("addition")
            if any(w in spec for w in x[max(0, i - 8) : j + 9]):
                flags.append("near")
            if (
                kind == "whole"
                and "صورتجامعه" not in "".join(x[i : j + 1])
                and "صورةالجمع" not in "".join(x[i : j + 1])
            ):
                flags.append("whole-spelling")
            s = shown(x, stops, digits, a, t, i, j)
            out.append(
                (
                    h(f"other28 {p} {i} {kind}"),
                    p,
                    f,
                    l,
                    bisect_right(b, i) + 1,
                    i + 1,
                    j + 1,
                    a + 1,
                    t,
                    kind,
                    " ".join(flags),
                    s,
                )
            )
    assert not todo
    return sorted(out)


def test():
    assert [
        form(w)
        for w in "عدته وعدته بعدته فبعدتها عدتها عدتهما عدتهم عدة عده عدهشان ومقدارها وبحروف".split()
    ] == [
        "pronominal",
        "promise",
        "prefix",
        "prefix",
        "pronominal",
        "pronominal",
        "pronominal",
        "noun",
        "noun",
        "noun",
        "other",
        "other",
    ]
    assert form("واعدته") == "embedded"
    assert list(sites("وعد ته با واحد صورت جامعه صوره الجمع".split(), {})) == [
        (0, 1, "split"),
        (4, 5, "whole"),
        (6, 7, "whole"),
    ]
    assert list(sites("في حساب الجمل ودر حساب".split(), {})) == [
        (1, 2, "formula"),
        (3, 4, "formula"),
    ]


def run(r, col, o, d):
    test()
    o.mkdir(parents=True, exist_ok=True)
    d.mkdir(parents=True, exist_ok=True)
    pub = []
    private = []
    seen = {}
    for n, (_, p, f, l, k, i, j, a, t, kind, flags, s) in enumerate(collect(r, col), 1):
        q = f"C{n:04d}"
        seen.setdefault(s, q)
        pub.append([q, p, f, l, k, i, j, a, t, kind, flags, seen[s], h(s)])
        private.append([q, p, k, i, kind, flags, s])
    write(
        o,
        "other-index",
        "code pin family estimated_language paragraph first_word last_word begin end kind cues first sha256",
        pub,
    )
    write(d, "other-cards", "code pin paragraph first_word kind cues text", private)
    print(len(pub), len(seen))
    print(Counter((z[1][:2], z[9]) for z in pub))
    print(Counter(z[9] for z in pub if "digit" in z[10] or "number" in z[10]))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
