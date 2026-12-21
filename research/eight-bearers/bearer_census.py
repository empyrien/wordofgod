"""Index throne bearers and graphic patterns in the pinned Arabic and Persian texts."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import groupby, product
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "land-and-lord"))
from turns import location, q_records  # noqa: E402
from passages import normalized, raw_rows, value  # noqa: E402

OUTPUTS = ("inventory.json", "references.jsonl")
PREFIX = r"[وف]?(?:[بلك]?(?:ال)?|لل)"
TERMS = {
    "eight": r"ثماني?[هة]?|ثمني[هة]|هشت|8",
    "four": r"اربع[هة]?|اربعت[اي]ن|چار|چهار|4",
    "three": r"ثلا?ث[هة]?|سه|3",
    "throne": r"عرش(?:ه(?:م|ا)?|ك|ي|نا)?|تخت(?:ش|شان)?",
    "letters": r"(?:حرف|احرف|حروف)(?:ا|ي|ه|ها|كم|نا)?",
    "carry": r"(?:[يتن]حمل|احمل|حمل|حامل|حم?ل[هة]|حامل[هة]|حاملون|حاملين|حمل(?:ته|تها|هم|هن|ه|ها)|يحمل(?:ون|ن|ه|ها)|حاملان|بردارنده|برمي?دارد|برداشت)",
    "geometry": r"هي[ئةه]+[هةت]?|(?:تثليث|مثلث|تربيع|مربع|اضلاع|ضلع|اركان|ركن|هيكل)(?:ا|ه|ها)?",
    "seal": r"(?:ختم|خاتم|خاتمه|ختمه|اختام|مهر|خات[ي]?م)(?:ا|ي|ها)?",
    "promise": r"(?:مي[ع]?اد|مواعد|موعد|موعود|موقت|موقوت)(?:ا|ي|ه|ها)?",
    "upright": r"(?:استقام|استقام[هةت]|استقامت|استقمن|استقيم|استقيموا|استقاموا|[يتن]ستقيم|مستقيم)(?:ا|ات|ه|هة|[هة]|ين|ون|ي|وا|ك|كم|نا)?",
    "upright_plural": r"مستقيمات(?:ها|ه|نا|كم)?",
    "ascenders": r"(?:الفات|الف|الفين|الفان|لامات|لام|لامين|لامان|قائم[هة]|قوائم)(?:ا|ي|ها)?",
    "earlier": r"(?:اول|اولي|اولين|اولون|سابقين|سابقون|متقدمين)",
    "later": r"(?:اخر|اخري|اخرين|اخرون|لاحقين|لاحقون|متاخرين)",
    "Noah": r"نوحا?",
    "Abraham": r"ابراهيم",
    "Moses": r"موسي|موسا",
    "Jesus": r"عيسي|عيسا|مسيح",
    "Muhammad": r"محمد[اي]?",
    "Ali": r"علي[اي]?",
    "Hasan": r"حسن[اي]?",
    "Husayn": r"حسين[اي]?",
}
CUES = {key: re.compile(PREFIX + "(?:" + term + ")$") for key, term in TERMS.items()}
PEOPLE = ("Noah", "Abraham", "Moses", "Jesus", "Muhammad", "Ali", "Hasan", "Husayn")
SINGLE = ("انه", "انا")
DOUBLE = ("انه", "انه", "انا")
LIBRARY = ("انه", "انه", "انا", "بالمستقيمات", "اقضي")
PI_READING = (*LIBRARY[:4], "اقصي")
VARIANTS = {
    "mas_four": ("و هو", "انه انا بالمستغاث اقضى", "اذا"),
    "reference_library": ("وهو", "انه انه انا بالمستقيمات اقضى", "اذا"),
    "short_uprights_hypothetical": ("وهو", "انه انا بالمستقيمات اقضى", "اذا"),
    "long_help_hypothetical": ("وهو", "انه انه انا بالمستغاث اقضى", "اذا"),
    "pi": ("و هو", "انه انه انا بالمستقیمات اقصی", "اذاً"),
}
NUMBER_WORD = re.compile(
    PREFIX
    + r"(?:واحد|احد|اثن[تاي]+|ثلا?ث[هة]?|اربع[هة]?|خمس[هة]?|ست[هة]?|سبع[هة]?|ثماني?[هة]?|تسع[هة]?|عشر[هة]?|مائ[هة]?|الف|ي[ك]|دو|سه|چهار|پنج|شش|هفت|هشت|نه|ده)$"
)
SENTENCE_BREAK = re.compile(r"[.!؟?]+(?=\s|$)")
SPLIT_TERMS = {
    "eight": {("ثمان", "ية"), ("ثمان", "يه"), ("ثماني", "ة"), ("ثماني", "ه")},
    "four": {("چه", "ار"), ("اربع", "ة"), ("اربع", "ه")},
    "carry": {("بر", "دارد"), ("بر", "مي", "دارد"), ("بر", "دارنده")},
}
COMPOUND_NAMES = re.compile(r"[وف]?[بلك]?(?:بهاءالله|بهالله|بهاالله)")
NAME_HEAD = re.compile(r"[وف]?[بلك]?(?:بهاء|بها)")
FOCAL = {
    ("BH00335", 10),
    ("BH00335", 11),
    ("SK062", 55),
    ("SK078", 41),
    ("QU069", 17),
    ("SK074", 20),
    ("SA005", 176),
}
FILTERS = (
    "all",
    "seven_alifs",
    "four_then_three",
    "one_lam_final_two",
    "fourth_starts_bil",
    "opening_repeats",
)
LENGTHS = tuple(map(len, LIBRARY))


@lru_cache(maxsize=150000)
def tags(word):
    points = {k for k, regex in CUES.items() if regex.fullmatch(word)}
    if COMPOUND_NAMES.fullmatch(word):
        points.add("divine_name")
    return points


def indexes(words):
    found = defaultdict(list)
    for i, word in enumerate(words):
        for key in tags(word):
            found[key].append((i, i))
        if NAME_HEAD.fullmatch(word) and words[i + 1 : i + 2] == ("الله",):
            found["divine_name"].append((i, i + 1))
        for key, forms in SPLIT_TERMS.items():
            for phrase in forms:
                if words[i : i + len(phrase)] == phrase:
                    found[key].append((i, i + len(phrase) - 1))
    return found


def intersect(hits, lo, hi):
    start = bisect_left(hits, (lo, -1))
    end = bisect_right(hits, (hi, float("inf")))
    return [(a, b) for a, b in hits[start:end] if b <= hi]


def source_rows(base, school, qfile):
    yield from source_texts(raw_rows(base, school))
    for pin, words, coords in q_records(qfile):
        yield pin, tuple(words), coords, [None] * len(coords)


def source_texts(texts):
    for pin, paragraphs in texts:
        words, coords, sentences = [], [], []
        for p, raw in paragraphs:
            group = normalized(raw).split()
            chunks = SENTENCE_BREAK.split(raw)
            parts = [normalized(t).split() for t in chunks] if len(chunks) > 1 else []
            if len(parts) > 1 and group == [w for part in parts for w in part]:
                end = len(words)
                for part in parts:
                    end += len(part)
                    sentences.extend([end] * len(part))
            else:
                sentences.extend([None] * len(group))
            coords.extend((p, i + 1) for i in range(len(group)))
            words.extend(group)
        yield pin, tuple(words), coords, sentences


def ref(pin, words, coords, key, a, b, **detail):
    lo = max(0, a - 10)
    hi = min(len(words), b + 11)
    return dict(
        **location(pin, coords, a, b),
        query=key,
        match=" ".join(words[a : b + 1]),
        context=" ".join(words[lo:hi]),
        **detail,
    )


def cue_context(words, found, lo, hi):
    picks = ("divine_name", *PEOPLE, "seal", "earlier", "later", "geometry")
    return {
        key: [
            [a - lo + 1, " ".join(words[a : b + 1])]
            for a, b in intersect(found[key], lo, hi)
        ]
        for key in picks
        if intersect(found[key], lo, hi)
    }


def bearer_refs(pin, words, coords, found):
    for left, right, width in (
        ("eight", "throne", 24),
        ("eight", "letters", 8),
        ("carry", "throne", 12),
        ("four", "four", 24),
    ):
        for a, b in found[left]:
            for c, d in intersect(found[right], max(0, b - width + 1), a + width - 1):
                if left == right and c <= a:
                    continue
                lo, hi = min(a, c), max(b, d)
                if hi - lo + 1 > width:
                    continue
                context_at = max(0, lo - 24)
                yield ref(
                    pin,
                    words,
                    coords,
                    f"{left}_{right}",
                    lo,
                    hi,
                    terms=[" ".join(words[a : b + 1]), " ".join(words[c : d + 1])],
                    inside=coords[lo][0] == coords[hi][0],
                    positions=[list(coords[a]), list(coords[c])],
                    cue_from=list(coords[context_at]),
                    cues=cue_context(
                        words, found, context_at, min(len(words) - 1, hi + 24)
                    ),
                )


def graphic_signature(words):
    return {
        "alifs": [w.count("ا") for w in words],
        "lams": [w.count("ل") for w in words],
        "ta": [w.count("ط") for w in words],
        "za": [w.count("ظ") for w in words],
        "kaf": [w.count("ك") for w in words],
        "values": [value(w) for w in words],
        "total": value("".join(words)),
    }


def five_levels(window, alifs):
    yield FILTERS[0]
    if sum(alifs) != 7:
        return
    yield FILTERS[1]
    if sum(alifs[:3]) != 4:
        return
    yield FILTERS[2]
    lams = [w.count("ل") for w in window]
    if sum(lams[3:]) != 1:
        return
    yield FILTERS[3]
    if not window[3].startswith("بال"):
        return
    yield FILTERS[4]
    if window[0] == window[1]:
        yield FILTERS[5]


def scan_graphics(pin, words, coords, total, rows):
    for p, points in groupby(range(len(coords)), lambda i: coords[i][0]):
        points = list(points)
        lo, hi = points[0], points[-1] + 1
        group = words[lo:hi]
        alifs = tuple(w.count("ا") for w in group)
        sizes = tuple(map(len, group))
        total["paragraphs"] += 1
        for offset in range(len(group) - 4):
            window = group[offset : offset + 5]
            conditioned = sizes[offset : offset + 5] == LENGTHS
            article = window[3].startswith("بال")
            for level in five_levels(window, alifs[offset : offset + 5]):
                total["five." + level] += 1
                if level == FILTERS[-1] and "ل" not in "".join(window[:3]):
                    total["five.final_no_lam_first_three"] += 1
                if conditioned:
                    total["lengths." + level] += 1
                if article:
                    total["article." + level] += 1
                if conditioned and article:
                    total["lengths_article." + level] += 1
                if level == FILTERS[-1]:
                    rows.append(
                        ref(
                            pin,
                            words,
                            coords,
                            "five_final",
                            lo + offset,
                            lo + offset + 4,
                            graphic=graphic_signature(window),
                        )
                    )
        for offset, word in enumerate(group):
            if word == "وهو":
                anchor, start = "fused", offset + 1
            elif word == "و" and group[offset + 1 : offset + 2] == ("هو",):
                anchor, start = "spaced", offset + 2
            else:
                continue
            for size in (4, 5):
                end = start + size
                if end > len(group):
                    continue
                window = group[start:end]
                n = sum(alifs[start:end])
                lams = sum(w.count("ل") for w in window)
                repeat = window[: len(DOUBLE if size == 5 else SINGLE)] == (
                    DOUBLE if size == 5 else SINGLE
                )
                total[f"anchor_{anchor}.{size}.all"] += 1
                total[f"anchor_{anchor}.{size}.alifs_{n}"] += 1
                total[f"anchor_{anchor}.{size}.alifs_{n}_lams_{lams}"] += 1
                if repeat:
                    total[f"anchor_{anchor}.{size}.pronoun"] += 1
                if repeat or n == 7:
                    rows.append(
                        ref(
                            pin,
                            words,
                            coords,
                            f"anchor_{anchor}_{size}",
                            lo + start,
                            lo + end - 1,
                            graphic=graphic_signature(window),
                            pronoun=repeat,
                        )
                    )
        if (pin, p) in FOCAL:
            rows.append(ref(pin, words, coords, "focal", lo, hi - 1))


def pronoun_refs(pin, words, coords, sentences, found):
    for i, word in enumerate(words):
        if word != "انه":
            continue
        if words[i : i + 3] == DOUBLE and coords[i][0] == coords[i + 2][0]:
            kind, end = "doubled_pronoun", i + 2
        elif words[i : i + 2] == SINGLE and coords[i][0] == coords[i + 1][0]:
            kind, end = "single_pronoun", i + 1
        else:
            continue
        nested = (
            kind == "single_pronoun"
            and words[i - 1 : i + 2] == DOUBLE
            and coords[i - 1][0] == coords[i][0]
        )
        detail = {}
        for key in ("three", "four", "eight", "geometry", "promise", "upright"):
            after = intersect(found[key], end + 1, end + 100)
            before = (
                intersect(found[key], max(0, i - 100), i - 1)
                if key in ("promise", "upright")
                else []
            )
            if hits := before + after:
                detail[key] = [
                    [
                        a - end,
                        " ".join(words[a : b + 1]),
                        list(coords[a]),
                        b < sentences[end]
                        if sentences[end] is not None and a > end
                        else None,
                    ]
                    for a, b in hits
                ]
        yield ref(pin, words, coords, kind, i, end, nested=nested, diagnostics=detail)


def upright_refs(pin, words, coords, found):
    for a, b in found["upright"]:
        near = {
            key: [a0 - a for a0, _ in intersect(found[key], max(0, a - 12), b + 12)]
            for key in (
                "ascenders",
                "geometry",
                "letters",
                "three",
                "four",
                "eight",
                "promise",
            )
        }
        plural = (a, b) in found["upright_plural"]
        if plural or any(near.values()):
            yield ref(
                pin,
                words,
                coords,
                "upright",
                a,
                b,
                plural=plural,
                cues={key: hits for key, hits in near.items() if hits},
            )


def boundary_readings():
    results = {}
    for label, (left, raw, right) in VARIANTS.items():
        group = tuple(normalized(raw).split())
        before = normalized(left).split()[-1]
        after = normalized(right)
        adjustments = {
            "include_left": (before, *group),
            "include_right": (*group, after),
        }
        adjustments.update(
            {
                f"omit_word_{i + 1}": (*group[:i], *group[i + 1 :])
                for i in range(len(group))
            }
        )
        results[label] = dict(
            transcription=raw,
            left=left,
            right=right,
            last_written_character=raw[-1],
            normalized_last_character=group[-1][-1],
            article_forms={
                form: dict(word=form + group[-2][3:], value=value(form + group[-2][3:]))
                for form in ("", "ب", "ال", "بال")
            },
            **graphic_signature(group),
            one_word_changes={
                key: dict(words=" ".join(words), **graphic_signature(words))
                for key, words in adjustments.items()
            },
        )
    return results


def preferred(rows):
    return sorted(
        rows, key=lambda r: (r["pin"], r["p"], r["start"], r["query"], r["width"])
    )


def write_json(path, data):
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def run(base, school, qfile, output):
    output.mkdir(exist_ok=True, parents=True)
    panels = defaultdict(Counter)
    rows = []
    pi_nearby = None
    focal_numbers = []
    for pin, words, coords, sentences in source_rows(base, school, qfile):
        panel = pin[:2]
        total = panels[panel]
        total["documents"] += 1
        total["tokens"] += len(words)
        found = indexes(words)
        for key in ("upright", "upright_plural", "divine_name"):
            total["lexical." + key] += len(found[key])
        rows.extend(bearer_refs(pin, words, coords, found))
        rows.extend(pronoun_refs(pin, words, coords, sentences, found))
        rows.extend(upright_refs(pin, words, coords, found))
        scan_graphics(pin, words, coords, total, rows)
        if pin == "BH00335":
            for j, token in enumerate(words):
                if 9 <= coords[j][0] <= 12 and (
                    token.isdecimal() or NUMBER_WORD.fullmatch(token)
                ):
                    focal_numbers.append(
                        ref(
                            pin,
                            words,
                            coords,
                            "written_number",
                            j,
                            j,
                            digit=token.isdecimal(),
                        )
                    )
            i = next(
                i
                for i in range(len(words))
                if coords[i][0] == 10 and words[i : i + 5] == PI_READING
            )
            pi_nearby = [
                dict(
                    left_delta=left,
                    right_delta=right,
                    words=" ".join(words[i + left : i + 5 + right]),
                    **graphic_signature(words[i + left : i + 5 + right]),
                )
                for left, right in product((-1, 0, 1), repeat=2)
            ]
    for row in rows:
        panels[row["pin"][:2]]["references." + row["query"]] += 1
    with (output / "references.jsonl").open("w", encoding="utf-8") as file:
        for row in preferred(rows):
            print(json.dumps(row, ensure_ascii=False, separators=(",", ":")), file=file)
    write_json(
        output / "inventory.json",
        dict(
            panels=panels,
            pi_boundaries=pi_nearby,
            witness_readings=boundary_readings(),
            focal_numbers=focal_numbers,
            name_spellings={
                name: len(name.replace(" ", ""))
                for name in ("بهاء الله", "بها الله", "بهاءالله", "بهالله")
            },
        ),
    )


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pi", type=Path, required=True)
    parser.add_argument("--school", type=Path, required=True)
    parser.add_argument("--quran", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=HERE)
    return parser.parse_args()


if __name__ == "__main__":
    args = arguments()
    run(args.pi, args.school, args.quran, args.output)
