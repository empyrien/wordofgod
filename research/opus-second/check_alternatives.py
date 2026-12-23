"""Independent, artificial tie and boundary checks of the two-path routines."""

from collections import Counter
from itertools import product
import random
from rivals import ranked_alternative
from verify import lexical
from rule import spans
from two_paths import two


def main():
    words = [
        "من",
        "في",
        "و",
        "تبين",
        "يبين",
        "يبينون",
        "تبيت",
        "نبيت",
        "يثبت",
        "تثبت",
        "بثيت",
        "ثبنت",
        "تبنت",
        "نثيت",
        "نثنت",
    ]
    r = random.Random(89281)
    counts = Counter()
    for repeat in range(1200):
        n = r.randrange(4, 10)
        score = [[r.randrange(-3, 4) if repeat % 5 else 0 for _ in words] for x in words]

        def gain(x, y):
            return score[x][y]

        source = [r.randrange(3 if i == 0 or i == n - 1 else 0, len(words)) for i in range(n)]
        choices = {}
        for w in source:
            group = [k for k in range(3, len(words)) if k != w]
            choices[w] = [w] + (r.sample(group, r.randint(1, 3)) if w >= 3 else [])
        rules = []
        for w in source:
            yes = [k for k in choices[w] if w != k and lexical(words[w], words[k])]
            no = [k for k in choices[w] if w != k and k not in yes]
            rules.append((w, w < 3, True, yes, no))
        paths = []
        for pattern in product(*[choices[w] for w in source]):
            if pattern[0] not in rules[0][3] or pattern[-1] not in rules[-1][3]:
                continue
            distinct = {w for i, w in enumerate(pattern) if w in rules[i][3]}
            if len(distinct) < 4:
                continue
            changed = [m != k for m, k in zip(source, pattern)]
            kept = "".join("x" if c else "-" for c, w in zip(changed, source) if w >= 3)
            if "---" in kept:
                continue
            total = sum(
                gain(x, y)
                for j, (x, y) in enumerate(zip(pattern, pattern[1:]))
                if changed[j] or changed[j + 1]
            )
            paths.append((-total, -sum(changed), tuple(words[x] for x in pattern)))
        paths.sort()
        original = spans(rules, gain, words)
        assert original == two(rules, gain, words)
        expected = [
            (-x["score"], -sum(x["changed"]), tuple(words[j] for j in x["words"])) for x in original
        ]
        assert paths[:2] == expected
        if original:
            got = ranked_alternative(original[0]["words"], source, words, choices, gain)
            assert [k for k in got if k] == expected
        counts[len(original)] += 1
    print(sum(counts.values()), "examples grouped by number of expected results up to two", dict(counts))


if __name__ == "__main__":
    main()
