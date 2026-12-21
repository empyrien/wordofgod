"""Check the pinned corpus, counting profiles, raw shadda and local alternatives."""

import gzip
import itertools
import json
import re
import sys
import unicodedata as ud
from collections import Counter
from pathlib import Path
from switches import alpha, KULL, family, val, write, numbers, read, HASHES
from stage import records, paragraphs, normalize
from predict import FOLD
from tawhid import profile as old
from hashlib import sha256

BASE = Path(__file__).resolve().parent
WORD = r"(?<!\S)[وف]?[بلك]?(?:ال)?"
END = r"(?!\S)"
NUM = re.compile(WORD + r"(?:عدد|حساب|ابجد|جمل)" + END)
NINETEEN = r"(?:19|تسع[ةه]? ?عشر[ةه]?|نوزده) ?(?:ال)?واحد(?:ا|ات|هاي)?"
HUNDRED = r"(?:مايه|مائه|مائة|ماة)"
SIXTY = r"(?:ستين|ستون)"
NINETY = r"(?:تسعين|تسعون)"
TOTAL = (
    r"(?:36[1]|391|سي ?صد ?و ?(?:شصت|نود) ?و ?يك|ثلا?ث ?"
    + HUNDRED
    + r" ?و ?(?:احد|واحد) ?و ?(?:ستين|ستون|تسعين|تسعون))"
)
PAT = {
    "كل شيء": (r"كلّ ?ش(?:يي? ?[ءئ]?|ئ|ء)", NINETEEN + "|" + TOTAL),
    "بهاج": ("بهّاج", r"11|16|يازده|شانزده|(?:احد|احدي|ست|ستة) ?عشر[ةه]?|هو"),
    "متكبر": (
        "متكبّر",
        r"662|664|شش ?صد ?و ?شصت ?و ?(?:دو|چهار)|ست ?"
        + HUNDRED
        + r" ?و ?(?:اثن[اي]|اربع[ةه]?) ?و ?"
        + SIXTY,
    ),
    "حق": (
        "حقّ",
        r"108|208|(?:يك ?|دو ?)?صد ?و ?هشت|(?:مائتين|مائتان|"
        + HUNDRED
        + r") ?و ?ثماني?[ةه]?|طرز|شيدود",
    ),
    "محمد": (
        "محمّد",
        r"92|132|نبيل|نود ?و ?دو|(?:يك ?)?صد ?و ?سي ?و ?دو|اثن[اي] ?و ?"
        + NINETY
        + r"|"
        + HUNDRED
        + r" ?و ?اثن[اي] ?و ?ثلا?ث(?:ين|ون)",
    ),
    "الله": (
        "اللّه",
        r"66|96|(?:شصت|نود) ?و ?شش|ست[ةه]? ?و ?(?:" + SIXTY + "|" + NINETY + ")",
    ),
}
LEX = {
    key: (re.compile(WORD + x + END), re.compile(WORD + "(?:" + y + ")" + END))
    for key, (x, y) in PAT.items()
}


def keep(s):
    # Fold as for PI, preserving shadda and Unicode decimal digits.
    out = []
    for c in ud.normalize("NFKC", s).translate(FOLD):
        if c == "ّ":
            out.append(c)
        elif ud.category(c).startswith("M") or c in "ـ\u200c\u200d":
            continue
        elif c.isdecimal():
            out.append(str(ud.decimal(c)))
        elif c.isalpha() and "ARABIC" in ud.name(c, ""):
            out.append(c)
        else:
            out.append(" ")
    return " ".join("".join(out).split())


def raw_cases(t):
    x = numbers()["base"]
    tests = {}
    for n, form, target in [
        (13, "كلّشيء", 19 * val("واحد")),
        (28, "بهّاج", val("هو")),
        (28, "متكبّر", sum(x)),
        (30, "حقّ", x[-1]),
    ]:
        assert form in keep(t[n])
        plain = form.replace("ّ", "")
        twice = re.sub("(.)ّ", r"\1\1", form)
        a, b = val(plain), val(twice)
        assert a == target and b != a
        tests[form] = [n, a, b, target]
    assert val("طرز") == 2 * x[-1] and val("شيدود") == 3 * x[-1]
    assert "بتسعة عشر واحد" in normalize(t[13])
    assert "يازده اسم" in normalize(t[28])
    assert all(tgt in normalize(t[30]) for tgt in ["طرز", "شيدود"])
    return tests


def external(folder):
    seen = Counter()
    near = []
    anchors = 0
    general = []
    checked = {}
    for k, _, raw in records(folder, "BH"):
        if k != family(k):
            continue
        if k == "BH00132":
            checked = raw_cases(dict(enumerate(paragraphs(raw), 1)))
            continue
        for n, t in enumerate(paragraphs(raw), 1):
            if not any(x in t for x in ("كل", "کل", "ّ", "كـل", "کـل")):
                if "كل" not in normalize(t):
                    continue
            marked = keep(t)
            plain = marked.replace("ّ", "")
            for m in KULL.finditer(plain):
                anchors += 1
                a = plain[: m.start()].count(" ")
                b = a + len(m.group().split())
                part = " ".join(plain.split()[max(0, a - 19) : b + 19])
                if z := LEX["كل شيء"][1].search(part):
                    general.append([k, n, a + 1, z.group()])
            if "ّ" not in marked or not NUM.search(plain):
                continue
            for key, (mark, num) in LEX.items():
                for m in mark.finditer(marked):
                    seen[key] += 1
                    a = marked[: m.start()].count(" ")
                    b = a + len(m.group().split())
                    part = " ".join(plain.split()[max(0, a - 19) : b + 19])
                    found = [z.group() for z in num.finditer(part)]
                    if found:
                        near.append([k, n, a + 1, key, found])
    return dict(
        known=checked,
        marked_in_count_paragraphs={t: seen[t] for t in LEX},
        near=near,
        kull_outside=anchors,
        unit_candidates=general,
    )


def verify(path):
    data = json.loads((BASE / "switch-results.json").read_text())
    led = json.loads(gzip.decompress((BASE / "switch-locations.json.gz").read_bytes()))
    assert sha256(Path(path).read_bytes()).hexdigest() == HASHES[0]
    for term, v in data["profiles"].items():
        if "ٴ" not in term:
            assert old(term) == v
    sets = {
        "".join(sorted(s)): old("".join(s))[1]
        for s in itertools.combinations(alpha, 5)
        if val("".join(s)) == 361
    }
    assert sets == {"".join(sorted(s)): v for s, v in data["subsets"][alpha].items()}
    observed = []
    par = {}
    tally = Counter()
    for k, n, s in read(path):
        if family(k) != k:
            continue
        if k.startswith("BB"):
            if k in (
                "BB00304",
                "BB00078",
                "BB00001",
                "BB00045",
                "BB00075",
                "BB00005",
                "BB00016",
            ):
                par[k, n] = s
            continue
        if not k.startswith("BH"):
            continue
        if k == "BH00132":
            par[k, n] = s
        w = s.split()
        # Independent traversal by character offset. Accept boundaries only.
        chars = "".join(w)
        edges = list(itertools.accumulate([0] + list(map(len, w))))
        end = {e: i for i, e in enumerate(edges)}
        for i, a in enumerate(edges[:-1]):
            if a + 5 not in end:
                continue
            z = "".join(sorted(chars[a : a + 5]))
            if z in sets:
                b = end[a + 5]
                observed.append(
                    [
                        k,
                        n,
                        i + 1,
                        b,
                        " ".join(w[i:b]),
                        sets[z],
                        z == "".join(sorted("المصر")),
                    ]
                )
        for m in KULL.finditer(s):
            tally[m.group().split("ش", 1)[1]] += 1
    assert observed == led["BH"]["fives"]
    assert "من غير تكرار" in par["BB00045", 21]
    assert "هفت حرف" in par["BB00001", 1385]
    assert "مع تشدد اللام" in par["BB00078", 27]
    assert "سبعة سبعة وواحد لما شدد" in par["BB00304", 6]
    names = "القاهر الظاهر المتعال المرتفع الممتنع المقتدر المسلط المهيمن"
    assert names in par["BB00304", 6]
    total = len("الاالله")
    assert total == 7 and len(set("الاالله")) == 3
    assert len(names.split()) == total + 1 == par["BB00078", 26].count("كفي بالله")
    assert [v[3] for v in led["BB"]["runs"] if v[:2] == ["BB00078", 26]] == [8]
    assert "في الوحيد الا الواحد" in par["BB00016", 15]
    assert "في الواحد عددا" in par["BB00005", 1529]
    assert "الواحد بلا عدد" in par["BH00132", 12]
    assert "واحد بلا عدد" in par["BH00132", 27]
    s = par["BH00132", 13].split()
    assert s.index("بكلشيء") == 9 and s.index("واحد") - 9 == 17
    assert not any(
        k == "BH00132" and n == 13 and a == 10 for k, n, a, *_ in led["BH"]["anchors"]
    )
    return dict(
        subsets=Counter(sets.values()),
        all_bh_five_occurrences=len(observed),
        works=len(set(t[0] for t in observed)),
        suffixes=tally,
        clause_count=total + 1,
        first_unit_offset=s.index("واحد") - 9,
    )


if __name__ == "__main__":
    out = verify(sys.argv[1])
    out.update(external(Path(sys.argv[2])))
    write(Path(sys.argv[3]) / "switch-audit.json", out)
    print({k: v if not isinstance(v, list) else len(v) for k, v in out.items()})
