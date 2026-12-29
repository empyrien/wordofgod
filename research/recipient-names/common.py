"""Texts, recipients, names and letter streams for the recipient-name tests."""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory
from predict import normalize
NAMES = json.loads((HERE / "names.json").read_text(encoding="utf-8"))
TABLE = {**NAMES["men"], **NAMES["women"]}
FOLD = str.maketrans({"ة": "ه", "ؤ": "و", "ئ": "ي", "ء": None})
norm = lambda s: normalize(s).translate(FOLD)
RELATION = set("""son sons daughter daughters wife mother father brother brothers sister sisters uncle aunt cousin nephew niece husband
grandson grandmother household family relative relatives related parents descendants namesake companion friends people believers believer
followers house associates scribe ibn bint ukht akh umm um khal khalih ammih amu walid servant various""".split())
FEMALE = set(NAMES["women"]) | set("khanum baygum bagum bigum bibi khatun lady amati mrs umm".split())
KEYS = sorted(TABLE, key=lambda k: (-k.count(" "), -len(k)))
PATTERN = re.compile(r"\b(" + "|".join(map(re.escape, KEYS)) + r")\b")
VALUES = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ", [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)]))
VALUES.update({"پ": 2, "چ": 3, "ژ": 7, "گ": 20})
abjad = lambda w: sum(VALUES.get(c, 0) for c in w)
LETTERS = {}
for names, letter in (("الف", "ا"), ("با", "ب"), ("تا", "ت"), ("ثا", "ث"), ("جيم", "ج"), ("حا", "ح"), ("خا", "خ"), ("دال", "د"), ("ذال", "ذ"),
                      ("را", "ر"), ("زا زاي", "ز"), ("سين", "س"), ("شين", "ش"), ("صاد", "ص"), ("ضاد", "ض"), ("طا", "ط"), ("ظا", "ظ"), ("عين", "ع"),
                      ("غين", "غ"), ("فا", "ف"), ("قاف", "ق"), ("كاف", "ك"), ("لام", "ل"), ("ميم", "م"), ("نون", "ن"), ("ها", "ه"), ("واو", "و"), ("يا", "ي")):
    for n in names.split():
        LETTERS["ال" + n] = letter
        if n not in ("يا", "ها", "با", "را", "تا"):  # ordinary words of Arabic or Persian
            LETTERS[n] = letter


def recipient(field):
    """Names in catalogue order and the sex marker, or None for a person described through a relation."""
    text = re.sub(r"['‘’`]", "", field.lower()).replace("-", " ")
    text = re.split(r"\bet al\b|\band\b|\bbackground\b", text)[0]
    words = re.findall(r"[a-z]+", text)
    cut = next((i for i, w in enumerate(words) if w in RELATION), None)
    if cut is not None:
        return None
    text = " ".join(words)
    names = []
    for m in PATTERN.finditer(text):
        a = TABLE[m[1]]
        if len(a) >= 3 and a not in names:
            names.append(a)
    return (tuple(names), any(w in FEMALE for w in words)) if names else None


def load(folder):
    out, seen = [], set()
    for pin, row, raw in sorted(inventory.records(Path(folder)), key=lambda x: x[0]):
        if pin[:2] not in ("BB", "BH"):
            continue
        who = recipient(row["Recipient"])
        if not who:
            continue
        paras = [w for w in (norm(p).split() for p in inventory.paragraphs(raw)) if w]
        words = [w for p in paras for w in p]
        if not words:
            continue
        body = [w for p in paras[1:] for w in p] or words
        key = (who[0], tuple(body[:10]))
        if key in seen:
            continue
        seen.add(key)
        out.append(dict(pin=pin, names=who[0], female=who[1], language=row["Language"].strip(), paras=paras, words=words, hamza=normalize(raw.decode("utf-8-sig")).split()))
    for author in ("BB", "BH"):
        rows = sorted((r for r in out if r["pin"].startswith(author)), key=lambda r: (len(r["words"]), r["pin"]))
        for i, r in enumerate(rows):
            r["stratum"] = (author, r["language"], i * 5 // len(rows), r["female"])
    return out


def letter_marks(words):
    """Letters written apart or named, all of them and those called with the vocative. Words keep their hamza here."""
    def letter(w):
        if len(w) == 1 and w != "و":
            return w
        if w in ("هاء", "الهاء"):
            return "ه"
        if w in ("ياء", "الياء"):
            return "ي"
        return LETTERS.get(w.translate(FOLD), "")
    return "".join(map(letter, words)), "".join(letter(b) for a, b in zip(words, words[1:]) if a == "يا")


def streams(r):
    p, w = r["paras"], r["words"]
    second = len(p[0])
    return {1: "".join(x[0][0] for x in p), 2: "".join(x[-1][-1] for x in p),
            3: "".join(x[0] for x in w), 4: "".join(x[-1] for x in w),
            5: ("".join(x[0] for x in w[:12]), "".join(x[0] for x in w[second:second + 12]))}


def hits(r, names):
    """For every test, the names that are hits in this text."""
    s = streams(r)
    out = {t: {n for n in names if n in s[t]} for t in (1, 2, 3, 4)}
    out[5] = {n for n in names if any(x.startswith(n) for x in s[5])}
    opening = {x for w in (r["paras"][0] if len(r["paras"][0]) <= 16 else []) for x in (w, w[2:] if w.startswith("ال") else w) if len(x) >= 3}
    values = {}
    for x in opening:
        values.setdefault(abjad(x), set()).add(x)
    equal = {n for n in names if any(x != n and x != "ال" + n and n != "ال" + x for x in values.get(abjad(n), ()))}
    bab = r["pin"].startswith("BB")
    out[6], out[7] = (set(), equal) if bab else (equal, set())
    text = set(r["words"])
    joined = "".join(r["words"])
    out["A"] = {n for n in names if n in text or ("الله" in n or "ال" in n[2:5] or n.startswith("ابو")) and n in joined}
    marks = "".join(w if len(w) == 1 and w != "و" else LETTERS.get(w, "") for w in r["words"])
    out["B"] = {n for n in names if n in marks}
    every, called = letter_marks(r["hamza"])
    out["B2"] = {n for n in names if n in every or n in called}
    return out
LETTERS_ROMAN = set("alif ba jim dal dhal ra zi sin shin sad dad ta za ayn ghayn fa qaf kaf lam mim nun vav hi ha ya kha khi bi ri".split())
