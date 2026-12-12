"""Pinned originals, historical spelling policy, and deterministic readers."""
from pathlib import Path
import sys
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / d) for d in ("fragments", "fourteen")]
from sample import records, normalize, paragraphs, split, lang, SNAPSHOT
from counts import abjad
from learn import train, encode

BOUNDED = (4, 7, 10, 19)
RULES = (0,) + BOUNDED + (106,)
OFFSET = 1140


def sources(folder):
    for pin, _, raw in records(folder):
        if split(pin) == 0:
            continue
        w = normalize(" ".join(paragraphs(raw))).split()
        if len(w) >= 475:
            yield pin, w


def tails(folder):
    for pin, w in sources(folder):
        segment = w[OFFSET:OFFSET+475]
        if len(segment) == 475 and lang(segment) != "-" and all(map(abjad,segment)):
            yield pin, lang(segment), segment


def distance(word, base):
    v = abjad(word)
    if not v:
        return None
    return 1+(v-1)%base if base else v


def trace(words, base, start=0, size=25):
    path = [start]
    while len(path) < size:
        d = distance(words[path[-1]],base)
        if d is None or path[-1] + d >= len(words):
            break
        path.append(path[-1] + d)
    return path


if __name__ == "__main__":
    from collections import Counter
    folder = Path(sys.argv[1])
    print(Counter((k[:2],c) for k,c,w in tails(folder)))
