"""Turn the pinned collection into the flat arrays that scan.c reads.

Run: python3 -B prepare.py COLLECTION WORKDIR
WORKDIR gets corpus.bin and vocab.txt. They hold the source text, so keep WORKDIR outside the repository.
"""

from array import array
from hashlib import sha256
from pathlib import Path
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "acrostics"))
sys.path.insert(0, str(HERE.parent / "all-records"))
from streams import CODE  # the one spelling of the acrostic study: 28 letters
from inclusion import GROUPS, assert_separate
import inventory as inv

FOLDS = 5
PERSIAN = set("که از در را این است بود شد شده نموده می آنچه چه بر هر نه اند باشد شود گشته لذا "
              "نمود فرمود کرد گفت خود ایشان جناب شما باید چنانچه".split())


def tokens(paragraph):
    """(letters, written form) of each word. Same letters and breaks as streams.words_of."""
    out, word, ink = [], [], []
    for char in unicodedata.normalize("NFKC", paragraph):
        if char in CODE:
            word.append(CODE[char])
            ink.append(char)
        elif char == "ء":
            ink.append(char)
        elif char == "ـ" or char in "‌‍" or unicodedata.category(char).startswith("M"):
            continue
        else:
            if word:
                out.append((bytes(word), "".join(ink)))
            word, ink = [], []
    if word:
        out.append((bytes(word), "".join(ink)))
    return out


def fold_of(pin):
    """Related texts share a group and so a fold."""
    return int(sha256(GROUPS[pin]["main"].encode()).hexdigest(), 16) % FOLDS


def verse_split(parts):
    """Finer units where the typed text marks verses, else None.

    Marks: a line break inside a paragraph, a star between spaces, or a full stop that is not part of an
    ellipsis. A text qualifies with at least 20 marks of one kind and a median unit of 3 to 60 words.
    """
    marks = {"line": r"\n", "star": r"(?<=\s)\*(?=\s)", "stop": r"(?<![.\s])\s?\.(?!\s*\.)"}
    best = None
    for name, pattern in marks.items():
        units = [u for p in parts for u in re.split(pattern, p)]
        extra = len(units) - len(parts)
        sizes = sorted(len(tokens(u)) for u in units if tokens(u))
        if extra >= 20 and sizes and 3 <= sizes[len(sizes) // 2] <= 60 and (not best or extra > best[0]):
            best = extra, name, units
    return best


def main():
    collection, work = Path(sys.argv[1]), Path(sys.argv[2])
    work.mkdir(parents=True, exist_ok=True)
    vocab, inks = {}, {}
    words, forms = array("i"), array("i")
    text_start, para_start, verse_start = array("i", [0]), array("i", [0]), array("i")
    text_para, text_verse = array("i", [0]), array("i", [0])
    fold, author, pins, persian, groups = array("i"), array("i"), [], array("i"), []
    verse_kinds = []
    for pin, _, raw in sorted(inv.records(collection)):
        parts = inv.paragraphs(raw)
        toks = [t for t in (tokens(p) for p in parts) if t]
        if not toks:
            continue
        for t in toks:
            hits = 0
            for letters, ink in t:
                words.append(vocab.setdefault(letters, len(vocab)))
                forms.append(inks.setdefault(ink, len(inks)))
                hits += ink.replace("ي", "ی").replace("ك", "ک") in PERSIAN
            para_start.append(len(words))
            persian.append(round(1000 * hits / len(t)))
        verses = verse_split(parts)
        if verses:
            verse_kinds.append((pin, verses[1], verses[0]))
            at = text_start[-1]
            verse_start.append(at)  # a text with k verses has k + 1 cuts
            for unit in verses[2]:
                n = len(tokens(unit))
                if n:
                    at += n
                    verse_start.append(at)
            assert at == len(words), pin
        text_start.append(len(words))
        text_para.append(len(para_start) - 1)
        text_verse.append(len(verse_start))
        fold.append(fold_of(pin))
        author.append(0 if pin.startswith("BB") else 1)
        groups.append(GROUPS[pin]["main"])
        pins.append(pin)
    for f in range(FOLDS):
        assert_separate([p for p, g in zip(pins, fold) if g == f], [p for p, g in zip(pins, fold) if g != f])
    verse_start.append(0)
    spell, at = array("B"), array("i", [0])
    for letters in vocab:
        spell.extend(letters)
        at.append(len(spell))
    group_ids = {g: i for i, g in enumerate(dict.fromkeys(groups))}
    head = array("i", [len(pins), len(words), len(vocab), len(para_start) - 1, len(verse_start) - 1, len(spell)])
    with open(work / "corpus.bin", "wb") as f:
        for a in (head, words, forms, text_start, text_para, para_start, persian, text_verse, verse_start,
                  fold, author, array("i", (group_ids[g] for g in groups)), at, spell):
            a.tofile(f)
    (work / "vocab.txt").write_text("\n".join(inks) + "\n", encoding="utf-8")
    (work / "pins.txt").write_text("\n".join(pins) + "\n", encoding="utf-8")
    print(len(pins), "texts", len(words), "words", len(vocab), "spellings", len(para_start) - 1, "paragraphs")
    print("verse-marked", len(verse_kinds), verse_kinds)
    for f in range(FOLDS):
        n = [sum(text_start[i + 1] - text_start[i] for i in range(len(pins)) if fold[i] == f and author[i] == a)
             for a in (0, 1)]
        print("fold", f, "texts", sum(g == f for g in fold), "words by author", n)


if __name__ == "__main__":
    main()
