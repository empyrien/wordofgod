"""Find close alif–yāʾ spellings, including the bare vocative-or-letter token يا."""
import argparse
import csv
import hashlib
import re
from pathlib import Path

from search import OPERATIONS, tokens

MANIFEST = Path(__file__).resolve().with_name("coverage.csv")
PREFIX = r"[وف]?[بكل]?(?:ال|ل)?"
YA_SPELLING = re.compile(PREFIX + r"(?:يا|ياء(?:ا|ات|ين|ان)?|يائ(?:ا|ي|ان|ين)?|ياي(?:[يى])?)")
ALIF_SPELLING = re.compile(PREFIX + r"الف(?:ا|ات|ين|ان|[يى](?:[يى])?)?")
BARE_YA = re.compile(r"[وف]?[بكل]?يا")
MAX_INTERVENING = 5
CONTEXT = 5


def near_spellings(words):
    for index, (line, page, word) in enumerate(words):
        if not YA_SPELLING.fullmatch(word):
            continue
        start = max(0, index - MAX_INTERVENING - 1)
        stop = min(len(words), index + MAX_INTERVENING + 2)
        for other_index in range(start, stop):
            other_line, other_page, other = words[other_index]
            if not ALIF_SPELLING.fullmatch(other):
                continue
            lo, hi = sorted((index, other_index))
            context = [w for _, _, w in words[max(0, lo - CONTEXT):hi + CONTEXT + 1]]
            yield (
                line, page, word, other_line, other_page, other,
                hi - lo - 1,
                "bare" if BARE_YA.fullmatch(word) else "marked",
                any(OPERATIONS.search(w) for w in context),
                " ".join(context),
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path, help="Directory of prepared exports named in coverage.csv")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    with MANIFEST.open(encoding="utf-8") as manifest:
        sources = list(csv.DictReader(manifest))
    with args.out.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow((
            "source", "ya_line", "ya_page_marker", "ya_spelling", "alif_line",
            "alif_page_marker", "alif_spelling", "intervening_words", "ya_form",
            "near_change_vocabulary", "context",
        ))
        for entry in sources:
            name = entry["filename"]
            data = (args.source_dir / name).read_bytes()
            if hashlib.sha256(data).hexdigest() != entry["search_input_sha256"]:
                raise ValueError(f"Input checksum differs from the main survey for {name}")
            writer.writerows((name, *row) for row in near_spellings(list(tokens(data.decode("utf-8-sig")))))


if __name__ == "__main__":
    main()
