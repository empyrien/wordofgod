"""Stand-alone verification. Standard library only. No PI archive or project imports required.
Usage: python3 verify_187.py /path/to/simple-clean.txt /path/to/uthmani.txt
Use Tanzil v1.1, text with chapter and verse numbers, simple clean and Uthmani, respectively.
"""

from pathlib import Path
from hashlib import sha256
import sys, unicodedata
from collections import Counter, defaultdict

EXPECTED = [
    "7c74ab21103b99d8d0bacd94e7c11f5f5855b22d3f0d32e1f09fb6cd73764b58",
    "36da55e256f54f4838b6fa1c78781734346c8d9ffde52daf5a3cbfa32626a08c",
]
WEIGHTS = dict(
    zip(
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
        [
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9,
            10,
            20,
            30,
            40,
            50,
            60,
            70,
            80,
            90,
            100,
            200,
            300,
            400,
            500,
            600,
            700,
            800,
            900,
            1000,
        ],
    )
)
WEIGHTS.update({"ء": 1, "ة": 5, "ئ": 10, "ؤ": 6, "ى": 10})


def letters(t, double=False):
    t = unicodedata.normalize("NFKC", t).translate(str.maketrans("أإٱآکی", "ااااكي"))
    keep = []
    for ch in t:
        if ch in WEIGHTS or ch.isspace():
            keep.append(ch)
        elif double and ch == "\u0651" and keep and keep[-1] in WEIGHTS:
            keep.append(keep[-1])
    return "".join(keep).split()


def total(t, alif):
    return sum(1 if x == "ى" and alif else WEIGHTS[x] for w in t for x in w)


def ind(x, alif):
    return total(x[:2], alif), total(x, alif)


def read_text(path, version, double=False):
    lines = [s for s in Path(path).read_text(encoding="utf8").splitlines() if s[:1].isdigit()]
    assert (
        sha256("\n".join(lines).encode()).hexdigest() == EXPECTED[version] and len(lines) == 6236
    )
    for line in lines:
        c, n, text = line.split("|")
        yield (int(c), int(n)), letters(text, double)


def collect(data, trim, alif, remove):
    bank = defaultdict(list)
    for ref, parts in data:
        if (
            remove
            and ref[0] != 1
            and ref[1] == 1
            and parts[:4] == letters("بسم الله الرحمن الرحيم")
        ):
            parts = parts[4:]
        width = 0
        for j in range(len(parts) - 1, -1, -1):
            width += len(parts[j])
            if width > 20:
                break
            if width == 19 or (
                trim and width == 20 and parts[j].startswith("و") and len(parts[j]) > 1
            ):
                z = parts[j:].copy()
                if width == 20:
                    z[0] = z[0][1:]
                # Under a different alif-maksura convention keep the ى distinction.
                form = tuple(s if alif else s.replace("ى", "ي") for s in z)
                bank[form].append(ref)
    return bank


def audit(data, trim=False, alif=False, remove=False):
    source = letters("بمیزان وحساب على قدر معلوم رزقی معیّن")
    heads, t = ind(source, alif)
    bank = collect(data, trim, alif, remove)
    by = Counter(total(w, alif) for w in bank)
    full = sum(by[t - total(w, alif)] for w in bank)
    possible = [
        (bank[a], bank[b])
        for a in bank
        if len(a) >= 2 and total(a[:2], alif) == heads
        for b in bank
        if total(a, alif) + total(b, alif) == t
    ]
    return dict(
        n=len(bank), pre=heads, goal=t, total_only=full, both=len(possible), results=possible
    )


def unguided(data, trim=False, alif=False):
    """Receive no opening words, verses or target values. Explicit nested loops."""
    bank = collect(data, trim, alif, False)
    lines = {t: ind(t, alif) for t in bank if len(t) == 4}
    count = shared = numeric = 0
    both = []
    echo = []
    for a, (p, m) in lines.items():
        for b, (_, n) in lines.items():
            if a == b:
                continue
            count += 1
            match = n - m == 2 * p
            numeric += match
            if a[2] == b[2]:
                shared += 1
                if match:
                    both.append((bank[a], bank[b]))
                if a[2] == "و" + b[0]:
                    echo.append((bank[a], bank[b]))
    return dict(
        n=len(lines), ordered=count, shared=shared, arithmetic=numeric, both=both, verbal=echo
    )


def run(simple, uthmani):
    for phrase in [
        "بمیزان وحساب على قدر معلوم رزقی معین",
        "حسبنا الله ونعم الوكيل نعم المولى ونعم النصير",
    ]:
        words = letters(phrase)
        print("Words", [total([w], False) for w in words], ind(words, False))
        assert ind(words, False) == (187, 1274)
        assert ind(words, True) == (187, 1265)
    for version, path in enumerate((simple, uthmani)):
        data = list(read_text(path, version))
        for opt in ({}, {"trim": True}, {"alif": True}):
            r = unguided(data, **opt)
            print("No input words", version, opt, r)
            if not opt.get("alif"):
                assert r["both"] == r["verbal"] == [([(3, 173)], [(8, 40)])]
                if version == 0 and not opt:
                    assert [r[k] for k in ["n", "ordered", "shared", "arithmetic"]] == [
                        556,
                        308580,
                        2134,
                        88,
                    ]
        if version == 1:
            doubled = list(read_text(path, version, double=True))
            print("Double shadda for width and value", unguided(doubled))
        for option in ({}, {"trim": True}, {"alif": True}, {"remove": True}):
            out = audit(data, **option)
            print(["Simple", "Uthmani"][version], option, out)
            if version == 0 and not option:
                assert (
                    out["results"] == [([(3, 173)], [(8, 40)])]
                    and out["n"] == 1144
                    and out["total_only"] == 194
                )


if __name__ == "__main__":
    run(*sys.argv[1:])
