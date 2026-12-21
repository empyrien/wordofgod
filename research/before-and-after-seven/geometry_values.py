"""Test conventional numerical values of the first seven-letter words after shape phrases."""

from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from math import isqrt
import json
import sys

from rhythm import PANELS, RESEARCH

sys.path.insert(0, str(RESEARCH / "triangle-and-fish"))
import scan as earlier  # noqa: E402

ABJAD = dict(
    zip(
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
        (*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)),
        strict=True,
    )
)
# One written letter per glyph. Use the letter's base or its Persian counterpart.
ABJAD["ء"] = 1
ABJAD.update(
    {letter: ABJAD[base] for letter, base in zip("ةؤئپچژگ", "هويبجزك", strict=True)}
)
TEMPLES = earlier.forms(("هيكل",))
QUADRATURE = {"تربيع", "التربيع"}
QUADRILATERAL = earlier.forms(
    ("مربع", "تربيع", "مربعة", "مربعات", "رباعي"), suffixes=earlier.POSSESSIVES
)
TRIANGLE = earlier.BROAD | earlier.forms(
    ("مثلثة", "مثلثات", "ثلاثي"), suffixes=earlier.POSSESSIVES
)
SQUARE_PERSIAN = earlier.forms(("چهارگوش", "چهارضلعي"), suffixes=earlier.POSSESSIVES)
EXPOSURES = {
    "BB00002": [(2157, 2194, "known chapter"), (2187, 2193, "discovery passage")],
    "BB00019": [(38, 54, "earlier Epistle reading")],
    "BB00007": [(163, 180, "earlier al-Kawthar comparison")],
    "SK022": [(26, 26, "earlier geometry and seven-cue reading")],
    "SA058": [(117, 117, "earlier seven-cue reading")],
    "BB00076": [(22, 24, "earlier geometry comparison")],
    "BB00003": [(1764, 1767, "earlier weekday and shape reading")],
    "BB00032": [(8, 8, "earlier shape reading")],
    "BB00014": [(82, 84, "earlier shape reading"), (119, 120, "earlier shape reading")],
    "BH00076": [(31, 31, "earlier head-noun comparison")],
    "BH01363": [(6, 6, "earlier head-noun comparison")],
    "BH00784": [(3, 3, "earlier head-noun comparison")],
    "BH00335": [(11, 11, "earlier head-noun comparison")],
    "BH00132": [(10, 10, "earlier shape reading")],
}


def prior_passages():
    exposures = defaultdict(list, EXPOSURES)
    for name in ("scores.json", "ab-scores.json"):
        rows = json.loads((RESEARCH / "order-clues" / name).read_text(encoding="utf-8"))
        for row in rows:
            pin, p = row["pin"], int(row["paragraph"])
            if not any(first <= p <= last for first, last, _ in exposures[pin]):
                exposures[pin].append((p, p, "earlier ordered-shape comparison"))
    return exposures


def prior_anchors():
    with (RESEARCH / "triangle-and-fish/anchors.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    return {(r["pin"], r["coordinate"], r["end"], r["mode"]) for r in rows}


@lru_cache(maxsize=65536)
def classify(word):
    values = [ABJAD.get(letter) for letter in word]
    if None in values:
        return None, False, False
    value = sum(values)
    return value, isqrt(8 * value + 1) ** 2 == 8 * value + 1, isqrt(value) ** 2 == value


def anchors(words):
    for i, word in enumerate(words):
        following = words[i + 1] if i + 1 < len(words) else ""
        if word in earlier.FIGURE and following in earlier.EXACT_LAST:
            yield i, i + 1, "triplication", "literal"
        elif word in TEMPLES and following in QUADRATURE:
            yield i, i + 1, "quadrature", "literal"
        if word in TRIANGLE and not (
            word in earlier.EXACT_LAST and i and words[i - 1] in earlier.FIGURE
        ):
            yield i, i, "triplication", "broad-only"
        elif (word in ("سه", "وسه") and following in earlier.PERSIAN_LAST) or word in (
            "سهگوش",
            "وسهگوش",
        ):
            yield i, i + int(word in ("سه", "وسه")), "triplication", "broad-only"
        if word in QUADRILATERAL and not (
            word in QUADRATURE and i and words[i - 1] in TEMPLES
        ):
            yield i, i, "quadrature", "broad-only"
        elif word in SQUARE_PERSIAN:
            yield i, i, "quadrature", "broad-only"
        elif (
            word in ("چهار", "وچهار", "چار", "وچار")
            and following in earlier.PERSIAN_LAST
        ):
            yield i, i + 1, "quadrature", "broad-only"


def test_record(panel, pin, rows, previous, exposures, totals, results, control):
    written, words, loc = earlier.tokenize(rows)
    seven = []
    totals[panel]["records"] += 1
    totals[panel]["tokens"] += len(words)
    for i, word in enumerate(words):
        if len(word) != 7 or not word.isalpha():
            continue
        seven.append(i)
        if (pin, loc[i][0]) == ("BB00002", 2189):
            continue
        value, triangular, square = classify(word)
        population = control[panel]
        population.update(
            seven_letter=1,
            valued=int(value is not None),
            triangular=int(triangular),
            square=int(square),
        )
    for start, end, shape, mode in anchors(words):
        source, last = earlier.loc(loc, start), earlier.loc(loc, end)
        paragraph = loc[start][0]
        prior = (
            pin,
            source,
            last,
            "literal" if mode == "literal" else "broad",
        ) in previous
        observed = "; ".join(
            label
            for first, stop, label in exposures.get(pin, ())
            if first <= paragraph <= stop
        )
        known = int(pin == "BB00002" and paragraph in (2188, 2189))
        offset = bisect_left(seven, end + 1)
        options = [i for i in seven[offset : offset + 7] if i <= end + 48]
        for rank in range(1, 8):
            i = options[rank - 1] if rank <= len(options) else None
            value, triangular, square = (
                classify(words[i]) if i is not None else (None, False, False)
            )
            results.append(
                dict(
                    panel=panel,
                    pin=pin,
                    anchor_start=source,
                    anchor_end=last,
                    written_anchor=" ".join(written[start : end + 1]),
                    shape=shape,
                    mode=mode,
                    previously_listed=int(prior),
                    exposure=observed,
                    known=known,
                    rank=rank,
                    offset=i - end if i is not None else "",
                    position=earlier.loc(loc, i) if i is not None else "",
                    word=written[i] if i is not None else "",
                    value=value,
                    triangular=int(triangular),
                    square=int(square),
                )
            )


def rank_totals(results):
    totals = defaultdict(Counter)
    for row in results:
        modes = ("literal", "broad") if row["mode"] == "literal" else ("broad",)
        for mode in modes:
            scope = "known" if row["known"] else "other"
            strata = [scope]
            if scope == "other" and not row["exposure"]:
                strata.append("outside_documented_passages")
            for stratum in strata:
                k = row["panel"], mode, row["shape"], stratum, row["rank"]
                visible = bool(row["position"])
                totals[k].update(
                    anchors=1,
                    rank_present=int(visible),
                    valued=int(row["value"] is not None),
                    triangular=row["triangular"],
                    square=row["square"],
                )
    for panel in PANELS:
        for mode in ("literal", "broad"):
            for shape in ("triplication", "quadrature"):
                for scope in ("known", "other", "outside_documented_passages"):
                    for rank in range(1, 8):
                        c = totals[panel, mode, shape, scope, rank]
                        yield dict(
                            panel=panel,
                            mode=mode,
                            shape=shape,
                            scope=scope,
                            rank=rank,
                            **{
                                k: c[k]
                                for k in (
                                    "anchors",
                                    "rank_present",
                                    "valued",
                                    "triangular",
                                    "square",
                                )
                            },
                        )
