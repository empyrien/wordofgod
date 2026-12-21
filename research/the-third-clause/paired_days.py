"""Separate the published doublets from PI and compare the fixed day-three reading."""

from pathlib import Path
import sys
from scan import HERE, inv, tokens

# Manual reading of the beginnings of each pair in Browne 1892 p. 473,
# Arabic lines 5–10. See the linked page for the printed words.
PRINT = (
    ("يظهره من", "يظهره من"),
    ("يظهر من", "يظهر من"),
    ("يظهر من", "يظهر من"),
    ("يظهر من", "يظهر من"),
)
FORECAST = "و في يوم من يظهر من بعد بعد بعد من يظهره الله"


def check(collection):
    text = next(inv.records(collection, "BB00063"))[2]
    words = tokens(inv.paragraphs(text)[11])[1]
    runs = []
    for j, w in enumerate(words):
        if w != "بعد" or (j and words[j - 1] == w):
            continue
        n = 1
        while j + n < len(words) and words[j + n] == "بعد":
            n += 1
        if words[j + n : j + n + 3] == ("من", "يظهره", "الله"):
            runs.append((j, n))
    assert [n for j, n in runs] == [1, 1, 2, 2, 3, 3, 4, 4]
    assembled = []
    for idx, (j, n) in enumerate(runs):
        lead = "و في يوم من" if idx % 2 == 0 else "من"
        start = j - 1
        while (
            words[start] != "من"
            or start == j - 1
            and words[start - 1] in ("يظهره", "يظهر")
            and words[start - 2] == "من"
        ):
            start -= 1
        if idx % 2 == 0:
            assert words[start - 3 : start] == ("و", "في", "يوم")
        prefix = " ".join(words[start + 1 : j])
        printed = PRINT[n - 1][idx % 2]
        assembled.append(" ".join([lead, printed, *words[j : j + n + 3]]))
        assert (prefix != printed) == (idx == 4)
        print(n, "day" if idx % 2 == 0 else "figure", prefix or "—", "/", printed)
    assert assembled[4] == FORECAST
    print("The forecast matches Browne's printed day with three repetitions.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
