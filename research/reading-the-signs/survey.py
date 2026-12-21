"""Project Arabic and Persian figure vocabulary before checking two formulas."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import re
import sys

from orthography import HERE, csv_write

sys.path.insert(0, str(HERE.parent / "third-word"))
sys.path.insert(0, str(HERE.parent / "all-records"))
from passages import normalized, raw_rows  # noqa: E402
from inclusion import readings  # noqa: E402

PREFIX = r"[وف]?(?:[بلك]?(?:ال)?|لل)"
BLIND = r"(?:طميس[هة]?|مطموس[هة]?|اعمي|ابتر)"
INVERTED = r"(?:منك[وس]+[هة]?|مقلوب[هة]?|تنكيس|وارون[هة]?|سرنگون)"
HA = r"ها[ءا]"
WAW = r"واو(?:ا|ين|ي)?"
SHAPE = r"(?:شكل|صور[هة]|رسم|نقش|هيئ[هة]|هيات)"
NAME = r"(?:اسم|اسمي|اسمه|نام) (?:ال)?(?:اعظم|اكبر)"
THREE = r"(?:ثلا?ث[هةت]?|سه|3)"
FOUR = r"(?:اربع[هةت]?|چهار|چار|4)"
FIVE = r"(?:خمس[هةت]?|پنج|5)"
SEVEN = r"(?:سبع[هةت]?|هفت|7)"
TWELVE = r"(?:اثن(?:ا|ي|تا|تي) *عشر[هة]?|دوازده|12)"
FOURTEEN = r"(?:اربع[هةت]? *عشر[هة]?|چهارده|14)"
LETTERS = r"(?:حرف(?:ا|ي)?|حروف|احرف|حروفات)"
WORDS = r"(?:كلم(?:[هةت]|ات)|الالفاظ|الفاظ|واژ[هة]|واژهها)"
DIVISIONS = (
    r"(?:قسم|اقسام|جزء|اجزا[ء]?|جزو|قسمت|قطع[هةت]|قطعات|فصل|فصول|تقسيم|بخش|جزئی|قطعهها)"
)
JOIN = r"(?:اتصال|انفصال|يتصل|تتصل|ينفصل|منفصل[هة]?|متصل[هة]?|الوصل|الفصل|القطع|وصل|فصل|چسبيدن|پيوسته|گسسته)"
NUM_LETTERS = {
    "letters_3": THREE,
    "letters_7": SEVEN,
    "letters_12": TWELVE,
    "letters_14": FOURTEEN,
}


def word(fragment):
    return r"(?<!\S)(?:" + PREFIX + r")(?:" + fragment + r")(?!\S)"


def ordered(first, second, intervening):
    return word(first) + rf"(?: \S+){{0,{intervening}}} " + word(second)


def either(first, second, intervening):
    return (
        "(?:"
        + ordered(first, second, intervening)
        + "|"
        + ordered(second, first, intervening)
        + ")"
    )


FEATURE_PATTERNS = {
    "blind_mim": either(r"ميم(?:ا|ي)?", BLIND, 2),
    "uprights": either(THREE, r"(?:عص[يا]|اعص[يا]|الفات|خطوط|الف(?:ا)?)", 2),
    "ladder": r"(?<!\S)(?:ثم سلم|وسلم ثم|" + PREFIX + r"(?:نردبان|سلم ذو درج))(?!\S)",
    "fingers": either(FOUR, r"(?:انامل|اصابع|انگشت(?:ان|ها)?)", 3),
    "split_ha": either(HA, r"(?:شقيق[هة]?|مشقوق[هة]?|مشق[هة]?)", 2),
    "inverted_waw": either(WAW, INVERTED, 5),
    "seal_star": either(r"(?:خاتم|نجم|ستار[هة])", r"(?:خماسي[هة]?|مخمس|پنج پر)", 3),
    "drawn_name": either(SHAPE, NAME, 6),
}
FEATURES = {key: re.compile(value) for key, value in FEATURE_PATTERNS.items()}
SINGLE = {"blind_mim", "fingers", "split_ha", "inverted_waw", "seal_star", "drawn_name"}
DIAGNOSTICS = {
    "ha_before_waw": ordered(HA, WAW, 5),
    "waw_before_ha": ordered(WAW, HA, 5),
    "seven_divisions": either(SEVEN, DIVISIONS, 3),
    "literal_seven": r"(?<!\S)لا ا له ا لا ا لله(?!\S)",
    **{tag: either(numeral, LETTERS, 3) for tag, numeral in NUM_LETTERS.items()},
    "words_4": either(FOUR, WORDS, 3),
    "words_5": either(FIVE, WORDS, 3),
    "lam_alif": ordered(r"لام", r"الف", 0),
    "join_letters": either(JOIN, LETTERS, 4),
}
DIAGNOSTICS = {key: re.compile(value) for key, value in DIAGNOSTICS.items()}
# A prefixed conjunction is permitted at the opening token only.
FORMULAS = {
    "four": re.compile(r"(?<!\S)[وف]?لا اله الا الله(?!\S)"),
    "five": re.compile(r"(?<!\S)[وف]?الله لا اله الا هو(?!\S)"),
}
PANELS = ("SA", "SK", "AB", "BB", "BB-extra", "BH", "BH-extra")
SCOPE = ("same", "adjacent", "within_100", "within_300")


def corpus(base, school):
    seen = set()
    for pin, rows in raw_rows(base, school):
        assert pin not in seen
        seen.add(pin)
        yield pin[:2], pin, rows
    for pin, _, rows in readings(base, sample="omitted"):
        assert pin not in seen
        seen.add(pin)
        yield pin[:2] + "-extra", pin, rows


def document(rows):
    parts = []
    positions = []
    starts = []
    offset = 0
    for paragraph, raw in rows:
        for number, token in enumerate(normalized(raw).split(), 1):
            parts.append(token)
            positions.append((paragraph, number))
            starts.append(offset)
            offset += len(token) + 1
    return parts, positions, starts


def hits(patterns, text, starts, positions):
    for kind, regex in patterns.items():
        for match in regex.finditer(text):
            a = bisect_left(starts, match.start())
            b = bisect_left(starts, match.end()) - 1
            if positions[b][0] - positions[a][0] <= 1:
                yield a, b, kind


def selected(features, positions):
    for start, end, kind in features:
        if kind in SINGLE:
            yield start, end, "single", kind, start, end, None, None
    for (a, b, first), (c, d, second) in combinations(features, 2):
        if c - a >= 30:
            continue
        end = max(b, d)
        if (
            b < c
            and first != second
            and end - a < 30
            and positions[end][0] - positions[a][0] <= 1
        ):
            yield a, end, "pair", first + "+" + second, a, b, c, d


def locate(positions, a, b):
    return dict(
        p=positions[a][0],
        word=positions[a][1],
        end_p=positions[b][0],
        end_word=positions[b][1],
    )


def locator(positions, a, b):
    if a is None:
        return ""
    return ".".join(map(str, positions[a])) + "-" + ".".join(map(str, positions[b]))


def scopes(positions, a, b, c, d):
    left, right = min(a, c), max(b, d)
    difference = positions[right][0] - positions[left][0]
    if difference == 0:
        yield "same"
    elif difference == 1:
        yield "adjacent"
    if right - left < 100:
        yield "within_100"
    if right - left < 300:
        yield "within_300"


def links(group, pin, positions, cues, formulas, count):
    matched = defaultdict(set)
    for a, b, level, kind, c, d, e, f in sorted(cues):
        count[level] += 1
        row = dict(
            panel=group,
            pin=pin,
            **locate(positions, a, b),
            level=level,
            cue=kind,
            feature_1=locator(positions, c, d),
            feature_2=locator(positions, e, f),
        )
        for start, end, label in formulas:
            for scope in scopes(positions, a, b, start, end):
                row.setdefault(f"{label}_{scope}", []).append(
                    locator(positions, start, end)
                )
                matched[start, end, label].add((level, scope))
        for label in FORMULAS:
            for scope in SCOPE:
                key = f"{label}_{scope}"
                row[key] = " ".join(row.get(key, ()))
                if row[key]:
                    count[f"{level}_{key}"] += 1
        yield row
    for start, end, label in formulas:
        count[label] += 1
        if positions[start][0] == positions[end][0]:
            count[f"{label}_inside"] += 1
        scopes_seen = matched[start, end, label]
        for level in ("single", "pair"):
            for scope in SCOPE:
                count[f"{label}_{level}_{scope}"] += (level, scope) in scopes_seen
        for scope in SCOPE:
            count[f"{label}_any_{scope}"] += any(
                (level, scope) in scopes_seen for level in ("single", "pair")
            )


def main(base, school, out):
    out.mkdir(parents=True, exist_ok=True)
    inventories = {panel: Counter() for panel in PANELS}
    cue_rows, diagnostic_rows, formula_rows = [], [], []
    for group, pin, rows in corpus(base, school):
        count = inventories[group]
        parts, positions, starts = document(rows)
        text = " ".join(parts)
        count.update(
            files=1, paragraphs=len(set(p for p, _ in positions)), tokens=len(parts)
        )
        # Identify graphic vocabulary independently of the known wording.
        features = sorted(hits(FEATURES, text, starts, positions))
        count.update(kind for _, _, kind in features)
        cues = list(selected(features, positions))
        diagnostics = sorted(hits(DIAGNOSTICS, text, starts, positions))
        count.update(kind for _, _, kind in diagnostics)
        formulas = sorted(hits(FORMULAS, text, starts, positions))
        for a, b, kind in formulas:
            formula_rows.append(
                dict(
                    panel=group,
                    pin=pin,
                    **locate(positions, a, b),
                    formula=kind,
                    first=parts[a],
                    negation=parts[b - 3],
                )
            )
        cue_rows.extend(links(group, pin, positions, cues, formulas, count))
        diagnostic_rows.extend(
            links(
                group,
                pin,
                positions,
                (
                    (a, b, "diagnostic", tag, a, b, None, None)
                    for a, b, tag in diagnostics
                ),
                formulas,
                Counter(),
            )
        )
    fields = [
        "files",
        "paragraphs",
        "tokens",
        *FEATURES,
        "single",
        "pair",
        *DIAGNOSTICS,
    ]
    for label in FORMULAS:
        fields.extend((label, f"{label}_inside", f"{label}_outside_300"))
        for scope in SCOPE:
            fields.extend(
                f"{label}_{level}_{scope}" for level in ("pair", "single", "any")
            )
            fields.extend(f"{level}_{label}_{scope}" for level in ("pair", "single"))
        for count in inventories.values():
            count[f"{label}_outside_300"] = (
                count[label] - count[f"{label}_any_within_300"]
            )
    totals = [
        dict(panel=panel, **{f: count[f] for f in fields})
        for panel, count in inventories.items()
    ]
    for name, records in (
        ("cues", cue_rows),
        ("diagnostics", diagnostic_rows),
        ("formulas", formula_rows),
        ("survey", totals),
    ):
        csv_write(out / (name + ".csv"), records)
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("school", type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    main(args.inventory, args.school, args.out)
