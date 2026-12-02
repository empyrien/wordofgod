"""Test the sequence of derived Arabic epithets at INBA 29 openings."""

import argparse
import csv
import hashlib
import itertools
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = "https://www.datocms-assets.com/74307/1662988693-inba_typed-bwc-029.doc"
FIRST_MODE = ("اربع", "مراتب", "الاول", "في", "الاول")
MODES = {"الثاني": 2, "الثالث": 3, "الرابع": 4}
INVOCATION = ("بسم", "الله")
ANCHOR = ("انه", "كان")
WORD = re.compile(r"[\u0621-\u063a\u0641-\u064a\u0671-\u06cc]+")
PAGE = re.compile(r"\s*ص\s*(\d+)\s*")
TRANSLATION = str.maketrans("أإآٱؤئىیک", "ااااويييك") | dict.fromkeys((0x0640, 0x200C, 0x200D))
STRONG_ROOT = re.compile(r"الا([بجدهزحطكلمنسعفصقرشتثخذضظغ]{3})")
PERMUTATIONS = tuple(itertools.permutations(range(3)))
BODY_WINDOW = 60


def words(line):
    text = unicodedata.normalize("NFKC", line).translate(TRANSLATION)
    return tuple(WORD.findall("".join(char for char in text
                                      if not unicodedata.category(char).startswith("M"))))


def tokens_by_location(text):
    tokens, locations, line_openings = [], [], []
    page = None
    for line_no, line in enumerate(text.splitlines(), 1):
        page_mark = PAGE.fullmatch(line)
        if page_mark:
            page = int(page_mark[1])
            continue
        line_words = words(line)
        if line_words[:2] == INVOCATION:
            line_openings.append(len(tokens))
        tokens.extend(line_words)
        locations.extend([(line_no, page)] * len(line_words))
    return tuple(tokens), locations, line_openings


def predictions(epithet):
    match = STRONG_ROOT.fullmatch(epithet)
    if not match:
        return ()
    a, b, c = match[1]
    return f"{a}{b}ا{c}ا", f"{a}ا{b}{c}ا", f"{a}{b}ي{c}ا"


def mode_before(tokens, opening):
    for pos in range(max(0, opening - 10), opening - 2):
        word = tokens[pos]
        if word in MODES and tokens[pos:pos + 3] == (word, "في", word):
            return MODES[word]
    return None


def observations(text):
    tokens, locations, line_openings = tokens_by_location(text)
    first_mode_openings = {}
    for pos in range(len(tokens)):
        if tokens[pos:pos + len(FIRST_MODE)] != FIRST_MODE:
            continue
        opening = next((i for i in range(pos + len(FIRST_MODE), pos + 50)
                        if tokens[i:i + 2] == INVOCATION), None)
        if opening is None or opening in first_mode_openings:
            raise ValueError(f"Unresolved first-mode opening near line {locations[pos][0]}")
        first_mode_openings[opening] = locations[pos][0]
    if not first_mode_openings:
        raise ValueError("No first-mode headings located")
    opening_positions = sorted(set(line_openings) | first_mode_openings.keys())
    for position, end in zip(opening_positions, opening_positions[1:] + [len(tokens)]):
        line, page = locations[position]
        first_mode_line = first_mode_openings.get(position)
        mode = 1 if first_mode_line else mode_before(tokens, position)
        epithet_1, epithet_2 = tokens[position + 2:position + 4]
        expected = predictions(epithet_1) if epithet_1 == epithet_2 else ()
        body = tokens[position + 4:min(end, position + 4 + BODY_WINDOW)]
        anchor = next((i for i in range(len(body) - 4) if body[i:i + 2] == ANCHOR), None)
        actual = () if anchor is None else body[anchor + 2:anchor + 5]
        yield {
            "opening_line": line,
            "preceding_manuscript_page": page,
            "first_mode_heading_line": first_mode_line,
            "mode": mode,
            "epithet_1": epithet_1,
            "epithet_2": epithet_2,
            "predicted": expected,
            "after_anna_kana": actual,
            "anna_kana_body_word": None if anchor is None else anchor + 1,
            "exact": actual == expected if expected else None,
        }


def summarize(rows):
    eligible = [row for row in rows if row["predicted"]]
    anchored = [row for row in eligible if row["after_anna_kana"]]
    order_counts = {
        "".join(str(x + 1) for x in perm): sum(
            row["after_anna_kana"] == tuple(row["predicted"][i] for i in perm)
            for row in anchored
        ) for perm in PERMUTATIONS
    }
    return {
        "openings": len(rows),
        "eligible_repeated_strong_roots": len(eligible),
        "eligible_with_anchor": len(anchored),
        "exact": sum(row["exact"] for row in eligible),
        "matches_by_predicted_form_order": order_counts,
        "slots_matching_in_order": [
            sum(row["predicted"][i] == row["after_anna_kana"][i] for row in anchored)
            for i in range(3)
        ],
        "anchor_positions_for_exact_matches": dict(sorted(Counter(
            row["anna_kana_body_word"] for row in eligible if row["exact"]
        ).items())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", type=Path, help="UTF-8 export of the Afnan Library Word file")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    packet = args.text.read_bytes()
    rows = list(observations(packet.decode("utf-8-sig")))
    first_mode = [row for row in rows if row["mode"] == 1]
    result = {
        "source": SOURCE,
        "text_sha256": hashlib.sha256(packet).hexdigest(),
        "body_words_max": BODY_WINDOW,
        "discovery_opening_line": first_mode[0]["opening_line"],
        "first_mode_including_discovery": summarize(first_mode),
        "first_mode_after_discovery": summarize(first_mode[1:]),
        "later_labeled_modes": summarize([r for r in rows if r["mode"] in (2, 3, 4)]),
        "other_openings_without_mode_label": summarize([r for r in rows if r["mode"] is None]),
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    with (args.output / "openings.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({
                **row,
                "predicted": " ".join(row["predicted"]),
                "after_anna_kana": " ".join(row["after_anna_kana"]),
            })


if __name__ == "__main__":
    main()
