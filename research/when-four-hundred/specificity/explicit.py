"""Search the actual PI paragraphs for numbers. Keep digits outside letter folding."""

from collections import Counter
from unicodedata import normalize
import re

from joined import args, save, signature
from corpus import catalogue, OLD, NEW, SPECIAL, archive, inv, manifest, write

AR_UNIT = r"ثمان(?:يه|ية|ى|يا|ي|ا)?"
EIGHTY = r"ثمان(?:ين|ون)"
HUNDRED = r"(?:ال)?(?:مائة|مائه|مئة|مئه|مايه|ماية|ماءه|ماءة)"
JOIN = r" *و *"
LOW = AR_UNIT + JOIN + EIGHTY
PER_LOW = r"هشتاد" + JOIN + r"هشت"
HEAD = r"(?<!\w)[وف]?(?:[بلك])?(?:ال)?"
TAIL = r"(?!\w)"
DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def patterns():
    result = {}
    for n, d, dp in ((400, r"اربع(?:ه|ة)?", "چهار"), (800, AR_UNIT, "هشت")):
        hi = d + r" *" + HUNDRED
        hip = dp + r" *صد"
        for language, a, b in (("Arabic", hi, LOW), ("Persian", hip, PER_LOW)):
            if n == 400:
                result[400, language] = re.compile(HEAD + a + TAIL)
            result[n + 88, language] = re.compile(
                HEAD + "(?:" + a + JOIN + b + "|" + b + JOIN + a + ")" + TAIL
            )
    return result


PATTERNS = patterns()
DIG = re.compile(r"(?<![0-9])(400|488|888)(?![0-9])")
OPEN = re.compile(r"(?<!\w)[وف]?(?:ال)?(?:فتح|تفتح|فتحت)(?!\w)")
QUICK = re.compile(r"اربع|چهار|هشت|ثمان")


def search(s):
    normalized = inv.normalize(s)
    nearby = bool(OPEN.search(normalized))
    for m in DIG.finditer(normalize("NFKC", s).translate(DIGITS)):
        yield int(m[1]), "digits", m[1], nearby
    if QUICK.search(normalized):
        for (n, lang), expr in PATTERNS.items():
            for m in expr.finditer(normalized):
                yield n, lang, m[0], nearby


def tests():
    for n, s in [
        (888, "٨٨٨"),
        (488, "عدد ۴۸۸"),
        (888, "فثمانمائة وثمانية وثمانون"),
        (488, "وثمان وثمانين وأربع مئة"),
        (888, "بثمان‌مائة و ثمانیة و ثمانین"),
        (888, "هشتصد و هشتاد و هشت"),
        (488, "چهار‌صد و هشتادوهشت"),
        (400, "الاربعمائة فتح"),
    ]:
        assert n in [v[0] for v in search(s)], s
    assert not list(search("1488 ۴۰۰۰ ٨٨٨٨ 88"))
    assert not list(search("ثمانون و مائة"))
    assert list(search("بأن تفتح ٤٠٠"))[0][-1]


def raw(opts):
    _, _, new, excluded = manifest()
    old, a = catalogue(opts.base, OLD)
    late, b = catalogue(opts.update, NEW)
    seen = set()
    for path, spec, table, prefix, include in (
        (opts.base, OLD, old, "BB", None),
        (opts.update, NEW, late, "BH", new),
        (opts.base, OLD, old, "BH", None),
    ):
        for name in spec["sha256"]:
            if not name.startswith("original-"):
                continue
            for filename, e, t in archive(path, spec, name):
                k = filename.removesuffix(".txt")
                if (
                    not k.startswith(prefix)
                    or k in a
                    or k in b
                    or k in SPECIAL
                    or k in seen
                    or k not in table
                    or (include is not None and k not in include)
                ):
                    continue
                seen.add(k)
                for n, s in enumerate(inv.paragraphs(t.extractfile(e).read()), 1):
                    if (k, n) not in excluded:
                        yield k, n, s


def main(opts):
    tests()
    rows = []
    works = set()
    counts = Counter()
    for k, n, s in raw(opts):
        works.add(k)
        counts[k[:2] + "_paragraphs"] += 1
        for num, tag, matched, nearby in search(s):
            counts[f"{k[:2]}_{num}_{tag}"] += 1
            if num == 400 and not nearby:
                continue
            rows.append(
                dict(
                    id=k,
                    paragraph=n,
                    number=num,
                    kind=tag,
                    found=matched,
                    opening=int(nearby),
                    digest=signature(s),
                )
            )
    for k in sorted(works):
        counts[k[:2] + "_works"] += 1
    write(
        opts.out / "number-hits.csv",
        rows,
        ["id", "paragraph", "number", "kind", "found", "opening", "digest"],
    )
    save(opts.out / "numbers.json", dict(counts))
    print(counts)
    print(
        len(rows),
        "retained",
        [(r["id"], r["paragraph"], r["number"]) for r in rows][:25],
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use assertions")
    main(args())
