"""Second implementation from an independent reader. Arguments simple.txt uthmani.txt.
The comparison target and spelling policy were supplied in advance.
"""

import sys
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

PATHS = dict(zip(["simple", "uthmani"], map(Path, sys.argv[1:])))
WEIGHTS = dict(
    zip(
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
        [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)],
    )
)
WEIGHTS["ء"] = 1
BASMALA = ("بسم", "الله", "الرحمن", "الرحيم")
NORMALIZE = str.maketrans("آأإٱىةؤئ", "اااايهوي")
TARGETS = list(permutations((254, 265, 51)))


def score(word, double):
    prior = total = 0
    for letter in word.translate(NORMALIZE):
        if letter in WEIGHTS:
            prior = WEIGHTS[letter]
            total += prior
        elif double and letter == "ّ":
            total += prior
    return total


def check(corpus, double):
    chapters = defaultdict(list)
    for line in PATHS[corpus].read_text(encoding="utf8").splitlines():
        if not line or not line[0].isdigit():
            continue
        chapter, verse, passage = line.split("|", 2)
        words = passage.split()
        start = 0
        if verse == "1" and chapter != "1":
            prefix = tuple(
                "".join(c for c in word.translate(NORMALIZE) if c in WEIGHTS)
                for word in words[:4]
            )
            if prefix == BASMALA:
                start = 4
        for index, word in enumerate(words[start:], 1):
            value = score(word, double)
            if value:
                chapters[chapter].append((verse, index, word, value))
    hits = defaultdict(Counter)
    windows = 0
    print(corpus, "double=", double, "words=", sum(map(len, chapters.values())))
    for chapter, words in chapters.items():
        for window in zip(words, words[1:], words[2:]):
            windows += 1
            values = tuple(word[-1] for word in window)
            for target in TARGETS:
                distance = max(abs(a - b) for a, b in zip(values, target))
                if distance <= 5:
                    hits[target][distance] += 1
                    print(target, "distance=", distance, "chapter=", chapter, window)
    print("windows=", windows)
    for target in TARGETS:
        print(target, [sum(hits[target][i] for i in range(t + 1)) for t in range(6)])

    assert windows == {"simple": 77572, "uthmani": 77205}[corpus]
    if not double:
        assert hits[TARGETS[0]] == Counter({2: 1})
        assert not any(hits[v] for v in TARGETS[1:])
    else:
        assert hits[(265, 51, 254)] == Counter({2: 1})
        assert hits[(51, 265, 254)] == Counter({5: 1})
        assert sum(sum(g.values()) for g in hits.values()) == 2


if __name__ == "__main__":
    for edition, double in [("simple", False), ("uthmani", False), ("uthmani", True)]:
        check(edition, double)
