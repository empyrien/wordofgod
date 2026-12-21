"""Measure paragraph-edge groups around screened written counts of letters."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
import gzip
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
sys.path[:0] = [
    str(RESEARCH / name)
    for name in ("all-records", "two-lights-and-fires", "forty-two-verses")
]
from inclusion import readings, write  # noqa: E402
import lights_scan as census  # noqa: E402
import qa_parse as typed  # noqa: E402

PANELS = (*census.PANELS, "BB-extra", "BH-extra")
MODES = {"separate": frozenset(), "waw": frozenset("و"), "waw-fa": frozenset("وف")}
EXCLUDED = {"excluded", "ambiguous", "overlap"}
MEASURES = (
    "both_edges",
    "after_1N",
    "after_2N",
    "after_3N",
    "after_multiple_N",
    "before_2N",
)
CHAPTER = range(2158, 2195)
WRITTEN_NUMERALS = (
    set(census.NUMBERS)
    | census.ARABIC_TENS
    | census.PERSIAN_TENS
    | census.ARABIC_ONE_TWO
    | {"اثنان", "اثنين", "اثنتان", "يك", "دو", "صد", "هزار", "الف", "مائة", "مئه"}
)
FORMULAS = re.compile(r"(?:و|ف)?قد (?:كان|كانت|كنت|كانوا|كنتم|كنا)|(?:و|ف)كان(?:ت|وا)?")
LEVEL = r"(?:و|ف)?(?:ب|ل|ك)?(?:ال)?(?:سطر|اسطر|سطور|صف|صفوف|طبقة|طبقات|مرتبة|مراتب|درجة|درجات|رتبة|رتب|مقام|مقامات|سهگانه|رديف|رديفها|سطح|سطوح|عالم|عوالم|تثليث|ثلاثي)(?:ا|ين|ها)?"
THREE = r"(?:و|ف)?(?:ب|ل|ك)?(?:ال)?(?:ثلاث[هة]?|ثلث[هة]?|سه)"
SEVEN = r"(?:و|ف)?(?:ب|ل|ك)?(?:ال)?(?:سبع[هة]?|هفت)"
PARTS = r"(?:و|ف)?(?:ب|ل|ك)?(?:ال)?(?:حرف|احرف|حروف|كلمة|كلمات|كلمه|كلم[هة]ها|واژه|واژهها)(?:ا)?"


def adjacent_forms(first, second):
    return re.compile(rf"(?<!\S)(?:{first} {second}|{second} {first})(?!\S)")


LEVELS = adjacent_forms(THREE, LEVEL)
TRIADS = re.compile(
    r"(?<!\S)(?:و|ف)?(?:ب|ل|ك)?(?:ال)?(?:تثليث|ثلاثي[هة]?|ثلثي[هة]?|سهگانه)(?!\S)"
)
SEVENS = adjacent_forms(SEVEN, PARTS)


def references():
    with gzip.open(
        RESEARCH / "two-lights-and-fires/cues.csv.gz", "rt", encoding="utf-8"
    ) as file:
        return {row["cue_id"]: row for row in csv.DictReader(file)}


def documents(base, school, qfile):
    for pin, rows in census.source_rows(base, school, qfile):
        yield pin[:2], pin, pin, rows
    for pin, group, rows in readings(base, sample="omitted"):
        yield pin[:2] + "-extra", pin, group, rows


def group_tokens(words, mode):
    """Return written words with spans in the pre-joining token coordinates."""
    result = []
    i = 0
    while i < len(words):
        word = words[i]
        if word in MODES[mode] and i + 1 < len(words):
            following = words[i + 1]
            if following.isalpha() and following not in WRITTEN_NUMERALS:
                result.append((word + following, i, i + 1))
                i += 2
                continue
        result.append((word, i, i))
        i += 1
    return result


def measures(before, after, n):
    return dict(
        zip(
            MEASURES,
            map(
                int,
                (
                    before == n and after == 2 * n,
                    after == n,
                    after == 2 * n,
                    after == 3 * n,
                    after > 0 and after % n == 0,
                    before == 2 * n,
                ),
            ),
            strict=True,
        )
    )


def level_rows(panel, pin, paragraph, text):
    if (
        "حرف" not in text
        and "حروف" not in text
        and "كلم" not in text
        and "واژه" not in text
    ):
        return
    levels = sorted(
        (*LEVELS.finditer(text), *TRIADS.finditer(text)), key=lambda m: m.start()
    )
    if not levels:
        return
    sevens = list(SEVENS.finditer(text))
    for seven in sevens:
        for level in levels:
            left, right = sorted((seven, level), key=lambda m: m.start())
            between = len(text[left.end() : right.start()].split())
            if between <= 48:
                yield dict(
                    panel=panel,
                    pin=pin,
                    paragraph=paragraph,
                    seven_at=text.count(" ", 0, seven.start()) + 1,
                    level_at=text.count(" ", 0, level.start()) + 1,
                    seven_phrase=seven.group(),
                    level_phrase=level.group(),
                    words_between=between,
                )


def definite_tens_tail(words, number_at):
    following = words[number_at + 1 : number_at + 3]
    if not following:
        return False
    if following[0] == "و":
        tail = following[1] if len(following) == 2 else ""
    elif following[0].startswith("و"):
        tail = following[0][1:]
    else:
        return False
    return tail.startswith("ال") and tail[2:] in census.ARABIC_TENS | {
        "ثلثون",
        "ثلثين",
        "ثمنون",
        "ثمنين",
    }


def cue_rows(panel, pin, group, paragraph, raw, words, previous, seen, manual):
    for cue in census.cue_forms(words, raw):
        row = census.make_cue_row(pin, paragraph, words, cue)
        key = row["cue_id"]
        if panel in census.PANELS:
            saved = previous[key]
            seen.add(key)
            assert row["known"] == saved["known"] and row["scope"] == saved["scope"]
            status, note = saved["reading_status"], saved["reading_note"]
        else:
            status, note = row["reading_status"], row["reading_note"]
        census_status = status
        if status not in EXCLUDED and definite_tens_tail(words, cue.number_at):
            status = "excluded"
            note = "The following definite tens term is part of the letter count."
        if key in manual:
            status, note = manual[key]
        if row["scope"] in {"detached_between", "attached_to_digit"}:
            continue
        yield (
            dict(
                panel=panel,
                pin=pin,
                family=group,
                paragraph=paragraph,
                cue_id=key,
                cue_start=cue.start + 1,
                cue_end=cue.end + 1,
                stated_n=cue.n,
                cue=" ".join(words[cue.start : cue.end + 1]),
                census_status=census_status,
                status=status,
                note=note,
                known=row["known"],
            ),
            cue,
        )


def on_cue(row, cue, words, mode):
    grouped = group_tokens(words, mode)
    before = sum(end < cue.start for _, _, end in grouped)
    after = sum(start > cue.end for _, start, _ in grouped)
    return dict(
        row,
        mode=mode,
        before=before,
        after=after,
        paragraph_words=len(grouped),
        cue_words=len(grouped) - before - after,
    )


def comparisons(rows):
    totals = defaultdict(Counter)
    used_paragraphs = set()
    for row in rows:
        if row["status"] in EXCLUDED:
            continue
        enclosing = (row["panel"], row["pin"], row["paragraph"], row["mode"])
        strata = ["occurrence"]
        if enclosing not in used_paragraphs:
            used_paragraphs.add(enclosing)
            strata.append("first_in_paragraph")
        scope = "known" if row["known"] else "other"
        for stratum in strata:
            for length in census.LENGTHS:
                key = (
                    row["panel"],
                    scope,
                    stratum,
                    row["mode"],
                    row["stated_n"],
                    length,
                )
                totals[key].update(
                    opportunities=1, **measures(row["before"], row["after"], length)
                )
    for panel in PANELS:
        for scope in ("known", "other"):
            for stratum in ("occurrence", "first_in_paragraph"):
                for mode in MODES:
                    for stated in census.LENGTHS:
                        for length in census.LENGTHS:
                            k = panel, scope, stratum, mode, stated, length
                            counts = totals[k]
                            yield dict(
                                panel=panel,
                                scope=scope,
                                unit=stratum,
                                mode=mode,
                                stated_n=stated,
                                compared_n=length,
                                opportunities=counts["opportunities"],
                                **{name: counts[name] for name in MEASURES},
                            )


def chapter_unit(edition, coordinate, words, page="", closed=""):
    grouped = [token for token, _, _ in group_tokens(words, "waw-fa")]
    size = len(grouped)
    exact, broad = [], []
    for i in range(size - 1):
        phrase = " ".join(grouped[i : i + 2])
        if phrase == "قد كان":
            exact.append(i + 1)
        if FORMULAS.fullmatch(phrase) or re.fullmatch(r"[وف]كان(?:ت|وا)?", grouped[i]):
            broad.append(i + 1)
    if grouped and re.fullmatch(r"[وف]كان(?:ت|وا)?", grouped[-1]):
        broad.append(size)
    return dict(
        edition=edition,
        unit=coordinate,
        page=page,
        star_end=closed,
        separate_words=len(words),
        waw_words=len(group_tokens(words, "waw")),
        joined_words=size,
        alternate_center=" ".join(grouped[7:9]) if size == 23 else "",
        exact_qad_kana_at=" ".join(map(str, exact)),
        broader_closing_at=" ".join(map(str, broad)),
        exact_starts_final_seven=int(size - 6 in exact),
        broader_starts_final_seven=int(size - 6 in broad),
    )


def alternate_chapter(path):
    typed.SRC = path
    chapter = typed.load()[87]
    units, _ = typed.segments(chapter)
    return [
        chapter_unit(
            "typed-INBA3",
            i,
            census.normalized(row["text"]).split(),
            row["page"],
            int(row["closed"]),
        )
        for i, row in enumerate(units, 1)
        if row["text"]
    ]


def arguments():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("school_docx", type=Path)
    parser.add_argument("quran_json", type=Path)
    parser.add_argument("typed_inba3", type=Path)
    return parser


OUTPUTS = (
    "chapter-88.csv",
    "cue-boundaries.csv",
    "boundary-comparisons.csv",
    "level-candidates.csv",
    "shape-windows.csv",
    "shape-ranks.csv",
    "coverage.csv",
)


def scan(base, school, qfile, inba, out):
    from geometry_values import prior_anchors, prior_passages, rank_totals, test_record

    prior = prior_anchors()
    exposures = prior_passages()
    census_rows = references()
    with (HERE / "cue-review.csv").open(encoding="utf-8") as file:
        manual = {r["cue_id"]: (r["status"], r["note"]) for r in csv.DictReader(file)}
    seen = set()
    boundaries, chapter, levels, shapes = [], [], [], []
    totals, control = defaultdict(Counter), defaultdict(Counter)
    for panel, pin, group, raw_rows in documents(base, school, qfile):
        test_record(panel, pin, raw_rows, prior, exposures, totals, shapes, control)
        for paragraph, raw in raw_rows:
            text = census.normalized(raw)
            words = text.split()
            totals[panel]["nonempty_paragraphs"] += int(bool(words))
            if pin == "BB00002" and paragraph in CHAPTER:
                chapter.append(chapter_unit("PI", paragraph, words))
            levels.extend(level_rows(panel, pin, paragraph, text))
            for row, cue in cue_rows(
                panel, pin, group, paragraph, raw, words, census_rows, seen, manual
            ):
                boundaries.extend(on_cue(row, cue, words, mode) for mode in MODES)
    assert seen == set(census_rows)
    assert manual.keys() <= {r["cue_id"] for r in boundaries}
    chapter.extend(alternate_chapter(inba))
    coverage = [
        dict(panel=panel, **totals[panel], **control[panel]) for panel in PANELS
    ]
    tables = (
        chapter,
        boundaries,
        list(comparisons(boundaries)),
        levels,
        shapes,
        list(rank_totals(shapes)),
        coverage,
    )
    for name, table in zip(OUTPUTS, tables, strict=True):
        fields = (
            "panel pin paragraph seven_at level_at seven_phrase level_phrase words_between".split()
            if name == "level-candidates.csv"
            else None
        )
        write(out / name, table, fields)
    return tables


if __name__ == "__main__":
    parser = arguments()
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    scan(args.collection, args.school_docx, args.quran_json, args.typed_inba3, args.out)
