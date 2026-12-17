"""Counting instructions and two fixed transfer tests. See switch-plan.md."""

import gzip
import hashlib
import itertools
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from states import HASHES, LETTERS, alpha, ab, val, read, numbers, family, write


def digits(n):
    return sum(map(int, str(n)))


def profile(s):
    cells = [ab[c] for c in s if c != " "]
    large = sum(cells)
    mid = sum(map(digits, cells))
    return [large, mid, (large - 1) % 9 + 1]


def subset(s):
    letters = list(itertools.combinations(s, 5))
    return ["".join(c) for c in letters if val("".join(c)) == 361]


def examples():
    seq = numbers()["openings"]
    names = dict(
        zip(LETTERS, "الف لام ميم صاد را كاف ها يا عين طا سين حا قاف نون".split())
    )
    types = list(dict.fromkeys(seq))
    modes = {}
    for name, items in [("all", seq), ("groups", types), ("letters", list(LETTERS))]:
        w = "".join(items)
        modes[name] = dict(
            units=len(items),
            chars=len(w),
            short=sum(len(names[c]) for c in w),
            hamza=3 * len(w),
            large=val(w),
        )
    assert modes["groups"]["short"] == 103 and modes["letters"]["large"] == 693
    tri = {
        s: profile(s)
        for s in [
            "الله",
            "احد",
            "صمد",
            "الصمد",
            "الوحيد",
            "الواحد",
            "وحيد",
            "واحد",
            "المص",
            "المر",
            "المص المر",
            "المصر",
            "المصرا",
            "بالمصر",
            "كل شيء",
            "كلل شيء",
            "كل شييء",
            "كل شي",
            "كل شئ",
            "كل شيئ",
            "المتكبر",
            LETTERS,
        ]
    }
    assert (
        tri["المصر"] == [361, 19, 1]
        and tri["كل شيء"] == [361, 10, 1]
        and tri["وحيد"] == [28, 19, 1]
    )
    pairs = {}
    for a, b in itertools.combinations(types, 2):
        s = "".join(dict.fromkeys(a + b))
        if val(s) == 361:
            pairs[a + " " + b] = profile(s)
    return dict(
        counts=modes,
        profiles=tri,
        unions=pairs,
        subsets={k: {s: profile(s)[1] for s in subset(k)} for k in (LETTERS, alpha)},
    )


# Normalized PI whitespace tokens. Retain the original position of every match.
KULL = re.compile(r"(?<!\S)[وفبلك]*كل ?ش(?:يي? ?[ءئ]?|ئ|ء)(?!\S)")
ONE = re.compile(r"[وفبل]?(?:ال)?واحد")
RETURN = re.compile(
    r"[وف]?(?:(?:س?[تينا]?رجع(?:ت|وا|ون|ن|ان|ا|نا|تم|تن|تما|هما|ين|نه)?|ارجع(?:وا|ن|ي)?)(?:ه|هم|كم|ها|ك)?|رجوع(?:ش|شان|ي|ت)?|بازگشت(?:ه|ن|ند|م|ي|يم|يد)?)"
)
OFF = re.compile(
    r"(?<!\S)(?:[وفب]?(?:بلا|بدون|بغير) ?عدد|(?:و?من )?غير عدد|بي ?عدد)(?!\S)"
)
NUM = re.compile(r"عدد|اعداد|عدته|حساب|احسب|تحسب|يحسب|تشمر|شمرد|ابجد|جمل ")
NEG = re.compile(
    r"(?:غير|بلا|دون|بدون|بي|حذف) ?(?:ال)?(?:تكر|مكرر)|(?:لا|لم|لن|ما) ?[يتن]?حسب.{0,22}(?:مكرر|تكرار)|(?:مكرر|تكرار).{0,18}(?:نشمر|مشمر|محسوب نيست|نكن|حساب مكن|نشم)"
)
DOUBLE = re.compile(r"تشديد|تشدد|مشدد|شدد")
QUAL = re.compile(
    r"حرف|حروف|احرف|لام|الف|مقطعات|عدد|اعداد|حساب|حسب|اثبات|هفت|هشت|سبع|ثمان"
)
LEVEL = [
    re.compile(r"(?<!\S)[وفب]*(?:ال)?" + w + r"(?!\S)")
    for w in ("كبير", "اوسط", "صغير")
]
AFF = re.compile(r"(?:حروف|احرف) ?(?:ال)?اثبات(?!\S)")
TIMES = re.compile(r"(?<!\S)[وفب]?(?:ال)?واحد (?:في|در) (?:ال)?واحد(?!\S)")
FRAME = re.compile(r"[وف]?في")


def detect(s):
    p = {}
    for code, reg in [
        ("exclude", NEG),
        ("no_number", OFF),
        ("affirm", AFF),
        ("square", TIMES),
    ]:
        if m := reg.search(s):
            p[code] = m.start()
    if (m := DOUBLE.search(s)) and QUAL.search(s):
        p["double"] = m.start()
    levels = [m for pattern in LEVEL if (m := pattern.search(s))]
    if len(levels) >= 2 or (levels and NUM.search(s)):
        p["level"] = min(m.start() for m in levels)
    for m in KULL.finditer(s):
        if re.search(r"(?<!\S)[وفبل]*عدد ?(?:اسم )?$", s[: m.start()]):
            p.setdefault("count_all", m.start())
    return {key: s[:a].count(" ") + 1 for key, a in p.items()}


def litany(w):
    # Treat waw as a conjunction only in its expected position.
    hits = []
    for j, t in enumerate(w):
        if t not in ("كفي", "وكفي"):
            continue
        i = j
        n = 0
        while i < len(w):
            if n and w[i] == "و":
                i += 1
            elif n and w[i] != "وكفي":
                break
            if i + 3 >= len(w) or w[i] not in ("كفي", "وكفي") or w[i + 1] != "بالله":
                break
            i += 3
            if w[i] == "و":
                i += 1
                if i >= len(w):
                    break
            elif len(w[i]) < 2 or not w[i].startswith("و"):
                break
            n += 1
            i += 1
        if n:
            hits.append([n, j + 1])
    return max(hits, default=[0, 0], key=lambda a: a[0])


def bare(t):
    return t[2:] if len(t) > 2 and t.startswith("ال") and t != "الله" else t


def frames(w):
    for i in range(len(w) - 3):
        if (
            w[i + 2] == "الا"
            and FRAME.fullmatch(w[i])
            and val(w[i + 1]) > 0
            and val(w[i + 3]) > 0
        ):
            yield i + 1, w[i + 1], w[i + 3]


def structure(rows, strip):
    cases = defaultdict(list)
    for k, n, i, x, y in rows:
        a, b = (bare(x), bare(y)) if strip else (x, y)
        if a == b or profile(a)[0] == profile(a)[1]:
            continue
        cases[a, b].append([k, n, i])
    pairs = sorted(cases)
    left = np.array(
        [profile(x) + [digits(val(x))] for x, y in pairs], dtype=np.int64
    ).reshape(-1, 4)
    right = np.array([val(y) for x, y in pairs], dtype=np.int64)
    lengths = np.array([len(y) for x, y in pairs])
    blocks = [np.flatnonzero(lengths == length) for length in sorted(set(lengths))]
    actual = left == right[:, None]
    rng = np.random.default_rng(36119)
    sims = []
    for _ in range(9999):
        z = right.copy()
        for b in blocks:
            z[b] = rng.permutation(right[b])
        sims.append(int((left[:, 1] == z).sum()))
    matched = {
        label: [
            dict(x=x, y=y, positions=cases[x, y])
            for (x, y), b in zip(pairs, actual[:, j])
            if b
        ]
        for j, label in enumerate(["large", "middle", "small", "whole"])
    }
    return dict(
        occurrences=sum(map(len, cases.values())),
        unique=len(cases),
        hits=matched,
        observed=int(actual[:, 1].sum()),
        hist=Counter(sims),
        p=(1 + sum(v >= actual[:, 1].sum() for v in sims)) / 10000,
    )


def anchor_rows(s, w):
    for m in KULL.finditer(s):
        a = s[: m.start()].count(" ")
        b = a + len(m.group().split())
        assert " ".join(w[a:b]) == m.group()
        if a < 19 or b + 19 > len(w):
            continue
        prev = w[a - 19 : a]
        post = w[b : b + 19]

        def positions(reg, words):
            return [i + 1 for i, u in enumerate(words) if reg.fullmatch(u)]

        before = positions(RETURN, prev)
        after = positions(RETURN, post)
        prior = positions(ONE, prev)
        later = positions(ONE, post)
        off = [i for i in later if OFF.search(" ".join(post[i:]))]
        yield [a + 1, b, before, prior, after, later, off]


def returns(rows):
    pairs = defaultdict(dict)
    counts = Counter()
    for k, n, a, b, back, prior, ahead, later, off in rows:
        mark = bool(back)
        pairs[k].setdefault(mark, (bool(later), bool(prior)))
        counts["with" if mark else "without"] += 1
        if later:
            counts["yes_marked" if mark else "yes_unmarked"] += 1
        if prior:
            counts["prior_marked" if mark else "prior_unmarked"] += 1
        if ahead:
            counts["later_return"] += 1
        if ahead and later and min(ahead) < max(later):
            counts["return_then_one"] += 1
        if off:
            counts["one_then_off"] += 1

    def paired(i):
        t = Counter(
            int(d[True][i]) - int(d[False][i]) for d in pairs.values() if len(d) == 2
        )
        n = t[1] + t[-1]
        return dict(
            works=sum(t.values()),
            wins=t[1],
            losses=t[-1],
            ties=t[0],
            tail=sum(math.comb(n, z) for z in range(t[1], n + 1)) / 2**n,
        )

    single = {
        str(t): [len(v), sum(b[0] for b in v), sum(b[1] for b in v)]
        for t in (True, False)
        for v in [[d[t] for d in pairs.values() if t in d]]
    }
    return dict(windows=counts, first=single, forward=paired(0), backward=paired(1))


def fives(w, allowed):
    for i, t in enumerate(w):
        if len(t) > 5:
            continue
        s = ""
        for j in range(i, min(i + 5, len(w))):
            s += w[j]
            if len(s) >= 5:
                if len(s) == 5 and "".join(sorted(s)) in allowed:
                    yield (
                        i + 1,
                        j + 1,
                        " ".join(w[i : j + 1]),
                        profile(s)[1],
                        set(s) == set("المصر"),
                    )
                break


def study(path):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == HASHES[0]
    out = examples()
    allowed = {"".join(sorted(s)) for s in out["subsets"][alpha]}
    ledger = {}
    for auth in ("BB", "BH"):
        direct = defaultdict(list)
        seq = []
        fr = []
        fw = []
        ar = []
        pins = set()
        count = 0
        for k, n, s in read(path):
            if not k.startswith(auth) or k != family(k):
                continue
            pins.add(k)
            count += 1
            w = s.split()
            for label, pos in detect(s).items():
                direct[label].append([k, n, pos])
            if "كفي" in s and "بالله" in s:
                ct, j = litany(w)
                if ct:
                    seq.append([k, n, j, ct])
            if "الا" in s:
                fr.extend([k, n, *r] for r in frames(w))
            if "كل" in s:
                ar.extend([k, n, *r] for r in anchor_rows(s, w))
            if auth == "BH":
                fw.extend([k, n, *r] for r in fives(w, allowed))
        d = dict(
            records=len(pins),
            paragraphs=count,
            direct={label: len(v) for label, v in direct.items()},
            runs=Counter(r[-1] for r in seq),
            frames_raw=len(fr),
            bare=structure(fr, True),
            written=structure(fr, False),
            returns=returns(ar),
        )
        if auth == "BH":
            d["middle_by_five"] = {
                m: dict(
                    occurrences=len(v),
                    strings=len({r[4] for r in v}),
                    pins=len({r[0] for r in v}),
                    exact_set=sum(r[-1] for r in v),
                )
                for m in sorted({r[5] for r in fw})
                for v in [[r for r in fw if r[5] == m]]
            }
        out[auth] = d
        ledger[auth] = dict(direct=direct, runs=seq, frames=fr, anchors=ar, fives=fw)
        print(
            auth,
            d["direct"],
            d["runs"],
            d["frames_raw"],
            d["bare"]["observed"],
            d["returns"],
            d.get("middle_by_five"),
            flush=True,
        )
    return out, ledger


def save(out, results, loc):
    write(out / "switch-results.json", results)
    with (
        open(out / "switch-locations.json.gz", "wb") as f,
        gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as g,
    ):
        g.write(json.dumps(loc, ensure_ascii=False, separators=(",", ":")).encode())


if __name__ == "__main__":
    save(Path(sys.argv[2]), *study(sys.argv[1]))
