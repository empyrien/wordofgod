"""Check the inventory against the recorded collation and try the other Persian paragraphs."""

from collections import defaultdict
from pathlib import Path
import sys
from audit_positions import ALPHABET
from blind import pack, shuffled, string
from edits import expand
from patterns import small
from sample_texts import source_map, lang, paras, vocab, write, tag
from seven import BOOK, SOURCE

BRL = "d33e52a14c45dfc60b075820033d1aed919aa07f31f030f784280d9c68c89547"
PR03 = "c238078067508215a32bbd31e83d6dfee45fb575fdd0f18af479fa508b669645"


def family(words):
    separated = [words[0]]
    for term in words[1:]:
        assert term.startswith("و")
        separated.extend(["و", term[1:]])
    return [("joined", words), ("detached", separated)]


def run(raw, out, private):
    books = source_map(raw, {BOOK, SOURCE})
    f, v = vocab(raw)
    ends, s, _ = books[SOURCE]
    i = ends[225] + 61
    original = s[i : i + 9]
    assert i + 1 == 19483
    src = [f[q] for q in original]
    assert tag(" ".join(src)) == PR03
    instructions = tuple((small(v[k]), len(f[k])) for k in original)
    assert expand(instructions)[-1] == 99 and len(expand(instructions)) == 59
    witness = []
    for name, words in family(src[1:]):
        rows = [src[0]] + words
        values = [sum(ALPHABET[t] for t in word) for word in rows]
        parsed = tuple((small(value), len(term)) for term, value in zip(rows, values))
        if name == "joined":
            assert instructions == parsed
        witness.append(
            [
                name,
                len(rows),
                tag(" ".join(rows)),
                string(values),
                string(g for g, n in parsed),
                string(n for g, n in parsed),
                string(expand(parsed[:3])),
                string(expand(parsed[:9])),
            ]
        )
    assert sum(map(int, witness[0][3].split())) == sum(map(int, witness[1][3].split()))
    write(out, "seven-division", "version words sha256 amounts gaps widths opening ninth", witness)
    ends, w, _ = books[BOOK]
    trials = defaultdict(list)
    checks = []
    for paragraph, start, seq in paras(ends, w):
        norm = [f[q] for q in seq]
        if lang(norm) != "fa" or len(seq) < 99:
            continue
        code = tag(" ".join(norm))
        item = f"P{paragraph}"
        checks.append([item, paragraph, len(seq), start, code, int(paragraph != 27)])
        if paragraph == 27:
            assert code == BRL
            continue
        a = expand(instructions[:6])
        b = expand(instructions)
        assert len(a) == 38 and a == b[:38]
        random = shuffled(a, item) + shuffled(b[len(a) :], item + "end")
        for stage, n in [("transfershort", len(a)), ("transferlong", len(b))]:
            for arm, pos in [
                ("main", b),
                ("minus", tuple(i - 1 for i in b)),
                ("plus", tuple(i + 1 for i in b)),
                ("random", random),
                ("prose", tuple(range(b[0], b[0] + len(b)))),
            ]:
                assert min(pos) >= 1 and max(pos) <= len(seq)
                trials[stage].append((item, item, arm, BOOK, tuple(start + t for t in pos[:n])))
    assert [r[1] for r in checks] == [18, 21, 27, 28, 29]
    write(out, "seven-paragraphs", "item paragraph words offset sha256 test", checks)
    for name, cards in trials.items():
        pack(raw, out, private, name, cards, 4, books)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
