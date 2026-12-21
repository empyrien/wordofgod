"""Count consecutive complete quartets within a paragraph and surface frame."""

import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations
from four_calls import ROOTS, TERMS, remove, technical
from four_score import quartets
from number_lookup import write
from parallel_calls import USED, pairs
from verbs import rows

SYSTEMS = {
    "actions": ROOTS,
    "praise": ("سبح", "حمد", "وحد", "كبر"),
    "glorifications": ("سبح", "حمد", "هلل", "كبر"),
}
UTTERANCES = tuple(
    tuple(s.split())
    for s in (
        "سبحان الله",
        "الحمد لله",
        "لا اله الا الله",
        "الله اكبر",
    )
)


def frames(words, roots, strip):
    by_frame = defaultdict(list)
    for j, word in enumerate(words):
        w = remove(word) if strip else word
        found = [r for r in roots if r in w]
        if len(found) == 1 and w.count(found[0]) == 1:
            by_frame[tuple(w.split(found[0]))].append((j, roots.index(found[0])))
    return by_frame


def units(words, strip):
    hits = []
    for j, word in enumerate(words):
        first = remove(word) if strip else word
        for n, u in enumerate(UTTERANCES):
            if first == u[0] and words[j + 1 : j + len(u)] == u[1:]:
                hits.append((j, n))
    return {("", ""): hits}


def run(paths):
    counts = defaultdict(Counter)
    votes = defaultdict(Counter)
    seen = defaultdict(set)
    frame_sets = defaultdict(lambda: defaultdict(set))
    spans = defaultdict(lambda: defaultdict(set))
    frame_votes = defaultdict(Counter)
    seen_frames = defaultdict(set)
    terminology = []
    interlocking = defaultdict(Counter)
    examples = []
    known_blocks = {
        ("BB00231", 10): (4, 7),
        ("BB00308", 16): (67, 10),
        ("BB00103", 4): (17, 5),
    }
    known_checks = []
    for _, key, para, words in rows(*paths):
        cls = key[:2]
        if (key, para) in known_blocks:
            first, stride = known_blocks[key, para]
            blocks = [
                words[first - 1 + j * stride : first - 1 + (j + 1) * stride] for j in range(4)
            ]
            cells = [
                [i + 1 for i, w in enumerate(b) if root in w] for b, root in zip(blocks, ROOTS)
            ]
            baseline = blocks[1]
            matches = [
                sum(w.replace(ROOTS[1], root) == actual for w, actual in zip(baseline, block))
                for root, block in zip(ROOTS[2:], blocks[2:])
            ]
            known_checks.append([key, para, first, stride, cells, matches])
        if cls == "BH":
            hits = technical(words)
            for start, order in quartets(hits):
                group = next(j for j, (pos, _) in enumerate(hits) if pos == start - 1)
                pos = [p for p, _ in hits[group : group + 4]]
                terminology.append(
                    [
                        key,
                        para,
                        [p + 1 for p in pos],
                        [TERMS[n] for n in order],
                        [words[p] for p in pos],
                    ]
                )
        for name in (*SYSTEMS, "utterances"):
            for mode in ("literal", "strip"):
                tag = f"{cls}_{name}_{mode}"
                by = (
                    units(words, mode == "strip")
                    if name == "utterances"
                    else frames(words, SYSTEMS[name], mode == "strip")
                )
                found = []
                for frame, hits in by.items():
                    for j in range(len(hits) - 3):
                        window = hits[j : j + 4]
                        order = tuple(n for _, n in window)
                        if len(set(order)) == 4 and all(
                            b[0] - a[0] <= 20 for a, b in zip(window, window[1:])
                        ):
                            found.append((window[0][0], order, frame, window[-1][0]))
                for start, order, frame, end in sorted(found):
                    label = "".join(map(str, order))
                    counts[tag][label] += 1
                    if key not in seen[tag]:
                        votes[tag][label] += 1
                        seen[tag].add(key)
                    if frame not in seen_frames[tag]:
                        frame_votes[tag][label] += 1
                        seen_frames[tag].add(frame)
                    frame_sets[tag][label].add(frame)
                    spans[tag][label].add(
                        sha256(" ".join(words[start : end + 1]).encode()).digest()
                    )
        if not any("سبح" in w for w in words):
            continue
        for j, stride, middle, mask, joined, predictions in pairs(words):
            if len(mask) < 2:
                continue
            third = words[j + 2 * stride : j + 3 * stride] == predictions[0]
            fourth = words[j + 3 * stride : j + 4 * stride] == predictions[1]
            fifth = words[j + 4 * stride : j + 5 * stride] == predictions[2]
            tag = f"{cls}_{'known' if key in USED else 'other'}"
            interlocking[tag].update(
                n=1,
                third=third,
                fourth=fourth,
                both=third and fourth,
                fifth_after_both=third and fourth and fifth,
            )
            examples.append(
                [
                    key,
                    para,
                    j + 1,
                    stride,
                    middle,
                    [i + 1 for i in mask],
                    joined,
                    third,
                    fourth,
                    fifth,
                ]
            )
    labels = ["".join(p) for p in permutations("0123")]
    return dict(
        roots={**SYSTEMS, "utterances": UTTERANCES},
        order_labels=labels,
        counts={
            tag: dict(
                n=[counts[tag][n] for n in labels],
                first_work=[votes[tag][n] for n in labels],
                first_frame=[frame_votes[tag][n] for n in labels],
                frames=[len(frame_sets[tag][n]) for n in labels],
                spans=[len(spans[tag][n]) for n in labels],
            )
            for cls in ("BB", "BH", "AB", "IT")
            for name in (*SYSTEMS, "utterances")
            for mode in ("literal", "strip")
            for tag in [f"{cls}_{name}_{mode}"]
        },
        technical=terminology,
        interlocking=interlocking,
        blocks=examples,
        motivating_blocks=known_checks,
        excluded=sorted(USED),
        uniform_four_order=[1, 24],
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
