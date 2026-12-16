"""Search for the four Qurʾānic elements and compare the thirteen ḥijābs."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, combinations, product
import json
from pathlib import Path
import re

from circle_text import conjunctions, joined, printlist, quran
from nine_frame import books
from positions import val
from stage import normalize

WIDTH = 180
TARGETS = ("BB00032", "BH02611")
REFS = ("3.27", "3.173", "8.40", "65.3")
ORDINALS = (
    "الاول للنبي",
    "الثاني لامير المؤمنين",
    "الثالث للحسن",
    "الرابع للحسين",
    "الخامس للسجاد",
    "السادس للباقر",
    "السابع للصادق",
    "الثامن للكاظم",
    "التاسع للرضا",
    "العاشر للجواد",
    "الحادي عشر للهادي",
    "الثاني عشر للعسكري",
    "الثالث عشر لصاحب الامر",
)
STOCK = re.compile(r"(?:ولا )?حول ولا قوة الا بالله العلي العظيم")


def digest(text):
    return sha256(text.encode()).hexdigest()


def tape(words):
    return "".join(words), list(accumulate(map(len, words), initial=0))


def occurrences(text, bounds, stops, key, initial):
    start = text.find(key)
    while start != -1:
        end = start + len(key)
        if end in stops:
            index = bisect_right(bounds, start) - 1
            prefix = text[bounds[index] : start]
            if prefix == "" or (not initial and prefix == "و"):
                yield (index, bisect_right(bounds, end) - 1, prefix == "و" or initial)
        start = text.find(key, start + 1)


def scan(words, patterns, at):
    text, bounds = tape(words)
    stops = set(bounds)
    found = {}
    for label, phrase in patterns.items():
        hits = set(occurrences(text, bounds, stops, phrase, False))
        hits.update(occurrences(text, bounds, stops, "و" + phrase, True))
        found[label] = sorted(hits)
    found["65.3"] = sorted(set(found.pop("65.3:شيء") + found.pop("65.3:شئ")))
    present = {key: value for key, value in found.items() if value}
    refs = [*REFS[:2], "3.173:no_allah", *REFS[2:]]
    named = {
        key: [[at(a), at(b - 1), waw] for a, b, waw in hits] for key, hits in present.items()
    }
    clusters = []
    for size in (2, 3, 4):
        for keys in combinations(refs, size):
            if "3.173" in keys and "3.173:no_allah" in keys:
                continue
            if not all(key in present for key in keys):
                continue
            for hits in product(*(present[key] for key in keys)):
                left, right = min(h[0] for h in hits), max(h[1] for h in hits)
                if right - left <= WIDTH:
                    clusters.append(
                        [
                            keys,
                            [[at(a), at(b - 1)] for a, b, _ in hits],
                            right - left,
                            list(hits) == sorted(hits),
                        ]
                    )
    gaps = []
    for formula in ("3.173", "3.173:no_allah"):
        for (_, end, _), (start, _, waw) in product(found[formula], found["8.40"]):
            if 0 <= start - end <= WIDTH:
                gap = words[end:start]
                gaps.append(
                    [
                        formula,
                        at(end - 1),
                        at(start),
                        len(gap),
                        waw,
                        gap if len(gap) <= 3 else digest(" ".join(gap)),
                    ]
                )
    return named, clusters, gaps


def sections(folder):
    (path,) = Path(folder).glob("0905*")
    lines = path.read_text().splitlines()
    words, origins = [], []
    metadata = r"(?:PageV\d+P\d+|\bms\d+\b)"
    for number, line in enumerate(lines[4189:4324], 4190):
        clean = conjunctions(normalize(re.sub(metadata, "", line)))
        for offset, word in enumerate(clean.split(), 1):
            words.append(word)
            origins.append((number, offset))
    text = " ".join(words)
    boundaries = []
    for ordinal in (*ORDINALS, "واما العوذ"):
        match = re.search(r"(?<!\S)" + ordinal + r"(?!\S)", text)
        assert match, ordinal
        boundaries.append(text.count(" ", 0, match.start()))
    assert boundaries == sorted(set(boundaries))
    for number, (start, end) in enumerate(zip(boundaries, boundaries[1:]), 1):
        yield number, words[start:end], origins[start:end]


def overlaps(source, target_words, target_at, scripture, origins):
    """Extend every shared four-word seed to a maximal exact word run."""
    index = defaultdict(list)
    for j in range(len(target_words) - 3):
        index[tuple(target_words[j : j + 4])].append(j)
    rows = []
    for i in range(len(source) - 3):
        for j in index.get(tuple(source[i : i + 4]), ()):
            if i and j and source[i - 1] == target_words[j - 1]:
                continue
            size = 4
            while (
                i + size < len(source)
                and j + size < len(target_words)
                and source[i + size] == target_words[j + size]
            ):
                size += 1
            phrase = source[i : i + size]
            covered = set()
            for pos in range(size - 3):
                if "".join(phrase[pos : pos + 4]) in scripture:
                    covered.update(range(pos, pos + 4))
            outside = max(
                (
                    len(m.group())
                    for m in re.finditer(
                        r"0+", "".join("1" if pos in covered else "0" for pos in range(size))
                    )
                ),
                default=0,
            )
            rows.append(
                [
                    origins[i],
                    origins[i + size - 1],
                    target_at(j),
                    target_at(j + size - 1),
                    size,
                    outside,
                    digest(" ".join(phrase)),
                    " ".join(phrase[:3]),
                    bool(STOCK.fullmatch(" ".join(phrase))),
                ]
            )
    return rows


def run(simple, cache, extra, folder):
    q = quran(simple, "simple")
    phrases = {
        "3.27": "ترزق من تشاء بغير حساب",
        "3.173": "حسبنا الله ونعم الوكيل",
        "3.173:no_allah": "حسبنا ونعم الوكيل",
        "8.40": "نعم المولى ونعم النصير",
        "65.3:شيء": "قد جعل الله لكل شيء قدرا",
        "65.3:شئ": "قد جعل الله لكل شئ قدرا",
    }
    patterns = {key: joined(normalize(value)) for key, value in phrases.items()}
    patterns.update({f"choice:{i:02}": joined(value) for i, value in printlist(cache).items()})
    patterns["3.27:whole"] = "".join(q["3.27"])
    patterns["3.173:no_allah_with_huwa"] = joined(normalize("وهو حسبنا ونعم الوكيل"))
    readings = {}
    for (allah_tag, allah), (join_tag, connective) in product(
        (("no_allah", ""), ("allah", " الله")),
        (("bare", " "), ("waw", " و"), ("huwa", " وهو ")),
    ):
        phrase = f"حسبنا{allah} ونعم الوكيل{connective}نعم المولى ونعم النصير"
        normalized = joined(normalize(phrase))
        key = f"formula:{allah_tag}:{join_tag}"
        patterns[key] = normalized
        readings[key] = {"letters": len(normalized), "value": val(normalized)}
    scriptural = set()
    stream = conjunctions(" ".join(" ".join(w) for w in q.values())).split()
    for length in (4, 5, 6, 7, 8):
        scriptural.update(
            "".join(stream[i : i + length]) for i in range(len(stream) - length + 1)
        )
    results = {}
    targets = {}
    denominators = defaultdict(Counter)
    for book, words, at in books((cache, extra, folder)):
        denominators[book[:2]].update(works=1, words=len(words))
        found, clusters, gaps = scan(words, patterns, at)
        if found:
            results[book] = {"hits": found, "clusters": clusters, "formula_gaps": gaps}
        if book in TARGETS:
            coords = [at(i) for i in range(len(words))]
            targets[book] = words, coords.__getitem__
    witnesses = {}
    for number, words, origins in sections(folder):
        found, clusters, gaps = scan(words, patterns, origins.__getitem__)
        witnesses[number] = {
            "range": [origins[0], origins[-1]],
            "words": len(words),
            "sha256": digest(" ".join(words)),
            "hits": found,
            "clusters": clusters,
            "formula_gaps": gaps,
            "overlap": {
                key: overlaps(words, *targets[key], scriptural, origins) for key in TARGETS
            },
        }
    return {
        "window_words": WIDTH,
        "patterns": patterns,
        "formula_values": readings,
        "denominators": denominators,
        "works": results,
        "hijabs": witnesses,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("simple", "cache", "extra", "folder", "output"):
        parser.add_argument(name)
    args = parser.parse_args()
    result = run(args.simple, args.cache, args.extra, args.folder)
    Path(args.output).write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
