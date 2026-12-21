"""Disputed totals, numbers with the Point, and name-table numbers.
Arabic and Persian spellings and digit runs. This is a set of screens,
not a parser. Include partial endings of longer numbers for manual review.
"""

import re, json, sys
from pathlib import Path
from collections import Counter, defaultdict
from stage import paragraphs, normalize
from inventory import SNAPSHOT, contents, catalog
from commentary import ab_catalog

H = r"(?:ما?[ئيءو]?[ةه]|مايه|ماة|مائه|مئة|ميه|مئه|مءه|مياه|مايه|مئۃ)"
A = r"(?:ا?لف[ا]?|الاف|الوف|الافا|الافي|الوفا)"
P = r"(?:[هةا]?)"
TH = r"(?:ثلا?ث" + P + r")"
TY = r"(?:ثلا?ث[يو]ن)"
FO = r"(?:اربع" + P + r")"
FIV = r"(?:خمس" + P + r")"
SIX = r"(?:ست" + P + r")"
SEV = r"(?:سبع" + P + r")"
NINE = r"(?:تسع" + P + r")"
CO = r"(?:و|ب|ثم|مع)?"


def cat(*terms):
    return CO.join("(?:" + x + ")" for x in terms)


def both(a, b):
    return "(?:" + cat(a, b) + "|" + cat(b, a) + ")"


def either(*terms):
    return "(?:" + "|".join(terms) + ")"


def group(a, b, c):  # thousands-hundreds-rest, test natural and inverted group orders
    return either(both(a, both(b, c)), both(both(a, b), c))


def match_parts():
    n64 = both(FO, "ست[يو]ن")
    n74 = both(FO, "سبع[يو]ن")
    n95 = both(FIV, "تسع[يو]ن")
    n59 = both(NINE, "خمس[يو]ن")
    n33 = both(TH, TY)
    n34 = both(FO, TY)
    h2 = either(H + "[اي]ن", "ما?ئ?ت[اي]ن", "مات[اي]ن", "مئت[اي]ن", "دويست", "دويصد")
    # Arabic thousands (optionally repeated), Persian, and compact hybrid forms.
    th3 = either(
        n33 + A, both(TH + A, TY + A), cat(TY + A, TH), cat(TH + A, TY), "سي" + CO + "سههزار"
    )
    th4 = either(
        n34 + A, both(FO + A, TY + A), cat(TY + A, FO), cat(FO + A, TY), "سي" + CO + "چهارهزار"
    )
    h1 = either(H, "يكصد", "صد", "يصد")
    h3 = either(TH + H, "سيصد", "سهصد")
    h5 = either(FIV + H, "پانصد", "پنجصد")
    h9 = either(NINE + H, "نهصد", "نوهصد")
    v64 = either(n64, "شصت" + CO + "چهار", "شست" + CO + "چهار")
    # Numbers split into Arabic, Persian and Arabic-orthography alternatives.
    return {
        5995: group(either(FIV + A, "پنجهزار"), h9, either(n95, "نود" + CO + "پنج")),
        164: both(h1, v64),
        559: both(h5, either(n59, "پنجاه" + CO + "نه")),
        33164: group(th3, h1, v64),
        30164: group(either(TY + A, "سيهزار"), h1, v64),
        34374: group(th4, h3, either(n74, "هفتاد" + CO + "چهار")),
        1210: group(either(A, "يكهزار", "هزار"), h2, either("عشر" + P, "ده")),
        1001: both(either(A, "هزار"), either("واحد" + P, "احد" + P, "يك")),
        200: h2,
        220: both(h2, either("عشر[يو]ن", "بيست")),
        222: both(h2, either(both("ا?ثن(?:ت)?[اي]ن", "عشر[يو]ن"), cat("بيست", "دو"))),
    }


def all_original(folder):
    ids = {**catalog(folder), **ab_catalog(folder)}
    seen = set()
    for archive in SNAPSHOT["sha256"]:
        if not archive.startswith("original-"):
            continue
        for name, raw in contents(folder, archive):
            k = name.removesuffix(".txt")
            if k not in ids:
                continue
            if k in seen:
                raise ValueError(k)
            seen.add(k)
            for i, r in enumerate(paragraphs(raw), 1):
                yield k, i, r


def raw_digits(r):
    # don't interpret punctuation on its own as a zero
    out = set()
    for a in re.findall(r"\d+", r):
        if len(a) < 10:
            out.add(int(a))
    for a in re.findall(r"(?<!\d)\d{1,3}[٬,،\u2009 \u202f]\d{3}(?!\d)", r):
        out.add(int(re.sub(r"\D", "", a)))
    return out


def check():
    pats = match_parts()
    for n, forms in {
        5995: ["خمسة آلاف وتسعمائة وخمسة وتسعون", "پنج هزار و نهصد و نود و پنج"],
        33164: ["ثلث و ثلثين الف ومائه واربع وستين", "سي و سه هزار و صد و شصت و چهار"],
        34374: [
            "اربع و ثلثون الف و ثلثمائه و اربع و سبعون",
            "سی و چهار هزار و سیصد و هفتاد و چهار",
        ],
        30164: ["ثلثين الف ومائة واربع وستين"],
        1210: ["ألف ومائتان وعشرة", "هزار و دویست و ده"],
        164: ["مائة واربعة وستين", "صد و شصت و چهار"],
        559: ["پانصد و پنجاه و نه", "خمسمائة وتسعة وخمسون"],
        200: ["مائتين", "مأتين"],
        222: ["مائتان واثنان وعشرون", "دویست و بیست و دو"],
        220: ["مائتان وعشرون"],
        1001: ["ألف و واحد", "هزار و یک"],
    }.items():
        for term in forms:
            assert re.fullmatch(pats[n], normalize(term).replace(" ", "")), (term, n)
    assert 33164 in raw_digits("٣٣٬١٦٤") and 5995 in raw_digits("۵۹۹۵")


def scan(folder, proof):
    patt = {n: re.compile(t) for n, t in match_parts().items()}
    totals = [5995, 33164, 30164, 34374, 1210, 164, 559]
    checks = Counter()
    counts = defaultdict(Counter)
    hits = defaultdict(lambda: defaultdict(list))
    seen = set()
    for k, i, raw in all_original(folder):
        a = k[:2]
        if k not in seen:
            counts[a]["records"] += 1
            seen.add(k)
        counts[a]["paragraphs"] += 1
        has_digits = bool(re.search(r"\d", raw))
        digit = raw_digits(raw) if has_digits else set()
        t = normalize(raw)
        u = t.replace(" ", "")
        point = bool(re.search("نقط", t))
        parallel = any(
            s in u for s in ["منعم", "منجم", "كبر", "كبير", "ظهور", "طهور", "ضاد", "ضار"]
        )
        if k == "BB00288":
            checks["related_paragraphs"] += 1
        # No word-boundary restriction. These intentionally over-retrieve.
        # Skip impossible prefixes only when no hundreds/thousands are present.
        wordkeys = set()
        if any(s in u for s in ["صد", "يست", "ما", "مئ", "مء", "مي", "مه", "مة", "مو"]):
            for n in totals:
                if (
                    n in (5995, 33164, 30164, 34374, 1210)
                    and "لف" not in u
                    and "هزار" not in u
                    and "لاف" not in u
                    and "لوف" not in u
                ):
                    continue
                if patt[n].search(u):
                    wordkeys.add(n)
        if parallel:
            for n in [1001, 200, 220, 222]:
                if n == 1001:
                    if "ضار" not in u and "ضاد" not in u:
                        continue
                elif n == 200:
                    if "منعم" not in u and "منجم" not in u:
                        continue
                elif n == 220:
                    if "طهور" not in u and "ظهور" not in u:
                        continue
                elif "كبر" not in u and "كبير" not in u:
                    continue
                if patt[n].search(u):
                    wordkeys.add(n)
        for typ, ns in [("figures", digit), ("words", wordkeys)]:
            for n in sorted(ns & set(patt)):
                if n not in totals:
                    if not any(
                        w in u
                        for w in {
                            200: ["منجم", "منعم"],
                            220: ["طهور", "ظهور"],
                            222: ["كبير", "كبر"],
                            1001: ["ضار", "ضاد"],
                        }[n]
                    ):
                        continue
                key = str(n) + "_" + typ
                hits[a][key].append([k, i])
                if point:
                    hits[a][key + "_point"].append([k, i])
                if k == "BB00288":
                    checks[key] += 1
                if proof:
                    if typ == "words":
                        m = patt[n].search(u)
                        nearby = u[max(0, m.start() - 75) : m.end() + 75]
                    else:
                        nearby = " ".join(re.findall(r".{0,37}\d.{0,32}", raw))[:300]
                    print(a, key, k, i, "Point" if point else "", nearby, file=proof)
    return dict(counts=counts, related=checks, hits=hits)


if __name__ == "__main__":
    check()
    proof = open(sys.argv[3], "w", encoding="utf8") if len(sys.argv) > 3 else None
    results = scan(Path(sys.argv[1]), proof)
    print(results["counts"], results["related"])
    for k, h in results["hits"].items():
        print(k, {a: len(t) for a, t in h.items()})
    Path(sys.argv[2]).write_text(
        json.dumps(results, sort_keys=True, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
