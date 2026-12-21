"""Audit high/low with independent diagnostics for spelling, gaps and order.

Use only short public formulas, hashes elsewhere. Counts refer to normalized
words. For the survey that ignores word divisions coordinates are character
numbers in the compact record. See rank-order-plan.md.
"""

import sys, re
from collections import Counter, defaultdict
from pathlib import Path
from end361 import collected, panels
from stage import normalize
from number_words import all_original
from number_lookup import write
from positions import val
from paired_halves import ed1, h
from reversal_sign import matches

MADE = re.compile("^[وف]?[سل]?(?:جعل|جعلنا|يجعل|جعلت|نجعل|يجعلون)$")
RETURN = re.compile("^[وف]?[سل]?(?:يعود|عاد|يرجع|رجع|صار|يصير)$")
RANK = re.compile("(?:اعل[ايئ]|اسفل)(?:هم|كم)")
COMPACT = re.compile(
    "(?=(("
    + RANK.pattern
    + ")("
    + RANK.pattern
    + ")(و?)("
    + RANK.pattern
    + ")("
    + RANK.pattern
    + ")))"
)
WORDS = set(first + end for first in ("اعلا", "اعلي", "اعلئ", "اسفل") for end in ("هم", "كم"))
EXCEPTIONS = {"BH01083", "BH03472", "BB00023"}
PRERANK = {
    "يعود": "اسفلكم اعلاكم واعلاكم اسفلكم",
    "يصير": "اسفلكم اعلاكم واعلاكم اسفلكم",
    "جعلنا": "اعليهم اسفلهم واسفلهم اعليهم",
    "يجعل": "اعلاكم اسفلكم واسفلكم اعلاكم",
}


def key(x):
    return "high" if x.startswith("اعل") else "low"


def choices(x):
    for y in sorted(WORDS):
        if key(x) != key(y) and x[-2:] == y[-2:]:
            yield (x, y, "و" + y, x)


def assess(obs, ref):
    a = "".join(obs)
    b = "".join(ref)
    delta = [val(t) - val(r) if val(t) > 0 else None for t, r in zip(obs, ref)]
    codes = []
    if tuple(obs) == ref:
        codes.append("hit")
    if a != b and ed1(a, b):
        codes.append("edit")
    if a == b:
        codes.append("joined")
    for err in (5, 9):
        if all(m != None and abs(m) <= err for m in delta):
            codes.append("each" + str(err))
        if None not in delta and abs(sum(delta)) <= err:
            codes.append("total" + str(err))
    return codes, delta


def signature(x):
    # Remove the spelling distinction but preserve person.
    return x.replace("ي", "ا").replace("ئ", "ا")


def init():
    return dict(
        starts=Counter(),
        tests=defaultdict(Counter),
        counts=Counter(),
        near=[],
        gaps=[],
        mirrors=[],
        pred=Counter(),
        distribution=defaultdict(Counter),
        shapes=Counter(),
        broader=[],
        across=[],
        compact=[],
        variants=[],
        clusters=defaultdict(list),
    )


def rank(d, k, w, ends, at):
    boundaries = set(ends[:-1])
    for i, x in enumerate(w):
        if x not in WORDS:
            continue
        p, j = at(i)
        d["starts"][x] += 1
        if i + 3 >= len(w):
            d["tests"][x]["too_short"] += 1
            continue
        obs = w[i : i + 4]
        crossing = any(i + r in boundaries for r in range(1, 4))
        d["tests"][x]["available"] += 1
        allflags = set()
        for ref in choices(x):
            flags, ds = assess(obs, ref)
            if flags:
                d["near"].append(
                    [k, p, j, x, " ".join(ref), ds, flags, crossing, h(" ".join(obs))]
                )
                allflags.update(flags)
            if i + 4 < len(w):
                for skip in (1, 2, 3):
                    if tuple(w[i : i + skip] + w[i + skip + 1 : i + 5]) == ref:
                        d["gaps"].append([k, p, j, skip + 1, " ".join(ref)])
        d["tests"][x].update(sorted(allflags))
        if crossing:
            d["across"].append([k, p, j, sorted(allflags)])
            continue
        if all(t.removeprefix("و") in WORDS for t in obs):
            if "hit" not in allflags:
                d["variants"].append([k, p, j, *obs])
        # four rank words with intervening words or changes in the syntax
        neigh = [(a, t) for a, t in enumerate(w[i : i + 12]) if t.removeprefix("و") in WORDS]
        if len(neigh) >= 2 and "hit" not in allflags:
            d["broader"].append([k, p, j, neigh])
    # with all spaces removed, including paragraph boundaries
    for m in COMPACT.finditer("".join(w)):
        d["compact"].append([k, m.start() + 1, *m.groups()[1:]])


def abba(d, k, p, w):
    for i, x, y, b, last in matches(w):
        prev = w[max(i - 5, 0) : i]
        after = w[i + 4 : i + 9]
        before = prev[-1] if prev else ""
        rank = x in WORDS and y in WORDS and key(x) != key(y)
        typ = "plain" if b == y else "waw"
        if x != last:
            typ = "mixed"
        cat = "other" if not rank else key(x)
        col = cat + "." + typ
        d["shapes"][col] += 1
        tags = d["distribution"][col]
        tags["made"] += bool(MADE.fullmatch(before))
        tags["return"] += bool(RETURN.fullmatch(before))
        tags["madeIn5"] += any(MADE.fullmatch(s) for s in prev)
        tags["returnIn5"] += any(RETURN.fullmatch(s) for s in prev)
        tags["wawprefix"] += int(x[0] == "و")
        tags["smallerFirst"] += val(x) > 0 and val(y) > val(x)
        tags["longerFirst"] += len(x) > len(y)
        tags["alifFirst"] += x[0] == "ا"
        tags["order"] += x < y
        tags["sameEnd2"] += x[-2:] == y[-2:]
        if not rank:
            continue
        guess = PRERANK.get(before)
        observed = " ".join([x, y, b, last])
        exact = guess == observed
        label = (
            "abstain"
            if not guess
            else ("exact" if exact else ("order" if key(guess) == key(x) else "wrong"))
        )
        d["pred"][label] += 1
        d["counts"][col + "." + x[-2:]] += 1
        d["counts"][col + ".unique:" + before] += 1
        # Two kinds of mechanical collapse. Ignore internal vowels inside the
        # rank words. Group by flanking context alone, then by verb alone.
        around = [s.replace("ء", "").replace("ٴ", "") for s in prev[-2:] + after[:2]]
        sig = (h(" ".join(around)), h(" ".join(prev + after)))
        for pref, bare in zip(("short", "long"), sig):
            d["clusters"][pref + "." + bare].append([k, p, join(cat, typ), x[-2:]])
        d["mirrors"].append(
            [k, p, i + 1, typ, cat, x[-2:], before, prev[-2:] == ["حتي", "يعود"], label, *sig]
        )


def join(a, b):
    return a + "." + b


def extra(paths, folder):
    # Split vs attached conjunction and presence of a digit or line break.
    out = defaultdict(Counter)
    keys = defaultdict(list)
    pattern = RANK.pattern
    r = re.compile(
        r"(?<!\S)("
        + pattern
        + r")\s+("
        + pattern
        + r")\s+(و?)(\s*)("
        + pattern
        + r")\s+("
        + pattern
        + r")(?= |$)"
    )
    for k, p, raw in all_original(Path(folder)):
        t = normalize(raw)
        if "اسفل" not in t.replace(" ", ""):
            continue
        for m in r.finditer(t):
            z = out[k[:2]]
            cut = "separate" if m[3] and m[4] else "attached" if m[3] else "plain"
            z[cut] += 1
            z["paragraph_digits"] += bool(re.search(r"\d", raw))
            z["paragraph_newline"] += "\n" in raw
            keys[k[:2]].append([k, p, cut, bool(re.search(r"\d", raw))])
    return dict(sums=out, order=keys)


def wide(paths):
    # Look for any of the four changes of rank in a 12-word span,
    # including the two lexical roots of the 45 clauses and their reversals.
    a = re.compile(
        r"^[وفبكل]?(?:ال)?(?:اعل[يايئ]|اسفل|ادن[يا]|دني|عال[ي]|علا|سفل|ادان[ي]|اعال[ي])(?:هم|كم|نا|ك|ه|ها|ي|ان|ين|ون)?$"
    )
    highs = ("اعل", "عالي", "علا")
    out = defaultdict(lambda: dict(alternating=[], repeated=[], counts=Counter()))
    for k, p, w in panels(*paths):
        seq = [
            (i, "H" if any(hh in s for hh in highs) else "L")
            for i, s in enumerate(w)
            if a.fullmatch(s)
        ]
        u = out[k[:2]]
        for v in range(len(seq) - 3):
            if seq[v + 3][0] - seq[v][0] > 11:
                continue
            x = "".join(b for _, b in seq[v : v + 4])
            u["counts"][x] += 1
            if x in ("HLLH", "LHHL", "HLHL", "LHLH"):
                i = seq[v][0]
                u["repeated" if x[1] == x[2] else "alternating"].append(
                    [k, p, i + 1, x, seq[v + 3][0] + 1 - i]
                )
    return out


def run(paths, folder):
    d = defaultdict(init)
    for k, w, bounds, at in collected(panels(*paths)):
        rank(d[k[:2]], k, w, bounds, at)
    for k, p, w in panels(*paths):
        abba(d[k[:2]], k, p, w)
    for g, z in d.items():
        for which in ("short", "long"):
            rows = [
                set(v[2] for v in lst)
                for n, lst in z["clusters"].items()
                if n.startswith(which + ".")
            ]
            z[which] = Counter(" ".join(sorted(group)) for group in rows)
        z["clusters"] = {a: b for a, b in z["clusters"].items() if len(b) > 1}
    return dict(
        note="Coordinates 1-based. near is every qualifying reading given an exact first term, including total-only differences with cancellation and the exact cases. tests flags use the union over possible fourth-letter spellings. compact position is 1-based with all blanks stripped. Wider lexical screen includes homographs. ABBA is distinct first two terms with or without joined conjunction. Flanks have hashes for previous/following two words (omitting two hamza marks) or five words literal within paragraph. The four predictions were for additional witnesses only. pred is a training diagnostic.",
        sets=d,
        before=extra(paths, folder),
        window12=wide(paths),
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
