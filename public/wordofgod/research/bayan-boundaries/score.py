"""Compare the two Persian Bayán spans with the Arabic Bayán III.10 quotation."""

import json
from pathlib import Path
import re
import unicodedata


INPUT = Path(__file__).with_name("passages.json")
LETTER_FORMS = str.maketrans("أإآٱىیک", "ااااييك")


def tokens(text):
    normalized = unicodedata.normalize("NFKC", text).translate(LETTER_FORMS)
    bare = "".join(char for char in normalized if not unicodedata.combining(char))
    # Join detached conjunctions used by the Persian and INBA Word transcribers.
    bare = re.sub(r"(?<!\S)و\s+", "و", bare)
    # Separate the negative particle, and standardize the spelling/spacing of 'thing'.
    bare = re.sub(r"(?<!\S)(و?)لا(?=ي\S+)", r"\1لا ", bare)
    bare = re.sub(r"(?<!\S)كل(?=شي?ئ\b)", "كل ", bare)
    bare = re.sub(r"(?<!\S)شي?ئ(?!\S)", "شيء", bare)
    return bare.split()


def lcs_size(left, right):
    """Count the longest identical ordered subsequence, allowing gaps."""
    row = [0] * (len(right) + 1)
    for lhs in left:
        updated = [0]
        for index, rhs in enumerate(right, 1):
            value = row[index - 1] + 1 if lhs == rhs else max(row[index], updated[-1])
            updated.append(value)
        row = updated
    return row[-1]


def measure(candidate, comparison, start, end):
    return {
        "word_count": len(candidate),
        "starts_and_ends_as_specified": candidate[:len(start)] == start and candidate[-1:] == end,
        "disambiguating_words": " ".join(candidate[7:10]),
        "exact_ordered_subsequence_words": lcs_size(candidate, comparison),
        "equating_spelling_of_yuhyi_is_exact": [
            word.replace("يحيي", "يحي") if word in {"يحيي", "ويحيي"} else word
            for word in candidate
        ] == comparison,
    }


def main():
    source = json.loads(INPUT.read_text(encoding="utf-8"))
    readings = {}
    for name, passage in source["passages"].items():
        text = passage["text"]
        for old, corrected in passage["facsimile_corrections"].items():
            if text.count(old) != 1:
                raise ValueError(f"Expected one occurrence of correction in {name}")
            text = text.replace(old, corrected)
        readings[name] = tokens(text)

    start, end = tokens(source["start"]), tokens(source["end"])
    arabic = readings["arabic_short"]
    results = {
        name: {"raw_whitespace_words": len(source["passages"][name]["text"].split()),
               **measure(words, arabic, start, end)}
        for name, words in readings.items()
    }
    print(json.dumps({"comparisons": results, "normalized_words": readings},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
