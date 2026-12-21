"""Screen pinned PI originals for alphabet sequences, number cues, and the mnemonic."""

import argparse
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import lru_cache
import json
from pathlib import Path
import re
import unicodedata

from number_words import all_original

ABJAD = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
HIJA = "ابتثجحخدذرزسشصضطظعغفقكلمنوهي"
VALUES = [*range(1, 10), *range(10, 100, 10), *range(100, 1000, 100), 1000]
WEIGHTS = dict(zip(ABJAD, VALUES))
DISCONNECTED = "المصركهيعطسحقن"
NAME_FORMS = ("المتكبر", "وحيد", "وحيدا", "وحید", "وحیدا")
FOLD = str.maketrans("أإآٱکیىة", "ااااكييه")
RAW_TOKEN = re.compile(r"[^\s,،.؛:;|/\\·•!?؟\[\](){}/]+")
NUMBERS = {
    "28": r"\w?(?:ال)?(?:ثامن[هة]?|ثمان(?:ي[هة]?|[هة])?)(?:\s*و)?\s*(?:ال)?عشر[يو]ن",
    "29": r"\w?(?:ال)?(?:تاسع[هة]?|تسع[هة]?)(?:\s*و)?\s*(?:ال)?عشر[يو]ن",
}
PERSIAN = {"28": "هشت", "29": "نه"}
CUES = {
    "letters": r"(?:[وفبلك]?(?:ال)?(?:حرف|حروف|احرف|احراف)(?:ها|هن)?|الفبا(?:ي)?|ابجد|هجائي[هة])",
    "stations": r"(?:[وفبلك]?(?:ال)?(?:منزل[هة]?|منازل|منزلا|منزلي|منزلگاه|منازلها))",
    "lunar": r"(?:[وفبلك]?(?:ال)?(?:قمر(?:ي[هة]?|ها)?|ماه|نجوم|فلك)[ي]?)",
    "verses": r"(?:[وفبلك]?(?:ال)?(?:اي[هة]|ايات|ايا[هة]|سور|سور[هة]|فصل|فصول|باب|ابواب|واحدا))",
    "names": r"(?:[وفبلك]?(?:ال)?(?:اسم|اسماء|نام)(?:ها|ه|هم)?)",
}
SHORT = r"[\s\u200c\u200d]*"
SEPS = r"[\s,،.؛:;|/\\·•\-ـ]*"
DECIMAL = {ord(c): str(unicodedata.decimal(c)) for c in "٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹"}
ALIF_LAM = re.compile(
    r"(?<!\w)(?:ال)?(?:الف\s*(?:و\s*)?(?:ال)?لام|لام\s*(?:و\s*)?(?:ال)?الف)(?!\w)"
)
EXTRA = {"lam-alif": "لا", "hamza": "ء"}
LETTER_NAMES = (
    "الف",
    "با باء",
    "تا تاء",
    "ثا ثاء",
    "جيم",
    "حا حاء",
    "خا خاء",
    "دال",
    "ذال",
    "را راء",
    "زاي زا زاء زي زين",
    "سين",
    "شين",
    "صاد",
    "ضاد",
    "طا طاء",
    "ظا ظاء",
    "عين",
    "غين",
    "فا فاء",
    "قاف",
    "كاف",
    "لام",
    "ميم",
    "نون",
    "واو",
    "ها هاء",
    "يا ياء",
)
GLYPHS = dict(zip(HIJA, LETTER_NAMES))


def bare(raw):
    return "".join(
        char
        for char in unicodedata.normalize("NFKC", raw).translate(FOLD)
        if not unicodedata.category(char).startswith("M") and char not in "ـ\u200c\u200d"
    ).lower()


def folds_for_spans(raw):
    parts, offsets = [], []
    for index, char in enumerate(raw):
        translated = bare(char)
        parts.append(translated)
        offsets.extend([index] * len(translated))
    return "".join(parts), offsets


def excerpt(raw, offsets, left, right):
    return " ".join(
        raw[offsets[left] : offsets[right] if right < len(offsets) else len(raw)].split()
    )


def number_patterns():
    patterns = {}
    for number, arabic in NUMBERS.items():
        small = PERSIAN[number]
        persian = rf"(?:بيست(?:{SHORT}و)?{SHORT}{small}|{small}{SHORT}و{SHORT}بيست)(?:م|مين)?"
        patterns[number] = (
            re.compile(rf"(?<!\w)(?:{arabic}|{persian})(?!\w)"),
            re.compile(rf"(?<!\d){number}(?!\d)"),
        )
    return patterns


def sequence_patterns():
    orders = {
        "hija_waw_ha": HIJA,
        "hija_ha_waw": HIJA.replace("وه", "هو"),
        "eastern_abjad": ABJAD,
    }
    patterns = {}
    for label, letters in orders.items():
        for extra, glyph in {"none": "", **EXTRA}.items():
            units = [*letters]
            variants = (
                [units]
                if not glyph
                else [units[:index] + [glyph] + units[index:] for index in range(len(units) + 1)]
            )
            for expanded in (False, True):
                forms = []
                for variant in variants:
                    rendered = []
                    for unit in variant:
                        if expanded:
                            names = {"لا": "لام{S}الف", "ء": "همز[هة]"}.get(
                                unit, GLYPHS.get(unit)
                            )
                            rendered.append(
                                "(?:" + "|".join(names.split()).replace("{S}", SEPS) + ")"
                            )
                        else:
                            rendered.append(unit)
                    forms.append(
                        (SEPS if not expanded else SEPS.replace("*", "+")).join(rendered)
                    )
                patterns[(label, extra, "names" if expanded else "glyphs")] = re.compile(
                    r"(?<!\w)(?:" + "|".join(forms) + r")(?!\w)"
                )
    return patterns


def digit_runs(raw):
    entries = list(re.finditer(r"\d+", raw))
    for first, entry in enumerate(entries):
        run = [entry]
        for next_entry in entries[first + 1 :]:
            if not re.fullmatch(r"[\s,،.؛:;|/\\·•\-]+", raw[run[-1].end() : next_entry.start()]):
                break
            run.append(next_entry)
        numbers = [int(match[0]) for match in run]
        if len(numbers) >= 9 and (numbers[:9] == VALUES[:9] or numbers[:9] == list(range(1, 10))):
            yield {"digits": [match[0] for match in run], "full_eastern_abjad": numbers == VALUES}
        elif len(numbers) >= 8 and any(numbers[:8] == VALUES[i : i + 8] for i in range(1, 21)):
            yield {"digits": [match[0] for match in run[:8]], "full_eastern_abjad": False}


def comparison(form):
    letters = "".join(char for char in bare(form) if char in WEIGHTS)
    return {
        "form": form,
        "letters": len(letters),
        "distinct": len(set(letters)),
        "letter_order": letters,
        "total": sum(WEIGHTS[char] for char in letters),
        "same_set": set(letters) == set(DISCONNECTED),
    }


@lru_cache(maxsize=65536)
def word_value(word):
    return sum(WEIGHTS[letter] for letter in word)


def compare_windows(clean, counts, report, loc):
    tokens = re.findall(r"[^\W\d_]+", clean)
    for index, token in enumerate(tokens):
        if len(token) == 14 and len(set(token)) == 14 and set(token) <= WEIGHTS.keys():
            counts["single_words_with_14_distinct_letters"] += 1
        if index < 3 or sum(map(len, tokens[index - 3 : index + 1])) != 14:
            continue
        phrase = tokens[index - 3 : index + 1]
        letters = "".join(phrase)
        if len(set(letters)) != 14 or not set(letters) <= WEIGHTS.keys():
            continue
        counts["four_word_windows_with_14_distinct_letters"] += 1
        value = word_value(letters)
        if value in (28, 29, 693):
            counts[f"four_word_windows_14_distinct_total_{value}"] += 1
            report["four_word_windows_14_distinct_at_name_value"].append(
                [loc, " ".join(phrase), value]
            )


def scan(folder):
    pat = number_patterns()
    sequences = sequence_patterns()
    cue_patterns = {key: re.compile(r"(?<!\w)" + p + r"(?!\w)") for key, p in CUES.items()}
    report = defaultdict(lambda: defaultdict(list))
    totals = defaultdict(Counter)
    sets = defaultdict(set)
    for pin, para, raw in all_original(folder):
        author = pin[:2]
        loc = [pin, para]
        totals[author]["paragraphs"] += 1
        sets[author].add(pin)
        if re.search(r"\d", raw):
            totals[author]["paragraphs_with_decimal_digits"] += 1
            for entry in digit_runs(raw):
                report[author]["numerical_runs"].append([loc, entry])
        clean = bare(raw)
        compare_windows(clean, totals[author], report[author], loc)
        if "صراط" in clean or "صرط" in clean:
            for m in re.finditer(
                r"(?<!\w)(?:صراط|صرط)\s+علي\s+حق\s+(?:نمسكه|منسكه|تمسكه)(?!\w)", clean
            ):
                _, offsets = folds_for_spans(raw)
                form = excerpt(raw, offsets, *m.span())
                report[author]["mnemonic"].append([loc, comparison(form)])
        if "عشر" in clean or "بيست" in clean or any(c.isdecimal() for c in clean):
            for number, patterns in pat.items():
                for mode, pattern in zip(("word", "digits"), patterns):
                    for m in pattern.finditer(
                        clean if mode == "word" else clean.translate(DECIMAL)
                    ):
                        window = clean[max(0, m.start() - 46) : m.end() + 46]
                        labels = [key for key, p in cue_patterns.items() if p.search(window)]
                        _, offsets = folds_for_spans(raw)
                        form = excerpt(raw, offsets, *m.span())
                        clause = excerpt(
                            raw, offsets, max(0, m.start() - 32), min(len(clean), m.end() + 32)
                        )
                        report[author]["number_contexts"].append(
                            [loc, number, mode, form, labels, clause]
                        )
                        for label in ("all", *labels):
                            totals[author][f"{number}_{mode}_{label}"] += 1
        if "غ" in clean and "ض" in clean and "الف" in clean or set(WEIGHTS).issubset(clean):
            for (label, extra, style), pattern in sequences.items():
                for m in pattern.finditer(clean):
                    _, offsets = folds_for_spans(raw)
                    report[author]["ordered_lists"].append(
                        [loc, label, extra, style, excerpt(raw, offsets, *m.span())]
                    )
        if "ا" in clean and "غ" in clean and re.search(r"(?<!\w)ج(?!\w)", clean):
            run = []
            for match in RAW_TOKEN.finditer(clean):
                unit = match[0]
                if unit not in WEIGHTS and unit not in EXTRA.values():
                    run.clear()
                    continue
                run.append(match)
                for size in (28, 29):
                    if len(run) < size:
                        continue
                    segment = run[-size:]
                    extra_set = {unit[0] for unit in segment} - WEIGHTS.keys()
                    required = set(WEIGHTS) | extra_set
                    if len(required) == size and {unit[0] for unit in segment} == required:
                        _, offsets = folds_for_spans(raw)
                        report[author]["singleton_sets"].append(
                            [loc, excerpt(raw, offsets, segment[0].start(), segment[-1].end())]
                        )
        if pin == "BB00677" and para in (18, 20, 23, 24, 25, 26, 27):
            if para in (20, 24, 27):
                end = clean.find(" وعليها") if para == 20 else len(clean)
                _, offsets = folds_for_spans(raw)
                transcription = excerpt(raw, offsets, 0, end if end >= 0 else len(clean))
                report[author]["bb00677_list_readings"].append(
                    [loc, transcription, [m[0] for m in re.finditer(r"\d+", raw)]]
                )
            else:
                totals[author][f"BB00677_{para}_digit_runs"] = len(re.findall(r"\d+", raw))
        for match in ALIF_LAM.finditer(clean) if "الف" in clean and "لام" in clean else ():
            left, right = max(0, match.start() - 28), min(len(clean), match.end() + 28)
            _, offsets = folds_for_spans(raw)
            report[author]["alif_lam_mentions"].append([loc, excerpt(raw, offsets, left, right)])
    for author, records in sets.items():
        totals[author]["records"] = len(records)
        for key in (
            "single_words_with_14_distinct_letters",
            *(f"four_word_windows_14_distinct_total_{n}" for n in (28, 29, 693)),
        ):
            totals[author][key] += 0
    return report, totals


def explicit_readings(report):
    pi_lists = {
        para: spelling for (_, para), spelling, _ in report["BB"]["bb00677_list_readings"]
    }
    raw20 = pi_lists[20].split()
    units20 = [
        letter
        for token in raw20
        for letter in (list(bare(token)) if bare(token) != "لا" else ["لا"])
    ]
    units24 = list(bare(pi_lists[24]).removeprefix("وهو").replace(" ", ""))
    units27 = list(bare(pi_lists[27]).replace(" ", ""))
    references = {20: [*HIJA[:-1], "لا", HIJA[-1]], 24: list(ABJAD), 27: list(ABJAD)}
    details = {}
    for para, units in {20: units20, 24: units24, 27: units27}.items():
        ref = references[para]
        details[para] = {
            "tokens_as_written": pi_lists[para].split(),
            "units": units,
            "count": len(units),
            "expanded_letter_count": sum(map(len, units)),
            "distinct_unit_count": len(set(units)),
            "numeric_cells": [],
            "differences_from_reference": [
                [edit, ref[i:j], units[a:b]]
                for edit, i, j, a, b in SequenceMatcher(
                    None, ref, units, autojunk=False
                ).get_opcodes()
                if edit != "equal"
            ],
        }
    return details


NUMBER_READINGS = {
    "28_alphabets": [
        ["BB00005", 1417],
        ["BB00005", 1457],
        ["BB00005", 1529],
        ["BB00005", 1565],
        ["BB00075", 12],
        ["BB00066", 14],
        ["BB00016", 11],
        ["BB00016", 12],
        ["BB00047", 8],
        ["BB00047", 10],
        ["BB00175", 11],
        ["BB00003", 1439],
        ["BB00003", 5376],
        ["BB00011", 13],
        ["BB00011", 16],
        ["BB00011", 197],
        ["BB00014", 153],
        ["BH00132", 26],
    ],
    "29_alphabets": [["BB00677", 23], ["BB00239", 11], ["BB00017", 28], ["BB00146", 6]],
    "astrological_stations_ordinal_29": [["BB00421", 1]],
    "letters_of_sura_in_order_28_and_29": [["BB00010", 88], ["BB00010", 89]],
    "astronomical_28_and_explicit_analogical_reference_to_28_letters": [["AB01906", 2]],
    "astronomical_28_houses": [["AB00940", 4]],
    "name_of_value_28_explicit": [
        ["BH00132", 26],
        ["BB00047", 61],
        ["BB00016", 11],
        ["BB00005", 1417],
    ],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    patterns = sequence_patterns()
    assert len(set(HIJA)) == len(set(ABJAD)) == 28 and set(HIJA) == set(ABJAD)
    assert patterns["eastern_abjad", "none", "glyphs"].search(
        "ابجد هوز حطي كلمن سعفص قرشت ثخذ ضظغ"
    )
    assert patterns["hija_waw_ha", "lam-alif", "glyphs"].fullmatch(" ".join(HIJA[:-1]) + " لا ي")
    assert patterns["hija_ha_waw", "hamza", "glyphs"].fullmatch(
        " ".join(HIJA.replace("وه", "هو")) + " ء"
    )
    assert all(
        next(digit_runs(" ".join(map(str, VALUES))))[key] for key in ["full_eastern_abjad"]
    )
    assert comparison("صراط علي حق نمسكه")["total"] == 693
    report, totals = scan(args.collection)
    args.output.write_text(
        json.dumps(
            {
                "counts": totals,
                "read_number_contexts": NUMBER_READINGS,
                "bb00677_list_profiles": explicit_readings(report),
                "hits": report,
                "hija_waw_ha": HIJA,
                "eastern_values": WEIGHTS,
                "comparison": [
                    comparison(item)
                    for item in (
                        DISCONNECTED,
                        "على صراط حق نمسكه",
                        *NAME_FORMS,
                        *(
                            f"{stem} علي حق {end}"
                            for stem in ("صراط", "صرط")
                            for end in ("نمسكه", "منسكه", "تمسكه")
                        ),
                    )
                ],
                "minimum_for_14_distinct_eastern_letters": sum(VALUES[:14]),
            },
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf8",
    )


if __name__ == "__main__":
    main()
