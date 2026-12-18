"""Check the masked prediction, numerical variants and reuse across texts."""

from collections import Counter, defaultdict
from pathlib import Path
from itertools import permutations, product
import re
import sys

from sentences import ab, normalize, save
from number_words import all_original, raw_digits
from materials import cache, load
from predict import COMPONENTS
from two_scales import num
from remainder import digest

BOOK = "BB00003"
NOTE = "BB00242"
A = ("BB00657", 8)
B = ("BH01460", 6)
ALTS = {
    "".join(p)
    for w in ["فاطمة", "فاطمه"]
    for p in permutations(w)
    if p[0] == "ف" and p[-1] in {"ة", "ه"}
}
RNG = {"note": (NOTE, 1, 10), "X.4": (BOOK, 4061, 4093), "X.5": (BOOK, 4094, 4120)}
TARGETS = [(NOTE, 9), (BOOK, 4093)]
KULL = re.compile(r"(?:ب)?عدد ?كل ?ش[يئء]{1,4}")
FORMULAS = {
    "witr": r"(?<!\w)(?:[وفلبك]|يا)?(?:ال)?وتر(?!\w)",
    "dal": r"(?<!\w)(?:[وفب])?(?:ال)?(?:دال|د|اربع[ةه]?|چهار)(?!\w)",
    "minus": r"(?:نقص|طرح|حذف|اسقط|استثن|كم ?كن|كسر|كاه)",
    "rb": r"(?:عدد|عد[ةه]|حساب) (?:حرفي? |اسم )?(?:ال)?را[ء]? ?(?:و ?)?(?:ال)?با[ء]?(?!\w)",
    "br": r"(?:عدد|عد[ةه]|حساب) (?:حرفي? |اسم )?(?:ال)?با[ء]? ?(?:و ?)?(?:ال)?را[ء]?(?!\w)",
    "nazi": r"(?:عدد|عد[ةه]|حساب) (?:حرفي? |اسم )?(?:ال)?نازع(?!\w)",
    "fatiq": r"فتيق",
    "three": r"(?:ازدياد|زياد|زاد|زائد|اضاف|مز[ي]?د|باضاف|بعلاوه|افز[او])\S* (?:حرف |عدد )?(?:ثلا?ث|سه)",
    "rahman": r"(?<!\w)[وفلب]?(?:ال)?رحمن(?!\w)",
    "counted_rahman": r"(?<!\w)(?:[وف]?[بل]?(?:عدد|عد[ةه]|حساب)|العدد) (?:حرفي? |اسم )?(?:ال)?رحمن(?!\w)",
    "q156": r"(?:(?:اذا )?اصابتهم مصيب[ةه]|مصيب[ةه] قالو|انا لله و ?انا اليه راجعون)",
    "q157": r"(?:عليهم صلوات (?:و ?رحم[ةه] )?من ربهم|اول[يئ]ك هم المهتدون)",
    "grief": r"حزن|محزون|حزين|اسف|احزان|حزان",
    "kull": KULL.pattern,
}


def spell(pieces):
    return (
        r"(?<!\w)[وفلب]?(?:ال)?(?:"
        + "|".join(r" ?و? ?".join(seq) for seq in permutations(pieces))
        + r")(?!\w)"
    )


n_patterns = {
    602: spell(
        [
            r"(?:ست ?م[ائ][ئي]?[هة]|شش ?صد|ش[شص]صد|ششصد|شيشصد|ستمي[هة])",
            r"(?:اثن(?:ت)?(?:ين|ان)|دو)",
        ]
    ),
    298: spell(
        [r"(?:م(?:ا?[ئي])?ت[يا]ن|دويست)", r"(?:ثمان[يةه]?|هشت)", r"(?:تسع[يو]ن|نود)"]
    ),
    571: spell(
        [
            r"(?:خمس ?م[ائ][ئي]?[هة]|پانصد|پنجصد)",
            r"(?:احد[ي]?|واحد[ةه]?|يك)",
            r"(?:سبع[يو]ن|هفتاد)",
        ]
    ),
}
PATS = {
    k: re.compile(v)
    for k, v in (FORMULAS | {str(k): v for k, v in n_patterns.items()}).items()
}


def positions(d, t):
    return [t.count(" ", 0, m.start()) + 1 for m in PATS[d].finditer(t)]


def overlap(a, b):
    """Exact, longest matching token runs. Keep all ties."""
    inv = defaultdict(list)
    for j, x in enumerate(b):
        inv[x].append(j)
    best = 0
    hits = []
    for i, w in enumerate(a):
        for j in inv.get(w, []):
            if i * j and a[i - 1] == b[j - 1]:
                continue
            n = 1
            while i + n < len(a) and j + n < len(b) and a[i + n] == b[j + n]:
                n += 1
            if n > best:
                best = n
                hits = []
            if n == best:
                hits.append([i + 1, j + 1])
    return dict(
        length=best,
        hits=hits,
        fragments=sorted({" ".join(a[i - 1 : i - 1 + best]) for i, _ in hits})
        if best <= 12
        else [],
    )


def reported(name):
    return sum(0 if c == "ء" else ab[c] for c in normalize(name).replace(" ", ""))


def cases():
    nums = [
        num("وتر") - num("د"),
        num("وتر") - num("دال"),
        num("الوتر") - num("د"),
        num("الوتر") - num("دال"),
        num("الوتر") - num("الدال"),
    ]
    assert nums == [602, 571, 633, 602, 571] and num("رحمن") == 298
    pool = list(COMPONENTS) + [" ".join(p) for p in product(COMPONENTS, repeat=2)]
    return dict(
        values=nums,
        pool=len(pool),
        possible={
            str(n): [s for s in pool if reported(s) == n] for n in (571, 602, 633, 606)
        },
    )


def scan(original, related, folder, out):
    masks = load(out / "remainder.json.gz")
    assert masks["focus"][103]["at"] == [8, 65]
    assert masks["focus"][103]["work"] == A[0]
    checked = defaultdict(list)
    samples = defaultdict(list)
    strings = {}
    locations = defaultdict(list)
    groups = defaultdict(list)
    alternatives = defaultdict(list)
    forms = Counter()
    sizes = Counter()
    tests = defaultdict(list)
    # Check numerals and the original pointing independently.
    for k, n, raw in all_original(Path(folder)):
        if (k, n) == A:
            assert "السُّنَّةِ" in raw
        if not re.search(r"\d", raw):
            continue
        for target in sorted(raw_digits(raw) & set(n_patterns)):
            checked[str(target) + "_digits"].append([k, n])
            if target == 298 and "رحمن" in normalize(raw):
                checked["paired_298"].append([k, n])
    for j, path in enumerate([original, related]):
        for k, n, t in cache(path, j == 1):
            sizes[k[:2]] += 1
            key = (k, n)
            if key in [A, B, *TARGETS]:
                strings[key] = t
            for lab, (rid, lo, hi) in RNG.items():
                if k == rid and lo <= n <= hi:
                    locations[lab].extend([[n, i + 1] for i in range(len(t.split()))])
                    groups[lab] += t.split()
                    for pat in (
                        "counted_rahman",
                        "rahman",
                        "q156",
                        "q157",
                        "grief",
                        "kull",
                        "298",
                        "602",
                    ):
                        for i in positions(pat, t):
                            tests[lab].append([n, i, pat])
            for name in [
                "rb",
                "br",
                "nazi",
                "counted_rahman",
                "602",
                "298",
                "571",
                "q156",
                "q157",
            ]:
                if (name in ["rb", "br", "nazi", "counted_rahman"]) and not re.search(
                    "عد|حساب", t
                ):
                    continue
                for i in positions(name, t):
                    checked[name].append([k, n, i])
                    if name == "298" and "رحمن" in t:
                        checked["paired_298"].append([k, n])
            if "وتر" in t:
                for i in positions("witr", t):
                    p = [m for m in positions("minus", t) if abs(m - i) <= 12]
                    q = [m for m in positions("dal", t) if abs(m - i) <= 12]
                    checked["witr"].append([k, n, i])
                    if p:
                        checked["witr_minus"].append([k, n, i, p, q])
                    if p and q:
                        z = positions("kull", t)
                        near = min(z, key=lambda x: abs(x - i)) if z else None
                        checked["joint"].append(
                            [
                                k,
                                n,
                                i,
                                p,
                                q,
                                (near - i if near else None),
                                t.split()[q[0]] if q[0] < len(t.split()) else None,
                            ]
                        )
            if "فتيق" in t:
                for i in positions("fatiq", t):
                    q = [m for m in positions("three", t) if abs(m - i) <= 12]
                    if q:
                        checked["fatiq_three"].append([k, n, i, q])
            if "هندس" in t:
                for m in re.finditer(r"هندس[هة] (?:ال)?(?:سن[ةه]|ست[ةه])\b", t):
                    samples[m[0]].append([k, n])
            if "ف" in t and "ط" in t:
                for i, w in enumerate(t.split(), 1):
                    if w in ALTS and k != "BB00014":
                        alternatives[k[:2]].append([k, n, i, w])
                        forms[w] += 1
    word = strings[A].split()
    assert digest(word[65:105]) == masks["focus"][103]["withheld"]
    assert word[64:67] == ["تبق", "الا", "الهاء"]
    assert "فطامه" in strings[B].split()
    assert ["BB00003", 3924] in [p[:2] for p in checked["fatiq_three"]]
    assert len(groups["X.4"]) == len(locations["X.4"])
    pairs = {label: overlap(groups["note"], groups[label]) for label in ["X.4", "X.5"]}
    # All maximal overlaps with the short Persian text, pooled over other
    # paragraphs. Keep 4+ words, avoiding a crossing of a paragraph boundary.
    idx = defaultdict(list)
    base = groups["note"]
    for i in range(len(base) - 3):
        if locations["note"][i][0] == locations["note"][i + 3][0]:
            idx[tuple(base[i : i + 4])].append(i)
    known = []
    for j, path in enumerate([original, related]):
        for k, n, t in cache(path, j == 1):
            if k == NOTE:
                continue
            w = t.split()
            for i in range(len(w) - 3):
                for b in idx.get(tuple(w[i : i + 4]), ()):
                    if (
                        i * b
                        and locations["note"][b][1] > 1
                        and w[i - 1] == base[b - 1]
                    ):
                        continue
                    length = 4
                    while (
                        b + length < len(base)
                        and i + length < len(w)
                        and locations["note"][b + length][1] != 1
                        and base[b + length] == w[i + length]
                    ):
                        length += 1
                    known.append([k, n, i + 1, *locations["note"][b], length])
    return dict(
        sizes=sizes,
        choices=cases(),
        word_right=word[65:67],
        following=word[66],
        dots=samples,
        forms=forms,
        alternatives=alternatives,
        tests=tests,
        lengths={name: len(g) for name, g in groups.items()},
        overlaps=pairs,
        elsewhere=known,
        checks=checked,
    )


if __name__ == "__main__":
    for n, s in [
        (602, "ست مائة و اثنان"),
        (602, "ششصد و دو"),
        (298, "دويست و نود و هشت"),
        (298, "مائتين و ثمان و تسعين"),
        (571, "پانصد و هفتاد و يك"),
    ]:
        assert positions(str(n), s), (n, s)
    out = Path(sys.argv[4])
    save(out / "witr.json.gz", scan(*sys.argv[1:4], out))
