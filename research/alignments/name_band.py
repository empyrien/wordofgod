"""Witness collation and fixed name-band checks in names-plan.md. Positions are one-based."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import re
import sys

from sentences import normalize, save
from rows import num, ROWS, letters, get_record
from materials import cache
from number_words import all_original
from circle_text import A, B, NAMES, NAMES_PI, expanded, SIX

# Manual readings are inputs. Keep the spelling of the PI cache separately.
SHORT = "فردحيقيومعدلقدوس"
MIDDLE = ["الحكم", "الكبرياء", "الملكوت"]
PRINT = "بر سلام ملك الله لطيف لطيف هبة الله لطيف رحمن حامد محمود نور الله لطيف رحيم حليم يد مقصود".split()
GRAPHIC = "الرحمن الرحيم الابهي البهي الحافظ الناصر العليم الخبير المعطي الكريم العزيز العلي الواقي الكافي الباقي الرؤف العطوف المقصود المعبود".split()
TARGETS = {
    "standard": A,
    "E6": letters(ROWS[0]),
    "E7": letters(ROWS[1]),
    "E8": letters(ROWS[2]),
}
# A reading chosen after inspection. Test only as such.
TITLES = {
    "Cambridge": [expanded(x) for x in NAMES],
    "PI": [expanded(x) for x in NAMES_PI],
    "eight": ["هو " + x for x in GRAPHIC],
}
EXTRA = {"الهيبة": "الدائمة", "الايدي": "الباسطة"}
MATH = re.compile(
    r"(?:ا?عداد|عدد|تساوي|مساو|يساوي|برابر|معادل|متساوي|تعادل|قيمت|قيمه|قيمة|بحساب|ابجد|احد عشر|احدي عشر|يازده|احدي و عشر|حرفي|هاء و واو|ياء و الف)"
)
CUE = re.compile(r"(?:^| )(?:و|ف)?(هو|يا)(?= |$)")
PRE = {"هو", "يا", "ياذا", "وهو", "ويا", "وياذا"}


def strip_head(w):
    return w[2:] if w.startswith("ال") and w != "الله" else w


def correspondence(s, t):
    assert len(s) == len(t) == 19
    ranks = [
        [sum(a == b for a, b in zip(source[i:] + source[:i], t)) for i in range(19)]
        for source in (s, s[::-1])
    ]
    misses = [i + 1 for i, (a, b) in enumerate(zip(s, t)) if a != b]
    assert 19 - len(misses) == ranks[0][0]
    return dict(agree=ranks[0][0], errors=misses, rotations=ranks)


def series():
    result = {}
    for which, names in [
        ("Cambridge", NAMES),
        ("PI", NAMES_PI),
        ("eight", list(map(strip_head, GRAPHIC))),
        ("Asrar", PRINT),
    ]:
        starts = "".join(name[0] for name in names)
        versions = {"first": starts, "last": "".join(name[-1] for name in names)}
        params = {}
        if which in TITLES:
            entries = TITLES[which]
            assert [
                strip_head(s.split()[2 if s.startswith("يا") else 1]) for s in entries
            ] == names
            versions["use_ya"] = "".join(
                "ي" if s.startswith("يا ") else part for s, part in zip(entries, starts)
            )
            params["first_two"] = [num(s[:2]) for s in entries]
            params["intro"] = [
                num("ياذا" if s.startswith("يا ") else "هو") for s in entries
            ]
        compare = TARGETS if which == "eight" else {"standard": A}
        result[which] = dict(
            names=names,
            **params,
            readings={
                rule: dict(
                    string=text,
                    against={k: correspondence(text, t) for k, t in compare.items()},
                )
                for rule, text in versions.items()
            },
        )
    return result


def gaps(path):
    v = {n: t for k, n, t in cache(path) if k == "BB00032" and n in {67, 71, 73}}
    assert SIX in v[71]
    assert " ".join(TITLES["PI"]) == v[67].split("و هي هذه ")[1].replace(
        " و ", " "
    ).replace(" ثم ", " ").replace("ياذالهيبة", "يا ذا الهيبة").replace(
        "ياذا", "يا ذا"
    ).replace("الباسطه", "الباسطة")
    label = "فاء راء دال حاء ياء قاف ياء واو ميم حاء كاف ميم عين دال لام قاف دال واو سين".split()
    parts = v[73].split("اسئلك ب")[1].split(" ان تصلي")[0].split(" و ")
    assert len(parts) == 19 and [x.split()[0] for x in parts] == label
    words = [p.split()[1] for p in parts]
    assert words[9:12] == MIDDLE
    assert "".join(strip_head(w)[0] for w in words) == B == "".join(x[0] for x in label)
    choices = [
        tuple(i + 1 for i in lost)
        for lost in combinations(range(19), 3)
        if "".join(x for i, x in enumerate(B) if i not in lost) == SHORT
    ]
    groups = [
        w
        for i, w in enumerate(SIX.split())
        if "".join(x for j, x in enumerate(SIX.split()) if j != i) == SHORT
    ]
    return dict(
        short=SHORT,
        all=B,
        omission_positions=choices,
        missing_complete_name=groups,
        names=label,
        terms=words,
        reading=B[9:12],
        letter_sum=num(B[9:12]),
        short_total=num(SHORT),
        full_total=num(B),
    )


def call(w, i, long):
    if (
        long
        and i + 1 < len(w)
        and w[i].removeprefix("و") == "ياذالهيبة"
        and w[i + 1] == "الدائمة"
    ):
        return i + 2, "يا", "الهيبة"
    if i >= len(w) or w[i] not in PRE:
        return
    marker = w[i].removeprefix("و")
    i += 1
    expanded = marker == "ياذا" or (marker == "يا" and w[i : i + 1] == ["ذا"])
    if expanded and marker == "يا":
        i += 1
    if expanded:
        marker = "يا"
    if i == len(w) or w[i] in PRE or w[i] == "و":
        return
    word = w[i]
    i += 1
    if long and expanded and word in EXTRA and w[i : i + 1] == [EXTRA[word]]:
        i += 1
    return i, marker, word


def runs(w, long):
    i = 0
    while i < len(w):
        if w[i] not in PRE and w[i].removeprefix("و") != "ياذالهيبة":
            i += 1
            continue
        pos = i
        track = []
        while item := call(w, pos, long):
            end, marker, word = item
            track.append((pos + 1, marker, word))
            pos = end + (w[end : end + 1] == ["و"])
        if len(track) >= 4:
            yield track
        i = pos if track else i + 1


def reference():
    result = defaultdict(list)
    for label, names in TITLES.items():
        core = [x.split()[2 if x.startswith("يا ") else 1] for x in names]
        for start in range(16):
            for clean in (False, True):
                key = tuple(map(strip_head, core)) if clean else tuple(core)
                result[(clean, key[start : start + 4])].append((label, start + 1))
    return result


def probe(folder):
    categories = ["BB", "BH", "AB"]
    ref = reference()
    out = {
        k: dict(
            paragraphs=0,
            words=0,
            cooccurrence=[],
            both=0,
            with_digits=[],
            patterns={
                g: dict(counts=Counter(), positions=[], hits=[])
                for g in ("literal", "long")
            },
        )
        for k in categories
    }
    for k, n, raw in all_original(folder):
        t = normalize(raw)
        w = t.split()
        s = out[k[:2]]
        s["paragraphs"] += 1
        s["words"] += len(w)
        if not ("هو" in t or "يا" in t):
            continue
        if len(set(CUE.findall(t))) == 2:
            s["both"] += 1
            if re.search(r"(?<!\d)11(?!\d)|(?<!\d)١١(?!\d)|(?<!\d)۱۱(?!\d)", raw):
                s["with_digits"].append([k, n])
            clues = sorted(set(MATH.findall(t)))
            if clues:
                s["cooccurrence"].append([k, n, clues])
        if "ياذالهيبة" in t or "الباسطه" in t:
            w = [word.replace("الباسطه", "الباسطة") for word in w]
        if len(w) < 8 or t.count("يا") + t.count("هو") < 4:
            continue
        if sum(word in PRE or word.removeprefix("و") == "ياذالهيبة" for word in w) < 4:
            continue
        for g, p in s["patterns"].items():
            for track in runs(w, g == "long"):
                pre = "".join("Y" if item[1] == "يا" else "H" for item in track)
                p["counts"]["runs"] += 1
                p["counts"]["mixed" if len(set(pre)) == 2 else pre[0]] += 1
                p["positions"].append([k, n, track[0][0], pre])
                for clean in (False, True):
                    names = tuple(strip_head(x) if clean else x for _, _, x in track)
                    for i in range(len(track) - 3):
                        for label, start in ref.get((clean, names[i : i + 4]), []):
                            p["hits"].append(
                                [
                                    k,
                                    n,
                                    track[i][0],
                                    pre[i : i + 4],
                                    label,
                                    start,
                                    "bare" if clean else "literal",
                                ]
                            )
    return out


def tests():
    assert num("يا") == num("هو") == 11 and num("ياذا") == 712
    w = "وهو البر هو السلام و هو المتكبر ويا ذا الهيبة الدائمة هو الله اخر يا عظيم".split()
    assert [len(r) for r in runs(w, False)] == [4]
    assert [len(r) for r in runs(w, True)] == [5]
    w = "يا رب يا عزيز و يا عظيم و يا كريم و".split()
    assert len(list(runs(w, True))) == 1
    assert len(list(runs("هو العلي هو العليم هو الخبير".split(), False))) == 0
    assert strip_head("الله") == "الله"


def main(path, folder, out):
    tests()
    assert get_record(path)[6] == " ".join(TITLES["eight"])
    data = dict(versions=gaps(path), tracks=series(), catalogues=probe(folder))
    print(data["versions"]["omission_positions"])
    for lab, sets in data["catalogues"].items():
        print(lab, len(sets["cooccurrence"]), len(sets["with_digits"]))
        for mode, k in sets["patterns"].items():
            print(mode, k["counts"], len(k["hits"]))
    save(out / "name-band.json.gz", data)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
