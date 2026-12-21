"""Test concealment as numerical omission, keeping literal number strings."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree

from directions import DOWN, UP
from historical import PAGE
from school import document
from sources import HERE, OLD, inv, commentary, save, scripture, table

LITERAL = re.compile(r"(\d+)")

FAMILY = tuple(sorted(int(f"{n:b}") for n in range(1, 16)))
A = set(FAMILY)


def flip(n):
    return int(f"{n:04}"[::-1])


def order_tests():
    tests = defaultdict(set)
    for drop in (0, 1, 1000):
        line = [x for x in FAMILY if x != drop]
        for op, seq in (
            ("original", line),
            ("reversed", line[::-1]),
            ("reflected", list(map(flip, line))),
            ("both", list(map(flip, line[::-1]))),
        ):
            for span in range(4, len(seq) + 1):
                for i in range(len(seq) - span + 1):
                    tests[tuple(seq[i : i + span])].add(op + "/" + str(drop))
    return tests


MATCHES = order_tests()
ENDPOINT = re.compile(r"مخزون|مستور|مکنون|مكنون|محجوب|مخفي|مخفی|پنهان")
NOUNS = {
    "point": "نقطه نقطة نقط نقطا نقاط نقاطا نقطات نقطتان نقطتين نقطها نقطهها نقطههاي نقطهٴ نقطۀ",
    "stroke": "الف الفا الفات الالف الفها الفهاي الفاتك",
    "stage": "منزل منزلا منازل مرحله مرحلة مراحل مراتب مرتبه مرتبة رتبه رتبة رتب درجه درجة درجات مقام مقامات منزله منزلة",
    "zero": "صفر صفرا اصفار صفور فاصله فاصلة فواصل رقم ارقام رقما قوه قوة قوي قوا توان مرتبت",
}
TERMS = {
    c + a + t: g
    for g, forms in NOUNS.items()
    for t in forms.split()
    for c in ("", "و", "ف")
    for a in ("", "ب", "ال", "بال", "لل", "ك", "كال", "ل")
}


def digits(s):
    """Same Arabic word offsets as before. Record digit offsets between Arabic words."""
    if not any(c.isdecimal() for c in s):
        yield from inv.normalize(s).split()
        return
    for pos, part in enumerate(LITERAL.split(s)):
        if pos % 2:
            yield int(part) if len(part) <= 12 else -1
        else:
            yield from inv.normalize(part).split()


def works(path, extra, simple, early, schoolpath, volumes):
    base = Path(path)
    order = {**inv.catalog(base), **commentary.ab_catalog(base)}
    seen = set()
    for name in inv.SNAPSHOT["sha256"]:
        if not name.startswith("original-"):
            continue
        for filename, raw in inv.contents(base, name):
            key = filename.removesuffix(".txt")
            if key in order:
                assert key not in seen
                seen.add(key)
                yield key, enumerate(inv.paragraphs(raw), 1)
    assert len(seen) == 23220  # Includes six AB records lacking Arabic tokens.
    for k, row in json.loads((OLD / "prayer-sources.json").read_bytes()).items():
        data = Path(extra, row["url"].rsplit("/", 1)[1]).read_bytes()
        assert sha256(data).hexdigest() == row["sha256"]
        raw = data.decode().split("#META#Header#End#", 1)[1]
        yield k, enumerate(re.split("(?m)^#+", PAGE.sub(" ", raw)), 1)
    # Tanzil rows only, ignoring sura and verse numbers.
    list(scripture(simple))
    for s in Path(simple).read_text().splitlines():
        if s[:1].isdigit():
            a, b, t = s.split("|")
            yield f"Q.{a}.{b}", [(1, t.replace("ۥ", "").replace("ۦ", ""))]
    for code, meta in json.loads((HERE / "earlier.json").read_bytes()).items():
        data = Path(early, meta["url"].rsplit("/", 1)[1]).read_bytes()
        assert sha256(data).hexdigest() == meta["sha256"]
        raw = data.decode().split("#META#Header#End#", 1)[1]
        del data

        def pages(raw):
            seen = Counter()
            start = 0
            for m in PAGE.finditer(raw):
                vol, n = m.groups()
                seen[vol, n] += 1
                v = seen[vol, n]
                key = n if v == 1 else f"{n}_{v}"
                yield code + "v" + vol, key, raw[start : m.start()]
                start = m.end()
            if raw[start:].strip():
                yield code + "v" + vol, "end", raw[start:]

        for k, g in groupby(pages(raw), key=lambda x: x[0]):
            yield k, ((n, s) for _, n, s in g)
        del raw
    for k, row in json.loads((HERE / "school-sources.json").read_bytes()).items():
        fs = Path(schoolpath, row["url"].rsplit("/", 1)[1])
        # All normalized words have their own check in school.py. Digits need the original bytes.
        assert sha256(fs.read_bytes()).hexdigest() == row["sha256"]
        yield k, ((n, s) for n, s in enumerate(document(fs), 1) if n > 4)
    for k, row in json.loads((HERE.parent / "alignments" / "volumes.json").read_bytes()).items():
        data = Path(volumes, k + ".xhtml").read_bytes()
        assert sha256(data).hexdigest() == row["sha256"]
        ps = (p for p in ElementTree.fromstring(data).iter() if p.tag.split("}")[-1] == "p")
        yield k, ((n, "".join(p.itertext())) for n, p in enumerate(ps, 1))


BASES = {
    14: "اربعه اربع اربعة اربعا",
    17: "سبعه سبع سبعة سبعا",
    31: "احدي واحده واحدة واحد احد احدا يك",
}
START = {
    p + t: q
    for q, u in BASES.items()
    for t in u.split()
    for p in ("", "و", "ف", "ال", "ب", "بال", "ل", "لل", "ك", "كال")
}
TEENS = {a + b for a in ("", "ال") for b in ("عشر", "عشره", "عشرة", "عشرا", "عشرهما", "عشرها")}
THIRTY = {
    p + a + b for p in ("و", "") for a in ("", "ال") for b in ("ثلثين", "ثلاثين", "ثلاثون", "ثلثون")
}
COMBINED = {
    p + t: q
    for q, terms in [
        (14, "چهارده چهاردهگانه چهاردهم اربععشر اربعهعشر اربعةعشر اربععشره اربععشرة"),
        (17, "هفده هفدهم هفدهگانه سبععشر سبعهعشر سبعةعشر سبععشره سبععشرة"),
        (31, "سيويك احديوثلثين احديوثلاثين"),
    ]
    for t in terms.split()
    for p in ("", "و", "ف", "ب", "ال", "بال")
}


def numbers(w):
    for i, t in enumerate(w):
        if t in COMBINED:
            yield i, i, COMBINED[t]
        elif t in (14, 17, 31):
            yield i, i, t
        elif t in START and i + 1 < len(w):
            n = START[t]
            if n == 31:
                j = i + 1 + int(w[i + 1] == "و")
                if j < len(w) and w[j] in THIRTY:
                    yield i, j, 31
            elif w[i + 1] in TEENS:
                yield i, i + 1, n
        elif t in ("سي", "وسي", "سيو", "وسيو") and i + 1 < len(w):
            j = i + 1 + int(w[i + 1] == "و")
            if j < len(w) and w[j] in ("يك", "ويك", "يكم", "ويكم"):
                yield i, j, 31


def process(k, ps, rows, stats):
    w = []
    coords = []
    offset = []
    num = []
    count = 0
    for p, s in ps:
        n = 0
        serial = 0
        for t in digits(s):
            if isinstance(t, int):
                num.append(len(w))
                serial += 1
                loc = f"{n}+{serial}"
            else:
                n += 1
                count += 1
                serial = 0
                loc = str(n)
            offset.append(count)
            coords.append((p, loc))
            w.append(t)

    def at(i):
        p, n = coords[i]
        return str(p) + "." + n

    g = k[:2] if k[:1].isupper() else "BRL"
    c = stats[g]
    c["works"] += 1
    c["words"] += count
    c["numbers"] += len(num)
    events = []
    for i, j, n in numbers(w):
        c[f"raw{n}"] += 1
        for h in range(max(i - 6, 0), min(len(w), j + 7)):
            if w[h] in TERMS:
                typ = TERMS[w[h]]
                if typ == "stroke" and n != 31 or typ != "stroke" and n == 31:
                    continue
                events.append((i, j, n, h, typ))
    for i, j, n, h, typ in events:
        c[f"n{n}/{typ}"] += 1
        other = [
            (a, place)
            for a, _, m, place, group in events
            if (m == 31) != (n == 31)
            and (abs(offset[a] - offset[i]) <= 250 or coords[a][0] == coords[i][0])
        ]
        near = range(max(0, min(i, h) - 100), min(len(w), max(j, h) + 101))
        pos = [
            a
            for a in near
            if isinstance(w[a], str)
            and (UP.search(w[a]) or DOWN.search(w[a]) or ENDPOINT.search(w[a]))
        ]
        rows["counts"].append(
            [
                k,
                at(i),
                at(h),
                n,
                typ,
                h - i if h < i else h - j,
                " ".join(map(str, w[i : j + 1])),
                w[h],
                " ".join(sorted({at(a) for a, place in other})),
                " ".join(at(a) for a in pos),
                " ".join(w[a] for a in pos),
            ]
        )
    # Every window starting at a digit. Record exact order matches of
    # length >=4 even if embedded inside an unrelated longer run.
    for s, i in enumerate(num):
        if w[i] not in A:
            continue
        end = s + 1
        while end < len(num) and w[num[end]] in A and offset[num[end]] - offset[i] <= 80:
            end += 1
        if end - s < 4:
            continue
        seq = tuple(w[p] for p in num[s:end])
        c["starts4"] += 1
        left = s == 0 or w[num[s - 1]] not in A or offset[num[end - 1]] - offset[num[s - 1]] > 80
        if left:
            c["maximal"] += 1
            rows["runs"].append(
                [
                    k,
                    at(i),
                    at(num[end - 1]),
                    offset[num[end - 1]] - offset[i],
                    len(seq),
                    len(set(seq)),
                    " ".join(map(str, seq)),
                ]
            )
        for length in range(4, min(15, len(seq)) + 1):
            q = seq[:length]
            if q not in MATCHES:
                continue
            p = num[s + length - 1]
            tags = [
                t
                for t in w[max(0, i - 80) : p + 81]
                if isinstance(t, str) and (UP.search(t) or DOWN.search(t) or ENDPOINT.search(t))
            ]
            c["matched"] += 1
            rows["ordered"].append(
                [
                    k,
                    at(i),
                    at(p),
                    length,
                    " ".join(map(str, q)),
                    " ".join(sorted(MATCHES[q])),
                    " ".join(tags),
                ]
            )


def main(*args):
    stats = defaultdict(Counter)
    rows = defaultdict(list)
    for k, ps in works(*args):
        process(k, ps, rows, stats)
    table(
        "hidden-counts.csv",
        "source at near number noun distance form term other direction signs",
        rows["counts"],
    )
    table("hidden-runs.csv", "source start end span digits unique values", rows["runs"])
    table("hidden-ordered.csv", "source start end size sequence tests signs", rows["ordered"])
    save("hidden.json", dict(counts=stats, sequence=FAMILY, opposite=list(map(flip, FAMILY))))
    print({k: len(r) for k, r in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
