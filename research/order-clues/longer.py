"""Score the fixed word offsets and enumerate opening-action sequences."""

import sys
import re
from collections import Counter, defaultdict
from itertools import permutations
from nine_frame import ADDRESSES, books, form
from number_lookup import write

OPEN = ("عبد", "سجد", "قنت")
HUMILITY = ("خشع", "خضع")
NEXT = ("رجو", "ذكر", "شكر")
ROOTS = (*OPEN, *HUMILITY, *NEXT)
RX = re.compile("|".join(ROOTS))
EXPECTED = {12: "نقنت", 24: "نسبح", 36: "نستعين"}


def root_hits(words, mode):
    for j, raw in enumerate(words):
        word = raw[1:] if mode == "strip" and raw.startswith("و") else raw
        if mode == "morphology":
            found = RX.findall(word)
            if len(found) == 1:
                root = found[0]
                left, right = word.split(root)
                yield (left, right), j, root
        elif form(word) and word[1:] in ROOTS:
            yield ("ن", ""), j, word[1:]


def adjacent_in_order(words, mode):
    by = defaultdict(list)
    for frame, j, root in root_hits(words, mode):
        by[frame].append((j, root))
    for frame, entries in by.items():
        for p, (first, root) in enumerate(entries):
            if root != OPEN[0]:
                continue
            near = [first]
            labels = [root]
            for j, label in entries[p + 1 : p + 8]:
                if j - near[-1] > 20:
                    break
                near.append(j)
                labels.append(label)
            if tuple(labels[:2]) == OPEN[:2]:
                yield frame, near, tuple(labels)


def inspect(words, at, i):
    offsets = (0, 6, 12, 18, 24, 30, 36)
    data = []
    for offset in offsets:
        j = i + offset
        if j < len(words):
            data.append(
                [
                    offset,
                    at(j),
                    words[j - 1],
                    words[j],
                    words[j - 1] in ADDRESSES,
                    EXPECTED.get(offset),
                ]
            )
    flexible = []
    for offset in offsets[:-1]:
        j = i + offset
        q = next((q for q in range(j + 1, min(j + 21, len(words))) if form(words[q])), None)
        flexible.append([offset, None if q is None else [at(q), q - j, words[q]]])
    first = words[i - 1 : i + 5]
    second = words[i + 5 : i + 11]
    repeated = [j for j, (a, b) in enumerate(zip(first, second)) if a == b]
    repeat_score = []
    for offset in offsets[2:]:
        start = i + offset - 1
        repeat_score.append(
            [
                offset,
                sum(start + j < len(words) and first[j] == words[start + j] for j in repeated),
                len(repeated),
            ]
        )
    return dict(
        fixed=data,
        flexible=flexible,
        repeated_slots=[j + 1 for j in repeated],
        repeats=repeat_score,
        end_alternatives=["نسئل", "نكبر"],
    )


def run(paths):
    counts = defaultdict(Counter)
    matches = []
    fixed = None
    break_test = None
    traditional = []
    for key, words, at in books(paths):
        for mode in ("literal", "strip", "morphology"):
            tally = counts[f"{key[:2]}_{mode}"]
            for frame, pos, labels in adjacent_in_order(words, mode):
                tally["first_two"] += 1
                if labels[:3] != OPEN:
                    continue
                tally["first_three"] += 1
                if labels[3:5] not in tuple(permutations(HUMILITY)):
                    continue
                tally["first_five"] += 1
                tail = " ".join(labels[5:8])
                tally["tail:" + tail] += 1
                matches.append([key, mode, frame, [at(j) for j in pos], [words[j] for j in pos]])
        if key not in {"BB00004", "BB00003", "IT01", "IT08"}:
            continue
        for i, word in enumerate(words):
            para, token = at(i)
            if (key, para, token) == ("BB00004", 322, 72):
                assert word == "نعبد"
                fixed = inspect(words, at, i)
            elif (key, para, token) == ("BB00003", 1794, 23):
                assert word in ADDRESSES or word == "نعبد"
                limit = min(i + 21, len(words))
                later = [
                    (j - i, at(j), words[j])
                    for j in range(i + 1, limit)
                    if words[j] in (*ADDRESSES, "نقنت", "نرجو")
                ]
                before_new = []
                for hit in later:
                    if hit[2] in ADDRESSES:
                        break
                    before_new.append(hit[2])
                break_test = dict(
                    start=[para, token, word], hits=later, succeeds=before_new == ["نقنت", "نرجو"]
                )
            elif (key, para) in {("IT01", 763), ("IT08", 2513)} and word in ADDRESSES:
                traditional.append([key, para, token, words[i : i + 2]])
    assert fixed is not None and break_test is not None
    return dict(
        fixed=fixed,
        break_test=break_test,
        traditional=traditional,
        counts=counts,
        matches=matches,
        roots=ROOTS,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
