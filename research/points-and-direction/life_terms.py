"""Literal spelling, context and same-work controls for the two repeated passages."""

from collections import Counter, defaultdict
from difflib import SequenceMatcher
from fractions import Fraction
from math import comb
import re
import sys
from connector import FAMILY
from copies import reference
from forecast import brl
from ladder import weight
from sources import table, save, works

FORMS = ("حيوتك", "حياتك")
TAG = re.compile(
    r"^[وف]?(?:[لبك]|ال|بال|لل)?(?:حي[او][تهة]|زندگ[اي]|حيات|زندكاني|زندگاني)(?:ها|ه|ي|ك|كما|كم|كن|نا|هما|هم|هن|ام|ات|اش|مان|تان|شان)?$"
)
MARK = re.compile(
    r"صع[و]?د|ارتحل|توفي|وفا[تهة]|موت|^[وفب]?(?:مات|ممات)|فوت|قيام[تهة]|بعث|رحلت|وافات|درگذشت|ارتحال"
)
RECALL = re.compile("ذكر|مذكور|ياد")
# Explicit phrase plus extensions with other personal endings.
AFTER = re.compile(
    r"^(?:ارتقا[يئء]|صعود|وفا[تهة]|ممات|موت|ارتحال|انتقال|عروج|رحلت|درگذشت)(?:ها|ه|ي|ك|كما|كم|كن|نا|هما|هم|هن|م|ت|ش|ام|ات|اش|مان|تان|شان)?$"
)
PERSONAL = re.compile("اولك و ?اخرك و ?ظاهرك و ?باطنك")
OTHER = re.compile("^(?:و|ف)?(?:ال)?(?:اول|اولي|اخر|اخري)$")
BOOKS = ("BH04647", "BH00595", "BH02188", "BH00556")


def frame(w, expanded):
    def choices(t):
        return {t, "و" + t, "ف" + t} if expanded else {t}

    outer = choices("الاعلي")
    inner = choices("ربك")
    aa = [i for i, t in enumerate(w) if t in outer]
    bb = [i for i, t in enumerate(w) if t in inner]
    inside = set()
    markers = set()
    for n, i in enumerate(aa):
        ends = [r for r in aa[n + 1 :] if 4 <= r - i <= 249]
        if not ends:
            continue
        # Union over all matched markers in a record.
        line = [j for j in bb if i < j < ends[-1]]
        if len(line) < 2 or line[-1] - line[0] < 2:
            continue
        inside.update(range(line[0] + 1, line[-1]))
        markers.add(i)
        markers.update(
            r for r in ends if r > line[0] + 2 and any(line[0] + 1 < v < r for v in line[1:])
        )
        markers.update(r for r in line if line[0] + 1 < r or r < line[-1] - 1)
    return aa, bb, inside, markers


def sides(aa, bb, i):
    before = [n for n in bb if n < i]
    after = [n for n in bb if n > i]
    if not before or not after:
        return [], []
    left = [n for n in aa if n < before[-1]]
    right = [n for n in aa if n > after[0]]
    return ([left[-1], before[-1]] if left else []), ([after[0], right[0]] if right else [])


def contexts(x, dataset, rows, stats, controls):
    w = x.w
    fam = FAMILY.get(x.key, x.key)
    terms = [i for i, t in enumerate(w) if TAG.fullmatch(t)]
    target = [i for i in terms if w[i].lstrip("وف") in FORMS]
    numerical = [i for i, t in enumerate(w) if weight(t) == 444] if dataset == "BH" else []
    for side, expanded in (("literal", False), ("prefix", True)):
        if dataset != "BH" and not target:
            continue
        a, b, slots, markers = frame(w, expanded)
        stats[dataset + "/" + side]["records_with_frame"] += int(bool(slots))
        free = slots - markers
        if dataset == "BH":
            s = stats[side + "/exposure"]
            s["total"] += len(w)
            s["inside"] += len(slots)
            s["free"] += len(free)
            s["protected"] += len(markers)
            for t in ("k", "tk", "any"):
                end = {"k": "ك", "tk": "تك", "any": ""}[t]
                s[t] += sum(len(token) == 5 and token.endswith(end) for token in w)
                s[t + "/inside"] += sum(len(w[i]) == 5 and w[i].endswith(end) for i in free)
            for i in set(terms + numerical):
                r = w[i]
                for tag in {
                    r,
                    "@life" if i in terms else "@other",
                    "@444" if weight(r) == 444 else "@life",
                }:
                    kind = controls[side, tag]
                    kind["all"] += 1
                    kind["frames"] += bool(slots)
                    kind["bounded"] += i in slots
                    kind["in_" + x.key] += int(i in slots)
            if target:
                for form in FORMS:
                    if form not in w:
                        continue
                    for name, fn in {
                        "all": lambda t, i: 0,
                        "length": lambda t, i: len(t),
                        "k": lambda t, i: (len(t), t[-1:]),
                        "tk": lambda t, i: (len(t), t[-2:]),
                        "paragraph": lambda t, i: x.at[i][0],
                        "local": lambda t, i: i // 50,
                        "local_tk": lambda t, i: (i // 50, len(t), t[-2:]),
                    }.items():
                        cells = defaultdict(Counter)
                        for i, t in enumerate(w):
                            if i in markers:
                                continue
                            v = cells[fn(t, i)]
                            v["n"] += 1
                            v["m"] += int(t == form)
                            v["s"] += int(i in free)
                            v["observed"] += int(i in free and t == form)
                        prob = Fraction(1)
                        available = span = 0
                        for z in cells.values():
                            if not z["m"]:
                                continue
                            available += z["n"]
                            span += z["s"]
                            prob *= Fraction(comb(z["n"] - z["m"], z["s"]), comb(z["n"], z["s"]))
                        rows["slots"].append(
                            [
                                x.key,
                                side,
                                form,
                                name,
                                len(w),
                                len(markers),
                                len(slots),
                                available,
                                span,
                                w.count(form),
                                sum(c["observed"] for c in cells.values()),
                                str(1 - prob),
                            ]
                        )
        for i in target:
            lo = max(0, i - 50)
            hi = min(len(w), i + 51)
            marks = [
                n
                for n in range(lo, hi)
                if MARK.search(w[n])
                or w[n : n + 2] == ["الرفيق", "الاعلي"]
                or w[n : n + 2] == ["عن", "الدنيا"]
            ]
            extra = [n for n in range(lo, hi) if "ارتقائ" in w[n]]
            names = [n for n in range(lo, hi) if OTHER.fullmatch(w[n])]
            left, right = sides(a, b, i)
            grouping = left + [i] + right
            z = [
                n
                for n in range(max(0, i - 100), min(len(w), i + 101))
                if w[n] in ("اولك", "واولك")
                and PERSONAL.match(" ".join(w[n : n + 8]).removeprefix("و"))
            ]
            rows["sites"].append(
                [
                    dataset,
                    x.key,
                    fam,
                    side,
                    x.loc(i),
                    w[i],
                    len(w),
                    x.refs(grouping),
                    grouping[-1] - grouping[0] + 1 if len(grouping) == 5 else "",
                    int(i in slots),
                    x.refs(marks),
                    " ".join(w[n] for n in marks),
                    x.refs(extra),
                    x.refs(names),
                    " ".join(w[n] for n in names),
                    x.refs(z),
                    " ".join(w[max(0, i - 2) : i + 3]),
                ]
            )
    for i, t in enumerate(w):
        if t not in ("بعد", "وبعد", "فبعد", "پس", "وپس", "بعداز"):
            continue
        j = i + 1 + int(w[i + 1 : i + 2] == ["از"])
        if j >= len(w) or not AFTER.fullmatch(w[j]):
            continue
        back = [n for n in terms if i - 50 <= n < i]
        sec = [r for r in range(max(0, i - 10), i) if RECALL.search(w[r])]
        stats[dataset + "/after"]["all"] += 1
        stats[dataset + "/after"]["mention"] += int(bool(sec))
        if not back and w[j] != "ارتقائك":
            continue
        for p in back or [None]:
            pre = [r for r in range(max(0, p - 10), p) if RECALL.search(w[r])] if p is not None else []
            rows["after"].append(
                [
                    dataset,
                    x.key,
                    fam,
                    x.loc(p) if p is not None else "",
                    w[p] if p is not None else "",
                    x.loc(i),
                    w[j],
                    x.refs(pre),
                    x.refs(sec),
                    int(any(r < s for r in pre for s in sec)),
                    int(bool(pre and sec and pre[-1] < p < sec[-1])) if p is not None else 0,
                ]
            )
    if dataset == "BH":
        for i in target:
            if w[i] not in FORMS:
                continue
            for width in (2, 5, 10):
                before = w[max(0, i - width) : i]
                after = w[i + 1 : i + width + 1]
                rows["near"].append(
                    [
                        x.key,
                        x.loc(i),
                        w[i],
                        width,
                        int("ربك" in before),
                        int("ربك" in after),
                        int("الاعلي" in before),
                        int("الاعلي" in after),
                    ]
                )


def aligned(texts):
    a, b = texts["BH00595"], texts["BH02188"]
    i = a.at.index((12, 1))
    j = b.at.index((2, 1))
    matcher = SequenceMatcher(None, a.w[i:], b.w[j:], autojunk=False)
    pairs = []
    for flag, m, n, r, s in matcher.get_opcodes():
        if flag != "equal":
            pairs.append(
                [
                    flag,
                    a.loc(i + m),
                    b.loc(j + r),
                    " ".join(a.w[i + m : i + n]),
                    " ".join(b.w[j + r : j + s]),
                ]
            )
    u, v = texts["BH04647"], texts["BH00595"]
    comparison = SequenceMatcher(None, u.w, v.w, autojunk=False)
    overlaps = []

    def same(s, t):
        for n, (a, b) in enumerate(zip(s, t)):
            if a != b:
                return n
        return min(len(s), len(t))

    for ps, qs in [
        (
            [(2, 10), (4, 19), (4, 23), (4, 53), (4, 54)],
            [(12, 43), (13, 12), (13, 92), (13, 110), (14, 44)],
        ),
        (
            [(2, 10), (4, 19), (4, 23), (4, 53), (4, 54)],
            [(12, 56), (13, 12), (13, 92), (13, 110), (14, 44)],
        ),
    ]:
        for left_ref, r in zip(ps, qs):
            h = u.at.index(left_ref)
            j2 = v.at.index(r)
            assert u.w[h] == v.w[j2]
            overlaps.append(
                [
                    u.w[h],
                    u.loc(h),
                    v.loc(j2),
                    same(u.w[:h][::-1], v.w[:j2][::-1]),
                    same(u.w[h + 1 :], v.w[j2 + 1 :]),
                ]
            )
    return dict(
        lengths=[len(a.w) - i, len(b.w) - j],
        agreement=matcher.ratio(),
        changes=pairs,
        overlap=overlaps,
        longest=tuple(comparison.find_longest_match()),
    )


def main(collection, volumes, typed):
    rows = defaultdict(list)
    stats = defaultdict(Counter)
    texts = {}
    controls = defaultdict(Counter)
    for dataset, source in (
        ("pi", works(collection)),
        ("BRL", brl(volumes)),
        ("typed", reference(typed)),
    ):
        for x in source:
            tag = x.author if dataset == "pi" else dataset
            if x.key in BOOKS:
                texts[x.key] = x
            contexts(x, tag, rows, stats, controls)
    for (mode, form), s in controls.items():
        rows["forms"].append(
            [
                mode,
                form,
                weight(form),
                s["all"],
                s["frames"],
                s["bounded"],
                sum(1 for k, v in s.items() if k.startswith("in_") and v),
            ]
        )
    for name, header in {
        "sites": "panel source family mode at form length nearest span inside marker_at markers extra first_last_at first_last quartet local",
        "near": "source at form width lord_before lord_after high_before high_after",
        "slots": "source mode form stratum words markers inside pool places count observed probability",
        "after": "panel source family at word after complement before1 before2 two straddled",
        "forms": "mode form weight count in_framed_work inside works_with_hit",
    }.items():
        table("your-" + name + ".csv", header, rows[name])
    save("your-life.json", dict(alignment=aligned(texts), counts=stats))
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
