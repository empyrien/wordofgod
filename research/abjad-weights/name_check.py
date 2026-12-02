"""Run the locked name-to-number protocol on the 19 unbundled source lines."""

import argparse
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unicodedata

import numpy as np

from experiment import BASE_VALUES, PARENT, normalize


HERE = Path(__file__).resolve().parent
ENTRY = re.compile(r"(\S+)\s+([٠-٩]+)")
SEED = 11928
DRAWS = 999
OUTCOMES = ("unique_correct", "tie_including_gold", "wrong_column", "no_match", "abstention")


class TableRows(HTMLParser):
    """Find the nineteen temple paragraphs in the publisher's HTML."""

    def __init__(self):
        super().__init__()
        self.paragraph = None
        self.rows = []

    def handle_starttag(self, tag, attrs):
        if tag == "p":
            self.paragraph = []

    def handle_data(self, text):
        if self.paragraph is not None:
            self.paragraph.append(text)

    def handle_endtag(self, tag):
        if tag == "p" and self.paragraph is not None:
            line = " ".join("".join(self.paragraph).split())
            self.paragraph = None
            if line.startswith("الهيكل ") and len(ENTRY.findall(line)) == 11:
                self.rows.append(line)


def read_entries(source, table):
    text = unicodedata.normalize("NFC", source.read_text(encoding="utf-8"))
    if source.suffix.lower() in (".html", ".htm"):
        parser = TableRows()
        parser.feed(text)
        lines = parser.rows
    else:
        lines = text.splitlines()
    digest = sha256(("\n".join(lines) + "\n").encode("utf-8")).hexdigest()
    if digest != table["source_sha256"]:
        raise ValueError("Source lines differ from the recorded Ocean of Lights transcription")
    entries = [ENTRY.findall(line) for line in lines]
    if [[int(number) for _, number in row] for row in entries] != table["rows"]:
        raise ValueError("Source entry numbers differ from the recorded table")
    return entries


def summarize(entries):
    counts = Counter(entry["outcome"] for entry in entries)
    return dict(
        total=len(entries),
        exact_matches=sum(entry["exact_match"] for entry in entries),
        **{outcome: counts[outcome] for outcome in OUTCOMES},
    )


def run(source):
    table = json.loads((HERE / "table.json").read_text(encoding="utf-8"))
    entries = read_entries(source, table)
    printed = np.array(table["rows"], dtype=np.int64)
    charcounts = np.zeros((*printed.shape, len(BASE_VALUES)), dtype=np.int64)
    supported = np.zeros(printed.shape, dtype=bool)
    for row_index, row in enumerate(entries):
        for column_index, (word, _) in enumerate(row):
            words = normalize(word).split()
            if len(words) != 1 or any(char not in PARENT for char in words[0]):
                continue
            for char in words[0]:
                charcounts[row_index, column_index, PARENT[char]] += 1
            supported[row_index, column_index] = True

    predicted = charcounts @ BASE_VALUES
    cell_results = []
    for row_index, numbers in enumerate(printed):
        for column_index, number in enumerate(numbers):
            prediction = int(predicted[row_index, column_index]) if supported[row_index, column_index] else None
            matches = [] if prediction is None else (np.flatnonzero(numbers == prediction) + 1).tolist()
            column = column_index + 1
            if prediction is None:
                outcome = "abstention"
            elif column in matches:
                outcome = "unique_correct" if len(matches) == 1 else "tie_including_gold"
            else:
                outcome = "wrong_column" if matches else "no_match"
            cell_results.append(dict(
                row=row_index + 1,
                column=column,
                printed=int(number),
                prediction=prediction,
                exact_match=column in matches,
                matching_columns=matches,
                outcome=outcome,
            ))

    rotations = [
        dict(offset=offset, exact_matches=int(np.count_nonzero(supported & (predicted == np.roll(printed, offset, axis=1)))))
        for offset in range(1, printed.shape[1])
    ]
    rng = np.random.Generator(np.random.PCG64(SEED))
    shuffled_matches = []
    for _ in range(DRAWS):
        shuffled = charcounts @ rng.permutation(BASE_VALUES)
        shuffled_matches.append(int(np.count_nonzero(supported & (shuffled == printed))))

    overall = summarize(cell_results)
    return dict(
        protocol=dict(path="name-protocol.md", commit="ea926ee"),
        source_url=table["source_url"],
        source_sha256=table["source_sha256"],
        overall=overall,
        by_row=[
            dict(row=row, **summarize([cell for cell in cell_results if cell["row"] == row]))
            for row in range(1, printed.shape[0] + 1)
        ],
        last_column=summarize([cell for cell in cell_results if cell["column"] == printed.shape[1]]),
        controls=dict(
            rotations=rotations,
            letter_shuffles=dict(
                generator="PCG64",
                seed=SEED,
                draws=DRAWS,
                exact_matches=shuffled_matches,
                minimum=min(shuffled_matches),
                maximum=max(shuffled_matches),
                mean=sum(shuffled_matches) / DRAWS,
                at_least_observed=sum(matches >= overall["exact_matches"] for matches in shuffled_matches),
            ),
        ),
        cells=cell_results,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_lines", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = run(args.source_lines)
    args.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
