"""Textual and numerical checks for the Reversal. All detectors find candidates,
not interpretations. See reversal-sign-plan.md and six-letter-variants-plan.md.
"""

import sys, re
from pathlib import Path
from itertools import groupby, accumulate
from bisect import bisect_right
from collections import Counter, defaultdict
from official_openings import parse
from number_words import all_original
from stage import normalize
from end361 import panels
from positions import val
from number_lookup import write
from end_hints import STRONG
from reversed_clauses import EX, extract

HI = "اعلاهم اعليهم اعلاكم اعليكم اعاليهم اعاليكم اعلاهم ارفعهم ارفعكم اكبرهم اكبركم".split()
LO = "ادناهم ادنيهم ادناكم ادنيكم اسفلهم اسفلكم ادانيهم ادانيكم اوضعهم اوضعكم اصغرهم اصغركم اسافلهم اسافلكم".split()
ALL = set(HI + LO)
RAISE = {"اعلاهم", "اعليهم", "اعلاكم", "اعليكم"}
PHRASE = "اعلاهم ادناهم وادناهم اعلاهم".split()
PERCENT = "اعلاهم اسفلهم واسفلهم اعلاهم".split()
READINGS = [
    PHRASE,
    PERCENT,
    "اعليهم اسفلهم واسفلهم اعليهم".split(),
    "اعليهم اسفلهم واسفلهم اعلاهم".split(),
]
RE = re.compile(
    r"تن\s*كي\s*س|رمز\s*(?:ال)?ر[ئي]يس|(?:ال)?واو\s*(?:ال)?(?:منكوس[ةه]?|مقلوب[ةه]?|معكوس[ةه]?)|واو\s*(?:منقلب|وارون[ةه]?|برعكس)"
)
THIRTEEN = re.compile(r"ثلا?ث[هة]?\s*عشر[هة]?|سيزده")
VAV = re.compile(r"(?<!\S)[وفب]?(?:ال)?واو(?:ين|ها|ي|ان|[هة])?(?= |$)")
SURA = re.compile(STRONG)
NUMBER = re.compile(r"عدد|ابجد|حساب|بالكبير|بالصغير|شماره|ملفوظ|ست[هة]?\s*و\s*الف\s*و\s*ست")
DIRECT = re.compile(r"(?:^| )([فو]?)(?:ال)?(احد|واحد|هو|بهاء)(?= |$)")
ANCIENT = "الفين القائمين بالحرف".replace(" ", "")
CUE = (
    "الذي ظهر باسمي الابهي",
    "الذي ظهر باسمه الابهي",
    "سياح الاحدية",
    "طلعة البقاء",
    "سفن البقاء",
)


def measure(s):
    return [val(t) for t in s]


def matches(w):
    for i in range(len(w) - 3):
        x, y, b, a = w[i : i + 4]
        if x == y or (b != y and b != "و" + y):
            continue
        if x == a or (x in RAISE and a in RAISE and x[-2:] == a[-2:]):
            yield i, x, y, b, a


def abba(d, k, p, w):
    z = d[k[:2]]
    r = z["counts"]
    r["starts"] += max(0, len(w) - 3)
    for j, x, y, b, a in matches(w):
        if x != a:
            z["mixed_high"].append([k, p, j + 1, x, y, b, a])
            continue
        typ = "waw" if b != y else "plain"
        r[typ] += 1
        z["types"].add((x, y, b))
        z["works"].add(k)
        small = len(x) == len(y) == 6
        sameend = x[-2:] == y[-2:]
        alifs = x[0] == y[0] == "ا"
        r[typ + "_six"] += small
        r[typ + "_six_alifs"] += small and alifs
        r[typ + "_six_alifs_ending2"] += small and alifs and sameend
        if small and alifs and sameend:
            z["six"].append([k, p, j + 1, x, y, b, a])
        if x in ALL or y in ALL:
            z["rank"].append([k, p, j + 1, x, y, b, a])
        if [x, y, b, a] == PHRASE:
            z["forecast"].append([k, p, j + 1])


def cues(series):
    text = {}
    counts = Counter()
    for k, g in groupby(series, lambda x: x[0]):
        t = " ".join(" ".join(v) for _, p, v in g)
        hits = [(i + 1, t.count(q), t.index(q)) for i, q in enumerate(CUE) if q in t]
        for i, n, a in hits:
            counts[str(i)] += 1
        if len(hits) >= 2:
            text[k] = sorted(hits, key=lambda v: v[2])
    return dict(phrases=CUE, totals=counts, pairs=text)


def checks(full):
    r = defaultdict(list)
    for a, blocks in parse(full):
        for j, w in enumerate(blocks):
            lead = a[j] if len(a) == len(blocks) else a[0]
            for i, x, y, b, t in matches(w):
                if x in ALL or y in ALL:
                    r["ABBA"].append([lead, j + 1, i + 1, x, y, b, t])
            joined = "".join(w)
            if ANCIENT in joined:
                n = joined.split(ANCIENT, 1)[1]
                r["long"].append(
                    [lead, "احدعشروبها" in n, "احدعشروبهما" in n, "فظهرواوالذي" in n]
                )
    return r


def candidates(folder):
    out = defaultdict(lambda: defaultdict(list))
    for k, g in groupby(all_original(Path(folder)), key=lambda x: x[0]):
        w = []
        idx = []
        digit = []
        for _, p, raw in g:
            t = normalize(raw)
            if re.search(r"\d", raw):
                for a in re.finditer(r"\d+", raw):
                    if len(a[0]) < 9 and int(a[0]) == 13:
                        digit.append(len(w) + len(normalize(raw[: a.start()]).split()))
            part = t.split()
            w += part
            idx.extend((p, j + 1) for j in range(len(part)))
        t = " ".join(w)
        if not any(q in t.replace(" ", "") for q in ("واو", "تنكيس", "رمز")):
            continue
        starts = list(accumulate([len(v) + 1 for v in w], initial=0))

        def at(m):
            return bisect_right(starts, m.start()) - 1

        strong = {at(m) for m in RE.finditer(t)}
        # Get even artificially divided renderings with whitespace stripped.
        compact = "".join(w)
        boundaries = list(accumulate([len(s) for s in w], initial=0))
        for m in RE.finditer(compact):
            strong.add(bisect_right(boundaries, m.start()) - 1)
        for i in sorted(strong):
            out[k[:2]]["all"].append([k, *idx[i]])
        vav = {at(m) for m in VAV.finditer(t)}
        if not strong and not vav:
            continue
        for j in sorted(strong | vav):
            left = max(0, j - 120)
            right = min(len(w), j + 121)
            txt = " ".join(w[left:right])
            found = bool(THIRTEEN.search(txt)) or any(left <= b < right for b in digit)
            ref = bool(SURA.search(txt))
            arithmetic = bool(NUMBER.search(txt))
            names = {
                m[2]
                for m in DIRECT.finditer(txt)
                if not (m[2] in ("احد", "واحد") and txt[m.end() :].startswith(" عشر"))
            }
            detail = [k, *idx[j], j in strong, found, ref, arithmetic, sorted(names)]
            if found:
                out[k[:2]]["thirteen"].append(detail)
            if ref:
                out[k[:2]]["sura"].append(detail)
            if j in strong:
                out[k[:2]]["detail"].append(detail)
            if "احد" in names and arithmetic:
                out[k[:2]]["name_number"].append(detail)
            if j in vav:
                out[k[:2]]["waw"].append([k, *idx[j]])
    return out


def relation(k, p, w, base):
    seen = set()
    for a in range(len(w) - 2):
        if w[a + 1] != "كل":
            continue
        seen.update(
            i
            for i, (x, y, z) in enumerate(base, 1)
            if x.removeprefix("و") == w[a].removeprefix("و") and z == w[a + 2]
        )
    t = " ".join(w)
    attrs = dict(
        learned=any(s.endswith("عالم") for s in w) and any(s.endswith("جاهل") for s in w),
        light="نور" in t and "ظلم" in t,
        reversed_names=bool(re.search("انقلبت ?(?:ال)?اسماء", t)),
    )
    return dict(parallels=sorted(seen), **attrs)


def hits(paths):
    src = next(w for k, p, w in panels(*paths) if k == EX and p == 29)
    base = [src[j : j + 3] for j in range(13, 13 + 45 * 3, 3)]
    out = []
    summary = defaultdict(Counter)
    for k, p, w in panels(*paths):
        if k[:2] != "BH" or k == EX or "كل" not in w:
            continue
        for i in range(len(w) - 5):
            if w[i + 1] != "كل":
                continue
            xy = extract(*w[i : i + 3], "strict")
            if not xy or xy[0] == xy[1]:
                continue
            x, y = xy
            a, b = val("".join(w[i : i + 3])), val("".join(w[i + 3 : i + 6]))
            delta = b - a if min(a, b) > 0 else None
            info = relation(k, p, w, base)
            name = "near" if delta is not None and abs(delta) <= 5 else "other"
            row = summary[name]
            row["all"] += 1
            row["one_phrase"] += bool(info["parallels"])
            row["two_phrases"] += len(info["parallels"]) >= 2
            row["learned"] += info["learned"]
            row["light"] += info["light"]
            row["both"] += info["learned"] and info["light"]
            row["reversed_names"] += info["reversed_names"]
            if name == "near" or info["parallels"] or info["learned"] or info["reversed_names"]:
                out.append([k, p, i + 1, delta, info])
    assert sum(t["all"] for t in summary.values()) == 212
    return dict(controls=summary, examples=out)


def rank_words(paths):
    # Count bare 216 and 231 in all ordinary adjacent words, plus all
    # pronoun alternatives. No suffix or prefix is cut for the exact score.
    words = defaultdict(lambda: defaultdict(Counter))
    out = defaultdict(
        lambda: dict(counts=Counter(), pairs=Counter(), examples=[], pronoun_examples=[], rank=[])
    )
    par = defaultdict(lambda: defaultdict(Counter))
    for k, g in groupby(panels(*paths), key=lambda x: x[0]):
        au = k[:2]
        z = out[au]
        nums = z["counts"]
        r = Counter()
        for _, p, w in g:
            prev = ""
            for i, s in enumerate(w):
                v = val(s)
                if v in (216, 231):
                    words[au][str(v)][s] += 1
                if s in ALL:
                    r[s] += 1
                if prev:
                    if val(prev) == 216 and v == 231:
                        nums["adjacent"] += 1
                        z["pairs"][prev + " " + s] += 1
                        if len(z["examples"]) < 24:
                            z["examples"].append([k, p, i])
                        if (
                            len(prev) == len(s) == 6
                            and prev[:-2] == s[:-2]
                            and prev.endswith("هم")
                            and s.endswith("كم")
                        ):
                            nums["adjacent_pronouns"] += 1
                    if (
                        len(prev) == len(s) == 6
                        and prev[:-2] == s[:-2]
                        and prev.endswith("هم")
                        and s.endswith("كم")
                    ):
                        nums["any_pronouns"] += 1
                        z["pronoun_examples"].append([k, p, i, val(prev), val(s)])
                    if prev in ALL and s in ALL:
                        z["rank"].append([k, p, i, prev, s])
                prev = s
        for a, c in r.items():
            par[au][a]["tokens"] += c
            par[au][a]["works"] += 1
            for q in r:
                if a != q:
                    par[au][a][q] += 1
    for g, z in out.items():
        v = words[g]["216"]
        u = words[g]["231"]
        a = sorted(t for t in v if len(t) == 6 and t.endswith("هم") and t[:-2] + "كم" in u)
        z["attested"] = a
        z["word_types"] = [len(v), len(u)]
        z["adjacent_types"] = len(z["pairs"])
        z["pairs"] = z["pairs"].most_common(15)
    return dict(controls=out, worklevel=par)


def run(paths, brl, folder):
    d = defaultdict(
        lambda: dict(
            counts=Counter(),
            types=set(),
            works=set(),
            six=[],
            mixed_high=[],
            rank=[],
            forecast=[],
        )
    )
    for k, p, w in panels(*paths):
        abba(d, k, p, w)
    for sub in d.values():
        for v in ("types", "works"):
            sub[v] = len(sub[v])
    a = checks(brl)
    assert ["113223182", True, False, True] in a["long"]
    return dict(
        note="Reversals within a paragraph of normalized joined-waw tokens. ABBA requires A distinct from B. Mixed high is a diagnostic. Waw and sign search positions unjoined, 1-based with 120 words on each side in the same record. Broad substring/number tests intentionally include conjunctions, homographs and parts of larger numbers. Inventory keys vary in scope. Pronoun tests do not segment. No inferences from lexical overlap.",
        evidence=a,
        examples=[[w, measure(w)] for w in READINGS],
        counts=d,
        context=candidates(folder),
        phrase=cues(panels(*paths)),
        secondary=hits(paths),
        rank=rank_words(paths),
        figures={
            w: val(w)
            for w in [
                "الف",
                "واو",
                "احد",
                "هو",
                "باب",
                "القائم",
                "قائم",
                "قيوم",
                "اسفلهم",
                "اسفلكم",
                "اعلاهم",
                "اعليهم",
                "اعلاكم",
                "اعليكم",
                "وبها",
                "وبهما",
            ]
        },
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4], sys.argv[5]), sys.argv[6])
