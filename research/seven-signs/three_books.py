"""Keep locations, not copied paragraphs, for independent review of the terminology."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
import re
import sys

from roster import HERE, c, corpus, location
from openings import save

PREFIX = r"(?:[وف]?(?:[بلك]?(?:ال)?|لل))"
TERMS = {
    "T": r"(?:تورا?|توري|تور[اي])(?:ة|ه|ت|ۃ)",
    "G": r"انجيل",
    "Q": r"(?:قر[ا]?ن|فرقان)",
    "2": r"اثن(?:ين|ان|تين|تان)|ثنت[اي]ن|اثنتين|دو|2",
    "3": r"ثلا?ث[هةت]?|سه|3",
    "4": r"اربع[هةت]?|چهار|چار|4",
    "5": r"خمس[هةت]?|پنج|5",
    "6": r"ست[هةت]?|شش|6",
    "12": r"اثن[يتا]*عشر[ةه]?|دوازده|12|اثنا|اثني|اثنتا|اثنتي",
    "M": r"محمد(?:ا|ون|ين|ات|ها|ان)?",
    "A": r"علي(?:ا|ون|ين|ات|ها|ان)?",
    "name": r"(?:اسم|اسما[ءئي]?|اسامي|نام)(?:ه|هم|ائهم|ءهم|كم|ه[ان]|هما|ي|ان|ها|نا)?",
    "rank": r"(?:مراتب|رتب[هة]|درج[هة]|درجات|مقامات)(?:ه|ها|هم)?",
    "letter": r"حر[و]?ف|احرف|حروفات",
    "they": r"منهم|منهن|منها|فيهم|فيهن|فيها|من|سموا|يسمي|سمي|نامند",
    "imam": r"ايم[هة]|ائم[هة]|امام(?:ان|ا|ين)?|اوصيا[ءئ]?|حجج",
    "star": r"خاتم|ختم|نجم|نجوم|ستاره|خماسي|مخمس",
    "inv": r"منك[وس]+[هة]?|مقلوب[هة]?|تنكيس|منكس[هة]?|وارون[هة]",
    "waw": r"واو(?:ا|ين|ي)?",
    "seal": r"سلم|عصي|انامل|طميس|ابتر|شقيق|سنام|عقيق|تميم[هة]|طلسم|خطوط|خاتم",
    "god": r"اعظم|عظيم|عظمي",
    "time": r"سرمد|دهر|زمان",
}
PATS = {k: re.compile(PREFIX + "(?:" + p + ")") for k, p in TERMS.items()}


@lru_cache(maxsize=160000)
def classify(w):
    return tuple(k for k, r in PATS.items() if r.fullmatch(w))


def within(index, a, b):
    return index[bisect_left(index, a) : bisect_right(index, b)]


def detail(k, at, tags, w, a, b):
    part = {key: within(row, a, b) for key, row in tags.items()}
    return dict(
        **location(k, at, a, b),
        terms=" ".join(
            str(i - a + 1) + "=" + w[i]
            for i in sorted(
                {
                    i
                    for key in part
                    for i in part[key]
                    if key not in ("they", "M", "A", "time")
                }
            )
        ),
    )


def triplets(tags):
    for i in tags["T"]:
        for j in within(tags["G"], i - 99, i + 99):
            for h in within(tags["Q"], max(i, j) - 99, min(i, j) + 99):
                yield i, j, h


def assignment(tags, triple, scheme):
    slots = [
        within(tags[str(n)], i - 99, i + 99)
        for n, i in zip(scheme, triple, strict=True)
    ]
    # All six positions together must fit 100 tokens. Retain the nearest joint fit.
    opts = []
    for row in product(*slots):
        if len(set(row)) < 3:
            continue
        span = max(row + triple) - min(row + triple) + 1
        if span > 100:
            continue
        gaps = tuple(abs(a - b) for a, b in zip(triple, row, strict=True))
        opts.append((max(gaps), sum(gaps), span, row))
    if not opts:
        return ""
    return " ".join(str(j - i) for i, j in zip(triple, min(opts)[3], strict=True))


def books(k, w, at, tags):
    for triple in triplets(tags):
        a, b = min(triple), max(triple)
        start = max(0, b - 99)
        end = min(len(w) - 1, a + 99)
        readings = {
            code: assignment(tags, triple, code) for code in ("345", "445", "625")
        }
        flags = {
            key: len(within(tags[key], start, end))
            for key in ("name", "rank", "letter", "M", "A")
        }
        yield dict(
            **location(k, at, a, b),
            order="".join(v for _, v in sorted(zip(triple, "TGQ"))),
            in_paragraph=int(at[a][0] == at[b][0]),
            **flags,
            **readings,
            markers=" ".join(
                str(j - a) + "=" + w[j]
                for j in sorted(
                    {i for n in "23456" for i in within(tags[n], start, end)}
                )
            ),
        )


def named(k, w, at, t):
    # Count a directly attached personal name, a short explicit naming expression
    # or the two related counts in the same small window. Ali is ambiguous.
    for n, m in (("3", "M"), ("4", "M"), ("4", "A"), ("3", "A")):
        for i in t[n]:
            for j in within(t[m], i - 13, i + 13):
                a, b = sorted((i, j))
                split = at[a][0] != at[b][0]
                if split and b - a > 6:
                    continue
                left, right = max(0, a - 14), b + 14
                num = bool(within(t["3" if n == "4" else "4"], left, right))
                topic = any(within(t[z], left, right) for z in ("imam", "12", "name"))
                name = bool(within(t["name"], a - 1, b + 1))
                from_them = bool(within(t["they"], a + 1, b - 1))
                # The unmarked preposition علي is far more common than the name.
                if not (
                    name
                    or (m == "M" and (b - a <= 3 or from_them or num or topic))
                    or (m == "A" and (topic or (from_them and num) or abs(i - j) == 1))
                ):
                    continue
                yield dict(
                    **location(k, at, a, b),
                    count=n,
                    person=m,
                    delta=j - i,
                    number=w[i],
                    term=w[j],
                    naming=int(name),
                    context=int(topic),
                    pronoun=int(from_them),
                    paired=int(num),
                )


def linked(k, w, at, t):
    # Search the contents of the verse, separately from number/name co-occurrences.
    for i in t["waw"]:
        nearby = within(t["inv"], i - 6, i + 6)
        for j in nearby:
            yield dict(
                kind="inverted_waw",
                **location(k, at, min(i, j), max(i, j)),
                terms=w[i] + " " + w[j],
            )
    for i in t["star"]:
        a = max(0, i - 49)
        b = min(len(w) - 1, i + 49)
        sign = [
            j for j in within(t["seal"], a, b) if j != i and w[j] not in ("سلم", "وسلم")
        ]
        if (
            len(sign) >= 2
            or (within(t["waw"], a, b) and (sign or within(t["inv"], a, b)))
            or (
                within(t["name"], a, b)
                and within(t["god"], a, b)
                and (sign or within(t["letter"], a, b))
            )
        ):
            yield dict(kind="seal", **detail(k, at, t, w, a, b))
    for i in t["3"]:
        if not within(t["rank"], i - 2, i + 2):
            continue
        if len(within(t["time"], i - 65, i + 65)) >= 3:
            yield dict(
                kind="time_ranks",
                **detail(k, at, t, w, max(0, i - 65), min(len(w) - 1, i + 65)),
            )


def main(base, school, out):
    out.mkdir(exist_ok=True, parents=True)
    tr = []
    nm = []
    sg = []
    total = Counter()
    for k, w, at in corpus(base, school):
        tags = defaultdict(list)
        for i, word in enumerate(w):
            for key in classify(word):
                tags[key].append(i)
        total[k[:2]] += len(w)
        tr.extend(books(k, w, at, tags))
        nm.extend(named(k, w, at, tags))
        sg.extend(linked(k, w, at, tags))
    for fname, data in [("scriptures", tr), ("counts", nm), ("references", sg)]:
        c.write(
            out / (fname + ".csv"),
            sorted(data, key=lambda r: (r["pin"], r["p"], r["start"])),
        )
    save(
        out / "screens.json",
        dict(
            tokens=total,
            three_books=len(tr),
            names=len(nm),
            signs=Counter(t["kind"] for t in sg),
            assignments={
                key: sum(bool(row[key]) for row in tr) for key in ("345", "445", "625")
            },
        ),
    )
    print("Title windows", len(tr), "count cues", len(nm), "other references", len(sg))
    return tr, nm, sg


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), HERE)
