"""Second implementation of the nine-word collision count.
Sorting and bisection in Python. Only the inputs and the scoring conventions
are shared with nine_cuts.py. Check coordinates before publishing a tally."""

import json
import sys

sys.dont_write_bytecode = True
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate, combinations

from kawthar import load
from positions import val
from stage import read
from circle_text import conjunctions

word_value = lru_cache(maxsize=200_000)(val)
main, full, cache, report = sys.argv[1:]
quran, _ = load(main, full, "simple")
chapters = defaultdict(list)
for verse, words in sorted(quran.items(), key=lambda item: tuple(map(int, item[0].split(".")))):
    chapter = int(verse.split(".")[0])
    chapters[chapter].extend((verse, offset, word) for offset, word in enumerate(words, 1))

spans = [
    (chapter, start) for chapter, words in chapters.items() for start in range(len(words) - 8)
]
cuts = list(combinations(range(1, 9), 3))
index_bits = (len(spans) * len(cuts) - 1).bit_length()
index_mask = (1 << index_bits) - 1
prefix = {
    chapter: list(accumulate((word_value(word) for _, _, word in words), initial=0))
    for chapter, words in chapters.items()
}
assert all(
    all(right > left for left, right in zip(totals, totals[1:])) for totals in prefix.values()
)
field_bits = max(
    max(totals[j + 9] - totals[j] for j in range(len(totals) - 9))
    for totals in prefix.values()
    if len(totals) >= 10
).bit_length()
field_max = (1 << field_bits) - 1


def key(a, b, c, d):
    return (((a << field_bits | b) << field_bits | c) << field_bits | d) << index_bits


records = []
for window, (chapter, start) in enumerate(spans):
    sums = prefix[chapter]
    base_index = window * len(cuts)
    for cut_index, (a, b, c) in enumerate(cuts):
        code = key(
            sums[start + a] - sums[start],
            sums[start + b] - sums[start + a],
            sums[start + c] - sums[start + b],
            sums[start + 9] - sums[start + c],
        )
        records.append(code | (base_index + cut_index))
records.sort()

rows = []
counts = Counter()
for book, paragraph, text in read(cache):
    if book[:2] not in ("BB", "BH"):
        continue
    words = conjunctions(text).split()
    values = list(map(word_value, words))
    for i in range(len(words) - 3):
        fields = values[i : i + 4]
        if any(field <= 0 for field in fields):
            continue
        counts["targets_positive"] += 1
        if any(field > field_max for field in fields):
            continue
        counts["targets_encodable"] += 1
        code = key(*fields)
        lo = bisect_left(records, code)
        if lo == len(records) or records[lo] > code + index_mask:
            continue
        hi = bisect_right(records, code + index_mask, lo=lo)
        counts["matches"] += hi - lo
        target_words = words[i : i + 4]
        for record in records[lo:hi]:
            window, cut = divmod(record & index_mask, len(cuts))
            chapter, start = spans[window]
            window_positions = chapters[chapter][start : start + 9]
            span_words = [word for _, _, word in window_positions]
            a, b, c = cuts[cut]
            groups = [span_words[:a], span_words[a:b], span_words[b:c], span_words[c:]]
            if set(span_words).intersection(target_words) or any(
                "".join(group) == word for group, word in zip(groups, target_words)
            ):
                continue
            terminal = start + 9 == len(chapters[chapter])
            counts["strict"] += 1
            counts["strict_chapter_end"] += terminal
            counts["strict_BB00003"] += book == "BB00003"
            counts["strict_cut_234"] += (a, b, c) == (2, 3, 4)
            rows.append(
                (book, paragraph, i + 1, chapter, start + 1, cuts[cut], tuple(fields), terminal)
            )
with open(report, encoding="utf8") as f:
    ref = json.load(f)
t = ref["source"]
assert len(spans) == ref["sources"]["simple"]["starts"]
assert len(records) == ref["sources"]["simple"]["trials"]["all"]
assert (
    counts["targets_positive"]
    == counts["targets_encodable"]
    == sum(t["targets"][j]["eligible"] for j in ["BB", "BH"])
)
assert counts["matches"] == sum(
    t["simple"][j]["counts"]["all.all"]["pairs"] for j in ["BB", "BH"]
)
expected = []
for j in ("BB", "BH"):
    data = t["simple"][j]
    for z, cut, v, r, left, right, flags in data["observed"] + data["other_examples"]:
        if "strict" in flags:
            expected.append((*r, *z[:2], tuple(cut), tuple(v), "ending" in flags))
assert sorted(rows) == sorted(expected), (rows, expected)
print(len(spans), len(records), dict(counts))
