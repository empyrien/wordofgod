"""Invented texts for the checks. The words are rows of letters that mean nothing.

Their letters are never cut off as و, article, preposition or pronoun, and none of them is on a list of plan.md.
"""
from itertools import accumulate
import json
from pathlib import Path
import random

import fifth_stats as S

LETTERS = "درسصضطعغقحخجشزثذظ"
LANGUAGES = ("Ara", "Per", "mixed")
YANI, SAID = "يعني", "قال"
COMMON = 1000              # filler words. Each stands about once in 1,000 words, so none is telling in a long text


def word(n):
    """The invented word number n, of four letters or, from 83,521 on, of five."""
    size, out = 4 if n < len(LETTERS) ** 4 else 5, ""
    for _ in range(size):
        n, x = divmod(n, len(LETTERS))
        out += LETTERS[x]
    return out


FILLER = [word(n) for n in range(COMMON)]


def page(length, spots, draw, filler=FILLER):
    """Filler words with certain words at certain places, counted from 0."""
    out = [filler[draw.below(len(filler))] for _ in range(length)]
    for place, w in spots.items():
        out[place] = w
    return out


def record(pin, words, work=None, language="Ara"):
    """One record for Texts(). `words` may be one paragraph or a list of paragraphs."""
    text = [" ".join(p) for p in words] if words and isinstance(words[0], list) else [" ".join(words)]
    return pin, work or pin, language, list(enumerate(text, 1))


def formulas(number, draw, filler=FILLER):
    """Set formulas of 12 to 30 words with two or three places for a name (None)."""
    out = []
    for _ in range(number):
        out.append([filler[draw.below(len(filler))] for _ in range(12 + draw.below(19))])
        for _ in range(2 + draw.below(2)):
            out[-1][draw.below(len(out[-1]))] = None
    return out


def litany(length, draw, verses, names, said=.05):
    """Verses in which only a name changes, as in a book of divine names. A formula stands in rows of five to 24 verses,
    and a word of saying before one verse in twenty."""
    out = []
    while len(out) < length:
        verse = verses[draw.below(len(verses))]
        for _ in range(5 + draw.below(20)):
            name = names[draw.below(len(names))]
            out += [SAID] * (draw.random() < said) + [w or name for w in verse]
    return out[:length]


def glossary(words, pin="BH90000", length=60000):
    """A long record of another work that has every word once, so that the words can be telling.

    Its language is a class of its own, so that no plain window is taken from it.
    """
    step = length // (len(words) + 1)
    return record(pin, page(length, {step * (i + 1): w for i, w in enumerate(words)}, S.Draw("glossary", pin)),
                  language="other")


def write(path, records, aside=(), third=()):
    """Write a fixture for --fixture."""
    def rows(items):
        return [{"pin": p, "work": w, "language": l, "text": [t for _, t in text]} for p, w, l, text in items]
    Path(path).write_text(json.dumps({"invented": True, "aside": list(aside), "records": rows(records),
                                      "third": rows(third)}, ensure_ascii=False), encoding="utf-8")
    return path


# A library in which every stage has something to do

def library(works=70, short=48, ordered=True, carried=1, seed="library"):
    """(records, works set aside, third records). carried: how many of four next-line words an explanation has.

    Every work explains a sentence of its own, and the words of the sentence come back. In a plain part another
    sentence comes back in any order. Every second work quotes a sentence of the next. Pairs of works explain the
    same sentence without quoting it. Other pairs share words in their plain parts, one pair in ten in order.
    Short works are full of rare words, so that genuine sentences can be cut from them.

    If `ordered`, explained words come back in their order, half of the quoting texts read on in the source, and
    two in three of the pairs that explain one sentence have it in the same order. One such sentence stands whole
    in a third work and one among the works set aside. Otherwise every order is left to chance.
    """
    draw, spare, pages, out = S.Draw("invented", seed, works), [], [], []
    pool = iter(range(COMMON + 1000, len(LETTERS) ** 4))

    def fresh(n):
        found = [word(next(pool)) for _ in range(n)]
        spare.extend(found)
        return found

    def scatter(text, words, start, step, wobble=1, keep=True):
        """Set words `step` places apart, in their order or in any."""
        for i, w in enumerate(words if keep else draw.shuffle(list(words))):
            text[start + step * i + draw.below(wobble)] = w

    for k in range(works):
        text, own, other = page(1700, {}, draw), fresh(6), fresh(6)
        scatter(text, own, 600, 4)                       # within the 24 words before the explanation word
        text[624] = YANI
        scatter(text, own, 640, 62, keep=ordered)
        scatter(text, other, 815, 4)                     # within the 24 words before word 840, a plain place
        scatter(text, other, 860, 62, keep=False)
        pages.append(text)
    for n, shift in enumerate((5, 9)):                   # plain words that two works share
        for k in range(works):
            words = fresh(7)
            scatter(pages[k], words, 245 + 10 * n, 20, 5)
            scatter(pages[(k + shift) % works], words, 250 + 10 * n, 20, 5, keep=draw.random() < .1)
    for k in range(0, works - 1, 2):                     # work k quotes work k + 1
        sentence, before, after = [word(next(pool)) for _ in range(14)], page(40, {}, draw), page(40, {}, draw)
        new = fresh(8)
        scatter(before, new[:4], 5, 9)
        scatter(after, new[4:], 5, 9)
        pages[k + 1][100:194] = before + sentence + after
        pages[k][1250:1265] = [SAID] + sentence
        if k % 8 < 4:
            pages[k][1265] = YANI
            scatter(pages[k], new[4:4 + carried] if ordered else new[3:5], 1340, 30)   # or one word of each line
    shared = []
    for k in range(0, works - 3, 4):                     # two works explain one sentence and do not quote it
        shared.append(fresh(7))
        scatter(pages[k], shared[-1], 632, 28, 6)
        scatter(pages[k + 2], shared[-1] if k % 12 != 8 else shared[-1][3:] + shared[-1][2::-1], 632, 28, 6, keep=ordered)
    for k, text in enumerate(pages):
        cut = 400 + draw.below(100)
        out.append(record("{}{:05d}".format("BH" if k % 4 else "BB", 100 + k), [text[:cut], text[cut:]], language=LANGUAGES[k % 3]))
    whole, aside = page(400, {}, draw), page(900, {300: YANI}, draw)
    scatter(whole, shared[0], 200, 4)
    scatter(aside, shared[1], 500, 5)
    out += [record("BH00090", whole), record("BH00091", page(300, {}, draw), work="BH00090"),
            record("BB00003", aside), record("BH00005", page(700, {250: YANI}, draw), work="BB00003")]
    for k in range(short):
        text = page(150, {}, draw)
        for i in range(0, 150, 2 + k % 2):
            text[i] = fresh(1)[0]
        out.append(record("{}{:05d}".format("BB" if k % 4 else "BH", 5000 + k), [text[:70] + ["."] + text[70:90], text[90:]],
                          language=LANGUAGES[k % 3]))
    third = [record("AB{:05d}".format(k + 1), page(900, {300: YANI, 280: spare[k], 290: spare[k + 9], 330: spare[k],
                                                         420: spare[k + 9]}, draw)) for k in range(4)]
    for author, records in (("BH", out), ("BB", out), ("AB", third)):    # every word once more, in texts that make it rare
        records.append(glossary(spare, author + "90000", 20 * len(spare)))
    return out, ("BB00003",), third


# A library of the real size, for the timing trial

def full_size(seed=5, authors=(("BB", 651, 1639670), ("BH", 11661, 4516307))):
    """Yield as many records and words as the archives have. Word frequencies fall as in ordinary prose, each work has its
    own favourite words and two of 300 subjects that others share, and stock phrases, verses and explanation
    words are strewn in generously. Shared subjects are what makes test 3 slow. What makes quotations slow are
    sentences that stand in very many places: one verse is quoted in about 1,200 records, and three closing formulas
    stand in about 1,000 records each. The four longest records of the first author begin with litanies of 10,000 to
    80,000 words, made of the same verses, which share millions of runs."""
    rnd, draw = random.Random(seed), S.Draw("full size", seed)
    types = 160000
    names = [word(n) for n in range(types)]
    weights = list(accumulate(1 / (n + 2.7) for n in range(types)))
    phrases = [rnd.choices(names, cum_weights=weights, k=rnd.randint(7, 20)) for _ in range(3000)]
    verses = [rnd.choices(names, cum_weights=weights, k=rnd.randint(12, 40)) for _ in range(3000)]
    subjects = [[names[rnd.randrange(1500, 40000)] for _ in range(120)] for _ in range(300)]
    marks = ["يعني", "معناه", "معنى آن", "المراد به", "مقصود از", "معنى", "تفسير", "تأويل"]
    famous, closings = ([rnd.choices(names, cum_weights=weights, k=20) for _ in range(3)] for _ in range(2))
    for author, number, total in authors:
        sizes = [rnd.paretovariate(1.1) for _ in range(number)]
        big = sum(sizes)
        sizes = [max(20, int(total * s / big)) for s in sizes]
        sizes[0] += max(0, total - sum(sizes))
        litanies = {}
        if author == "BB":
            verses_ = formulas(20, draw, names[:COMMON])
            for k, length in zip(sorted(range(number), key=lambda k: -sizes[k]), (80000, 40000, 20000, 10000)):
                litanies[k] = litany(min(length, sizes[k]), draw, verses_, names[3000:3361])
        for k, size in enumerate(sizes):
            text = rnd.choices(names, cum_weights=weights, k=size)
            topic = rnd.choices(names, cum_weights=weights, k=max(10, size // 25))
            for _ in range(size // 5):
                text[rnd.randrange(size)] = topic[rnd.randrange(len(topic))]
            about = subjects[rnd.randrange(300)] + subjects[rnd.randrange(300)]
            for _ in range(size // 6):
                text[rnd.randrange(size)] = about[rnd.randrange(len(about))]
            for _ in range(size // 150):                 # formulas
                run = phrases[rnd.randrange(len(phrases))]
                at = rnd.randrange(size)
                text[at:at + len(run)] = run
            for _ in range(size // 400):                 # verses, mostly after a word of saying
                run = verses[rnd.randrange(len(verses))]
                at = rnd.randrange(size)
                text[at:at + len(run) + 1] = ([SAID] if rnd.random() < 0.8 else []) + run
            for _ in range(size // 700 + (rnd.random() < size % 700 / 700)):
                text[rnd.randrange(len(text))] = marks[rnd.randrange(len(marks))]
            if size > 60:
                u = rnd.random()
                if u < .14:                              # the first verse in one record of ten, the others in one of fifty
                    at = rnd.randrange(size - 25)
                    text[at:at + 21] = [SAID] + famous[0 if u < .1 else 1 if u < .12 else 2]
                if rnd.random() < .25:
                    text[size - 20:size] = closings[rnd.randrange(3)]
            text[:len(litanies.get(k, ()))] = litanies.get(k, ())
            text = " ".join(text[:size]).split()[:size]
            cuts = [text[i:i + 120] for i in range(0, len(text), 120)]
            yield record("{}{:05d}".format(author, k + 1), cuts, language=LANGUAGES[k % 3])
