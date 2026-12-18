"""Read number phrases in manuscript transcriptions. See scope-plan.md."""

import sys
import re
import json
import gzip
from pathlib import Path
from switches import val, ab, profile, numbers, family
from switch_audit import keep, records, paragraphs
from switch_benchmark import BRACKETS

HERE = Path(__file__).resolve().parent
MARK = re.compile("[وف]?[بل]?عدد")
FULL = "الف باء تاء ثاء جيم حاء خاء دال ذال راء زاء سين شين صاد ضاد طاء ظاء عين غين فاء قاف كاف لام ميم نون هاء واو ياء".split()
ABC = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
assert len(ABC) == len(FULL) == 28
LETTER = dict(zip(FULL, ABC))
LETTER.update({k[:-1]: v for k, v in list(LETTER.items()) if k.endswith("ء")})
LETTER["زاي"] = "ز"
FIXED = set("واحد وحيد حي هو بهاج وهاب باب حق متكبر مستغيث مستغاث الله".split())
KULL = re.compile("كلش(?:يي?ء?|ئ|يئ)")
SIMPLE = {
    1: "يك",
    2: "دو اثنان اثنين اثنتان اثنتين",
    3: "سه ثلاث ثلث ثلاثة ثلاثه ثلثة ثلثه",
    4: "چهار اربع اربعه اربعة",
    5: "پنج خمس خمسه خمسة",
    6: "شش ست ستة سته",
    7: "هفت سبع سبعه سبعة",
    8: "هشت ثمان ثماني ثمانيه ثمانية",
    9: "نه تسع تسعه تسعة",
    10: "ده عشر عشرة عشره",
    11: "يازده",
    12: "دوازده",
    13: "سيزده",
    14: "چهارده",
    15: "پانزده",
    16: "شانزده",
    17: "هفده",
    18: "هجده",
    19: "نوزده",
    20: "بيست عشرون عشرين",
    30: "سي ثلاثون ثلاثين ثلثون ثلثين",
    40: "چهل اربعون اربعين",
    50: "پنجاه خمسون خمسين",
    60: "شصت ستون ستين",
    70: "هفتاد سبعون سبعين",
    80: "هشتاد ثمانون ثمانين",
    90: "نود تسعون تسعين",
    100: "صد مئة مائة مائه",
}
NUM = {t: n for n, spellings in SIMPLE.items() for t in spellings.split()}
TEENS = {
    t: n + 10 for n, forms in SIMPLE.items() if 2 <= n <= 9 for t in forms.split()[1:]
}
TEENS.update(احد=11, احدي=11, اثنا=12, اثني=12, اثنتي=12, اثنتا=12)


def bare(t):
    return (
        t[2:]
        if t.startswith("ال") and len(t) > 2 and t not in ("الله", "اللهم", "الف")
        else t
    )


def symbol(t):
    return LETTER.get(bare(t))


def cardinal(w, i):
    t = w[i]
    if t.startswith("و") and t != "واحد":
        t = t[1:]
    if i + 1 < len(w) and t in TEENS and w[i + 1] in ("عشر", "عشرة", "عشره"):
        return TEENS[t], 2
    if t in NUM:
        return NUM[t], 1
    return None


def operand(w, i):
    if i + 1 >= len(w):
        return
    modifier = w[i + 1] if w[i + 1] in ("اسم", "حرف") else ""
    a = i + 1 + bool(modifier)
    if a >= len(w) or not w[a].isalpha():
        return
    t = w[a]
    b = a + 1
    y = bare(t)
    kind = "word"
    first = symbol(t)
    if first:
        expr = first
        kind = "letter"
        while b < len(w):
            j = b + (w[b] == "و")
            if not w[b].startswith("و") or j >= len(w):
                break
            sym = symbol(w[j] if j != b else w[b][1:])
            if not sym:
                break
            expr += sym
            b = j + 1
    elif KULL.fullmatch(y) or (b < len(w) and KULL.fullmatch(y + w[b]) and y == "كل"):
        if y == "كل":
            y += w[b]
            b += 1
        expr = y
        kind = "all"
    else:
        expr = y
    if not expr or not set(expr) <= ab.keys():
        return
    actual = profile(expr)
    alt = actual[0]
    if modifier == "اسم" and bare(t) == "اعظم":
        alt = val("بهاء")
    elif c := cardinal(w, a):
        alt = c[0]
    bound = val(w[a + 1]) if a + 1 < len(w) and w[a + 1].isalpha() else 0
    modes = dict(
        scope=actual[0],
        raw=val(w[i + 1]),
        word=val(bare(t)),
        single=val(first or bare(t)),
        two=val(bare(t)) + bound,
        article=val(t) if kind == "word" else actual[0],
        middle=actual[1],
        small=actual[2],
        retrospective=alt,
    )
    return dict(
        kind=kind,
        operand=expr,
        form=" ".join(w[i + 1 : b]),
        end=b,
        restricted=kind != "word" or y in FIXED,
        modes=modes,
    )


def vicinity(w, start, step):
    pos = []
    for n in range(8):
        j = start + n * step
        if not 0 <= j < len(w) or w[j] == "|" or MARK.fullmatch(w[j]):
            break
        pos.append(j)
    return sorted(pos)


def findnum(w, pos, mode):
    found = []
    skip = -1
    for j in pos:
        if j == skip:
            continue
        if mode == "digits":
            if w[j].isdecimal():
                found.append([j + 1, int(w[j]), w[j]])
        elif c := cardinal(w, j):
            n, width = c
            if width == 2:
                if j + 1 not in pos:
                    continue
                skip = j + 1
            found.append([j + 1, n, " ".join(w[j : j + width])])
    return found


def tokens(t):
    return " | ".join(keep(p).replace("ّ", "") for p in BRACKETS.split(t)).split()


def inventory(folder):
    known = {
        tuple(r[:2])
        for r in json.loads((HERE / "switch-benchmark.json").read_text())[
            "external_locations"
        ]
    }
    for k, _, raw in records(folder):
        if k != family(k):
            continue
        for n, t in enumerate(paragraphs(raw), 1):
            w = tokens(t)
            for i, m in enumerate(w):
                if not MARK.fullmatch(m):
                    continue
                r = operand(w, i)
                if not r:
                    continue
                b = r["end"]
                for side, j in [("left", i - 1), ("right", b)]:
                    other = w[j] if 0 <= j < len(w) and w[j].isalpha() else ""
                    r[side] = [other, val(other), val(bare(other))]
                    region = vicinity(w, j, -1 if side == "left" else 1)
                    for mode in ("digits", "spelled"):
                        if mode == "spelled" and not r["restricted"]:
                            continue
                        a = findnum(w, region, mode)
                        if a:
                            r[mode + "_" + side] = a[-1 if side == "left" else 0]
                yield dict(k=k, p=n, i=i + 1, old=(k, n) in known, **r)


def calibration(folder):
    raw = next(r for k, _, r in records(folder, "BB") if k == "BB00005")
    p = paragraphs(raw)
    strict = []
    tolerant = []
    for n in [1417, 1418, 1419]:
        w = tokens(p[n - 1])
        for i, t in enumerate(w):
            if t not in ("عدد", "عد", "عددي"):
                continue
            r = operand(w, i)
            if r is None:
                continue
            tolerant.append([n, i + 1, t, r])
            if t == "عدد":
                strict.append(r["form"])
    expected = numbers()["base"]
    assert len(tolerant) == 10 and len(strict) == 8
    labels = [x[3]["operand"] for x in tolerant]
    assert labels == ("وحيد محبوب جزل اله مح س باسط وازع ملوك حق").split()
    assert "اثني وثلاثين" in " ".join(tokens(p[1417]))
    full = labels[:2] + [None] + labels[2:]
    names = "".join(w for w in tokens(p[1508]) if w.isalpha()).split("يا")[1:]
    figures = [int(w) for w in tokens(p[1508]) if w.isdecimal()]
    assert figures[:5][::-1] + figures[5:][::-1] == expected
    assert len(names) == 11
    comparison = []
    for x, y, t in zip(full, names, expected):
        assert val(y) == t
        if x:
            assert val(x) == t
        relation = (
            "cardinal"
            if not x
            else "same"
            if x == y
            else "anagram"
            if sorted(x) == sorted(y)
            else "sum_only"
        )
        comparison.append([x, y, t, relation])
    targets = expected[:2] + expected[3:]
    score = {
        mode: sum(t == r[3]["modes"][mode] for r, t in zip(tolerant, targets))
        for mode in tolerant[0][-1]["modes"]
    }
    return dict(
        strict=strict,
        tolerant=tolerant,
        expected=expected,
        comparison=comparison,
        score=score,
    )


def score(rows):
    def stat(v, label):
        return dict(
            n=len(v),
            works=len({x["k"] for x in v}),
            hits={
                m: sum(
                    t[m] == target
                    for t, target in [(x["modes"], x[label][1]) for x in v]
                )
                for m in rows[0]["modes"]
            },
        )

    def group(v):
        d = dict(count=len(v))
        letters = [r for r in v if r["kind"] == "letter"]
        for name, subset in [
            ("letters", letters),
            ("chain", [r for r in letters if len(r["operand"]) > 1]),
        ]:
            d[name] = dict(count=len(subset), works=len(set(r["k"] for r in subset)))
            for side in ("left", "right"):
                d[name][side] = {
                    m: sum(r["modes"][m] in r[side][1:] for r in subset)
                    for m in ("scope", "word", "single")
                }
        for mode in ("digits", "spelled"):
            for side in ("left", "right"):
                label = mode + "_" + side
                d[label] = stat([r for r in v if label in r], label)
        return d

    return {
        k: group(
            [
                r
                for r in rows
                if r["k"].startswith(k[:2]) and r["old"] == k.endswith("old")
            ]
        )
        for k in ("BB", "BH", "BH_old")
    }


def save(folder, out):
    rows = list(inventory(folder))
    d = dict(calibration=calibration(folder), results=score(rows))
    (out / "scope-results.json").write_text(
        json.dumps(d, ensure_ascii=False, indent=2) + "\n"
    )
    with (
        open(out / "scope-positions.json.gz", "wb") as f,
        gzip.GzipFile(filename="", mode="wb", mtime=0, fileobj=f) as g,
    ):
        g.write(json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode())
    print(d["calibration"]["score"], len(rows))
    for a, r in d["results"].items():
        print(
            a,
            r["count"],
            r["letters"],
            r["chain"],
            [(t, r[t]["n"], r[t]["hits"]["scope"]) for t in r if "_" in t],
        )


if __name__ == "__main__":
    save(Path(sys.argv[1]), Path(sys.argv[2]))
