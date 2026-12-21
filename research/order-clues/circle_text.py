"""Textual inputs for the ring comparisons. No facsimile pixels or PI cache are distributed."""

import re
import hashlib
import json
from pathlib import Path
from stage import read, normalize
from positions import val

BASMALA = "بسم الله الرحمن الرحيم"
SIX = "فرد حي قيوم حكم عدل قدوس"
A = BASMALA.replace(" ", "")
B = SIX.replace(" ", "")
assert len(A) == len(B) == 19 and val(A) == 786 and val(B) == 800

# Exact left edges in the normalized version of BB00032 para. 69.
START = (
    "الحمد",
    "اياك",
    "اهدنا",
    "تعز",
    "عنت",
    "احسن",
    "سيجعل",
    "و ياتيه",
    "مسته",
    "قال",
    "فتعالي",
    "ان الله",
    "ان الله",
    "لا يحزنهم",
    "فرحين",
    "انا فتحنا",
    "و ينصرك",
    "وان جندنا",
    "يعلمكم",
    "و لسوف",
)
# For repeated formulae, references are examples.
REFS = "1.2 1.5 1.6 3.26 20.111 28.77 65.7 14.17 2.214 18.78 20.114 4.23 4.56 21.103 3.170 48.1 48.3 37.173 2.151 93.5".split()
ALT = {
    3: "اهدنا الصراط المستقيم",
    9: "مستهم الباساء والضراء",
    14: "لا يحزنهم الفزع الاكبر",
    15: "فرحين بما اتيهم من فضله",
}
# Whole-phrase reconstructions. The 04 label and 11 hamza need a separate cell treatment.
PLATES = {
    1: "ان الله كان عزيزا حكيما",
    4: "حسبنا الله ونعم الوكيل",
    9: "اياك نعبد واياك نستعين",
    10: "هنالك الولايت لله الحق",
    11: "الملك يومذ الحق للرحمن",
    12: "لله ملك السموات والارض",
    15: "فتعالي الله الملك الحق",
}
# Witness names c = Cambridge, excluding framing material
NAMES = "بر سلام متكبر الله لطيف لطيف هيبة الله لطيف رب حي معبود نور الله لطيف رحمن حكيم ايدي مقصود".split()
NAMES_PI = NAMES[:5] + [NAMES[6], NAMES[5]] + NAMES[7:]
HEADER = "الله هو عالم رحمن رحيم ملك قدوس سلام مؤمن مهيمن عزيز جبار متكبر سبحان خالق بارئ مصور عزيز حكيم".split()


# Construct a reading, not a diplomatic transcription.
def expanded(w):
    return {
        "هيبة": "يا ذا الهيبة الدائمة",
        "ايدي": "يا ذا الايدي الباسطة",
        "الله": "هو الله",
    }.get(w, "هو ال" + w)


def joined(t):
    return t.replace(" ", "")


def conjunctions(t):
    return re.sub(r"(?<!\S)و ", "و", t)


def para(cache, i):
    return next(t for k, n, t in read(cache) if (k, n) == ("BB00032", i))


def printlist(cache):
    units = para(cache, 69).split(" ثم ")
    assert len(units) == len(START) == 20
    rows = [conjunctions(x[x.index(y) :]) for x, y in zip(units, START)]
    assert [len(joined(x)) for x in rows] == [
        18,
        19,
        11,
        19,
        19,
        19,
        19,
        19,
        18,
        19,
        19,
        19,
        19,
        19,
        23,
        19,
        19,
        19,
        19,
        18,
    ]
    return dict(enumerate(rows, 1))


def pools(cache):
    base = {f"pi{i:02}": joined(x) for i, x in printlist(cache).items() if len(joined(x)) == 19}
    base.update({f"alt{i:02}": joined(x) for i, x in ALT.items()})
    plates = {f"plate{i:02}": joined(x) for i, x in PLATES.items() if len(joined(x)) == 19}
    assert all(len(x) == 19 for x in base.values())
    return base, plates


def cleanq(text):
    # U+06E5, U+06E6 are small recitation letters which survive ordinary marks handling.
    return normalize(text.replace("ۥ", "").replace("ۦ", ""))


HASHES = {
    "json": "d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4",
    "simple": "7c74ab21103b99d8d0bacd94e7c11f5f5855b22d3f0d32e1f09fb6cd73764b58",
    "uthmani": "36da55e256f54f4838b6fa1c78781734346c8d9ffde52daf5a3cbfa32626a08c",
}


def quran(path, kind="json"):
    data = Path(path).read_bytes()
    if kind == "json":
        rows = [
            (c["id"], row["id"], row["text"]) for c in json.loads(data) for row in c["verses"]
        ]
    else:
        lines = [x for x in data.decode("utf8").splitlines() if x[:1].isdigit()]
        data = "\n".join(lines).encode()
        rows = [x.split("|") for x in lines]
    assert len(rows) == 6236 and hashlib.sha256(data).hexdigest() == HASHES[kind]
    return {str(c) + "." + str(i): cleanq(x).split() for c, i, x in rows}
