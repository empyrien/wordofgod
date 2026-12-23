"""Checks of study.py and packet.py on invented words, in memory. Reads no archive and writes no file.

  python3 -B research/opus-third/check.py            every check
  python3 -B research/opus-third/check.py --timing   one build of an invented collection of full size

Every text here is made up from random numbers or from an English speech whose words are
replaced one for one by invented Arabic-letter words. The label files of the project are read only where a check says so.
"""
import argparse
import csv
import io
import json
import random
import re
import sys
import time
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import packet  # noqa: E402
import study  # noqa: E402

LETTERS = "بتجحدرسصطعفقكلمن"
OMIT = " … "


def word(n):
    """Invented word n: three letters or more, none that matching folds, never an opening waw."""
    n, out = n + 256, []
    while n:
        out.append(LETTERS[n % 16])
        n //= 16
    return "".join(out)


class Lexicon(dict):
    """An invented word for every English word, the same one each time."""

    def __missing__(self, key):
        self[key] = word(70000 + len(self))
        return self[key]

    def __call__(self, text):
        return [self[w] for w in re.findall("[a-z]+", text.lower())]


SAY = Lexicon()


def readings(texts):
    """What inclusion.readings yields, from {pin: (family, runs of words)}. Runs are parted by an omission."""
    return [(pin, family, [(1, OMIT.join(" ".join(run) for run in runs))]) for pin, (family, runs) in texts.items()]


def corpus_of(texts):
    return study.Corpus(readings(texts))


def equal(got, wanted, what):
    if got != wanted:
        raise AssertionError(f"{what}\n  got    {got!r}\n  wanted {wanted!r}")


def true(claim, what):
    if not claim:
        raise AssertionError(what)


# ---- the rule once more, as plainly as possible, sharing no code with study.Graph ----

class Plain:
    """texts: {pin: (family, [runs])}. A family is left out by leaving its texts out, and everything is made anew."""

    def __init__(self, texts, k=7):
        self.k, self.texts, self.tables, self.memo = k, dict(sorted(texts.items())), {}, {}
        self.at = {}
        for pin, (_, runs) in self.texts.items():
            for n, run in enumerate(runs):
                for i in range(len(run) - k + 1):
                    self.at.setdefault(tuple(run[i:i + k]), []).append((pin, n, i))

    def who(self, string):
        """{family: lowest text} of the texts that have these words in a row."""
        size = len(string)
        if size not in self.tables:
            table = self.tables[size] = {}
            for pin, (family, runs) in self.texts.items():
                for run in runs:
                    for i in range(len(run) - size + 1):
                        table.setdefault(tuple(run[i:i + size]), {}).setdefault(family, pin)
        return self.tables[size].get(tuple(string), {})

    def beside(self, c, size, forward):
        out = set()
        for pin, n, i in self.at.get(c, ()):
            run = self.texts[pin][1][n]
            some = run[i + self.k:i + self.k + size] if forward else run[max(0, i - size):i]
            if len(some) == size:
                out.add(tuple(some))
        return out

    def choose(self, c, forward):
        """('step', word), ('stop', reason) or ('fork', [(word, families, ways), ...])"""
        whole = (lambda d: c + d) if forward else (lambda d: d + c)
        new = (lambda d: d[0]) if forward else (lambda d: d[-1])
        if len(self.who(c)) > 24:
            return "stop", "stock"
        words = {d[0] for d in self.beside(c, 1, forward) if len(self.who(whole(d))) >= 2}
        if not words:
            return "stop", "nothing"
        if len(words) == 1:
            return "step", words.pop()
        ways = {}
        for d in self.beside(c, 10, forward):
            if len(self.who(whole(d))) >= 2:
                ways.setdefault(new(d), []).append(d)
        if not ways:
            return "stop", "short"

        def strength(w):
            who = {}
            for d in ways[w]:
                for f, pin in self.who(whole(d)).items():
                    who[f] = min(pin, who.get(f, pin))
            return -len(who), min(who.values()), w, frozenset(who)

        def alike(v, w):
            triples = [{d[i:i + 3] for d in ways[x] for i in range(8)} for x in (v, w)]
            return bool(triples[0] & triples[1])

        passages = [{w} for w in ways]
        for v, w in combinations(sorted(ways), 2):
            one, two = (next(p for p in passages if x in p) for x in (v, w))
            if one is not two and alike(v, w):
                passages.remove(two)
                one |= two
        best = sorted(min(strength(w) for w in p) for p in passages)
        if len(best) == 1:
            return "step", best[0][2]
        return "fork", [(w, who, ways[w]) for _, _, w, who in best]

    def read(self, c, forward):
        if (c, forward) not in self.memo:
            self.memo[c, forward] = self.choose(c, forward)
        return self.memo[c, forward]

    def passages(self):
        link = {}
        for c in self.at:
            kind, w = self.read(c, True)
            if kind == "step" and self.read(c[1:] + (w,), False) == ("step", c[0]):
                link[c] = c[1:] + (w,)
        for c in sorted(set(link) - set(link.values())):
            words = list(c)
            while c in link:
                c = link[c]
                words.append(c[-1])
            yield words

    def stretches(self, words):
        out = []
        for pin, (_, runs) in self.texts.items():
            for n, run in enumerate(runs):
                for i in range(len(run)):
                    for a in range(len(words)):
                        if run[i] != words[a] or (i and a and run[i - 1] == words[a - 1]):
                            continue
                        size = 0
                        while i + size < len(run) and a + size < len(words) and run[i + size] == words[a + size]:
                            size += 1
                        if size > self.k:
                            out.append((a, a + size - 1, pin, (n, i)))
        return out

    def made(self):
        """Every join as (words across, overlap, left text, right text, words of the two sides)."""
        for words in self.passages():
            found = self.stretches(words)
            now = min((s for s in found if s[0] == 0), key=lambda s: (-s[1], s[2], s[3]))
            while now[1] < len(words) - 1:
                then = min((s for s in found if s[0] <= now[1] - self.k + 1 and s[1] > now[1]),
                           key=lambda s: (-s[1], s[2], s[3]))
                a1, b1, a2, b2 = now[0], now[1], then[0], then[1]
                if self.texts[now[2]][0] != self.texts[then[2]][0] and min(a2 - a1, b2 - b1) >= 4:
                    yield tuple(words[a2 - 4:b1 + 5]), b1 - a2 + 1, now[2], then[2], (a2 - a1, b2 - b1)
                now = then

    def holders(self, across):
        """Tries every run of every text. study.has is checked on its own against plain_has."""
        size = len(across) - 8
        return {pin for pin, (_, runs) in self.texts.items()
                if any(study.has(run, across[:4], across[4:4 + size], across[4 + size:]) for run in runs)}

    def false(self):
        """The two crossings of every fork, reading on and back, for the strongest pair of ways that makes one."""
        out = set()
        for forward in (True, False):
            for c in self.at:
                kind, ways = self.read(c, forward)
                for across, size in self.crossings(c, forward, ways) if kind == "fork" else ():
                    if not self.holders(across):
                        out.add((across, size))
        return out

    def crossings(self, c, forward, ways):
        good = lambda s: len(s) == self.k + 1 and len(self.who(s)) >= 2 and max(
            len(self.who(s[:-1])), len(self.who(s[1:]))) <= 24
        going = []
        for _, _, runs in ways:
            rows = []
            for pin, n, i in self.at[c]:
                run, lead, go = self.texts[pin][1][n], 0, 0
                if tuple(run[i + self.k:i + self.k + 10] if forward else run[max(0, i - 10):i]) not in runs:
                    continue
                while i - lead - 1 >= 0 and good(tuple(run[i - lead - 1:i - lead + self.k])):
                    lead += 1
                while good(tuple(run[i + go:i + go + self.k + 1])):
                    go += 1
                rows.append((lead, go, pin, n, i))
            going.append(rows)

        def cross(first, second):
            lead, _, left, n, i = min(first, key=lambda r: (-r[0], r[2:]))
            _, go, right, m, j = min(second, key=lambda r: (-r[1], r[2:]))
            a, b, before, after = self.texts[left][1][n], self.texts[right][1][m], 0, self.k
            while before < min(i, j) and a[i - before - 1] == b[j - before - 1]:
                before += 1
            while a[i + after:i + after + 1] and a[i + after:i + after + 1] == b[j + after:j + after + 1]:
                after += 1
            if lead - before >= 4 and go - (after - self.k) >= 4:
                yield tuple(a[i - before - 4:i + after]) + tuple(b[j + after:j + after + 4]), before + after

        for y in range(len(ways)):
            for x in range(y):
                a = [r for r in going[x] if self.texts[r[2]][0] in ways[x][1] - ways[y][1]]
                b = [r for r in going[y] if self.texts[r[2]][0] in ways[y][1] - ways[x][1]]
                if min(len({self.texts[r[2]][0] for r in some}) for some in (a, b)) >= 2:
                    made = [*cross(a, b), *cross(b, a)]
                    if made:
                        return made
        return []


# ---- invented collections ----

def invented(seed, families=36, doubled=5, everyday=300):
    """Texts that quote invented passages at different lengths, with everything the rule must handle.

    Passages share set phrases (forks), have second wordings used by several texts (variants,
    and every third passage has a word that nearly half its texts write in another way), one
    runs in a circle, one phrase stands in more than 24 families, and some texts quote with a
    change every sixth word, so that they have joins without a long unbroken run.
    """
    rng, count = random.Random(seed), iter(range(100000))
    fresh = lambda n: [word(next(count)) for _ in range(n)]
    common = fresh(everyday)
    phrases = [fresh(rng.randint(7, 12)) for _ in range(3)]
    passages = []
    for _ in range((12, 22, 26, 30)[seed % 4]):
        p = fresh(rng.randint(34, 60))
        if rng.random() < 0.6:
            at = rng.randint(9, len(p) - 9)
            p[at:at] = rng.choice(phrases)
        passages.append(p)
    ring = fresh(9)
    passages.append(ring * 4)
    stock, second = fresh(9), {}
    split = {n: len(p) // 2 for n, p in enumerate(passages) if n % 3 == 1}    # one word that texts write in two ways
    texts = {}
    for f in range(families):
        label = None
        for _ in range(2 if f < doubled else 1):
            pin = f"{'BB' if f % 3 == 0 else 'BH'}{len(texts) + 1:05d}"
            label = label or pin
            runs = [[]]
            for _ in range(rng.randint(3, 8)):
                runs[-1] += rng.choices(common, k=rng.randint(3, 12))
                if rng.random() < 0.4:
                    runs[-1] += stock + (fresh(2) if rng.random() < 0.5 else [])
                    runs[-1] += rng.choices(common, k=2)
                n = rng.randrange(len(passages))
                p = passages[n]
                loose = rng.random() < 0.15
                size = min(len(p), rng.choice((30, 46, 80) if loose else (15, 17, 19, 21, 22, 23, 24, 25, 26, 34)))
                first = rng.randint(0, len(p) - size)
                for i in range(first, first + size):
                    chance = rng.random()
                    if loose and i % 6 == 3:
                        runs[-1] += rng.choice(([], fresh(1), [p[i]] + fresh(1)))
                    elif chance < (0.45 if split.get(n) == i else 0.025):
                        runs[-1].append(second.setdefault((n, i), word(next(count))))
                    elif chance < 0.035:
                        pass
                    elif chance < 0.045:
                        runs[-1] += [p[i]] + rng.choices(common, k=1)
                    else:
                        runs[-1].append(p[i])
                if rng.random() < 0.1:
                    runs.append([])
            texts[pin] = (label, runs)
    return texts


def summary(corpus, build):
    """The joins of a study.Build in the form of Plain.made, by kind."""
    out = {kind: set() for kind in ("new", "held", "known", "false")}
    for made in build.made:
        j = made.join
        words = tuple(corpus.names[x] for x in j.words)
        row = (words, j.overlap, corpus.pins[corpus.rec_at[j.left[0]]], corpus.pins[corpus.rec_at[j.right[0]]],
               (j.left[1] - j.left[0], j.right[2] - j.right[1]))
        out[made.kind].add((words, j.overlap) if made.kind == "false" else
                           row + ((corpus.family_names[made.without],) if made.kind == "known" else ()))
    return out


# ---- checks of the words ----

def check_words():
    """Matching words, written words, positions, flags and what ends a run."""
    kept = [  # written, matching form, flags
        ("كتاب", "كتاب", ""), ("والأرض", "الارض", "wn"), ("و", "", "W"), ("وه", "وه", ""), ("وهو", "هو", "w"),
        ("رحمة", "رحمه", "f"), ("مؤمن", "مومن", "f"), ("گفت", "كفت", "f"), ("ء", "", "fh"), ("شيء", "شي", "f"),
        ("کِتابٌ", "كتاب", "nm"), ("كـتاب", "كتاب", "m"), ("می‌شود", "ميشود", "nm"), ("اللّه", "الله", "m"),
        ("«كتاب»،", "كتاب", "c"), ("ﷲ", "الله", "n"), ("انتهى", "", "nE"), ("انتهی", "", "nE"), ("وانتهى", "انتهي", "wn"),
        # A folded ؤ is no opening waw. But if folding leaves only a waw, the word is a lone waw, and f and W tell.
        ("ؤ", "", "fW"), ("ؤء", "", "fW"), ("وء", "", "fW"), ("ؤمن", "ومن", "f"), ("وؤمن", "ومن", "wf"), ("ومن", "من", "w"), ("ؤو", "وو", "f")]
    for form, key, flags in kept:
        words = study.spell(form)
        equal([w.key for w in words], [key], f"matching form of {form}")
        equal(sorted(words[0].flags), sorted(flags), f"flags of {form}")
    equal([w.written for w in study.spell("قل،ثم(هو)")], ["قل", "ثم", "هو"], "one chunk, three words")
    odd = "قُلْ هُوَ ٱللَّهُ أَحَدٌ ﴿١﴾ مرآةٔ سمآء و الارض 19 می‌رود ﻻ إله… الا...هو [..] ـ ‌ آ‌ن کۀ ٱلْكِتَٰب، abc ء و ء"
    equal([w.normal for w in study.words_of(odd) if w], study.normalize(odd).split(), "words agree with normalize")
    # A run crosses a paragraph and a lone waw, and ends at an omission, the closing word and the end of a text.
    a, b, c, d, e = (word(n) for n in range(5))
    corpus = study.Corpus([("BH00002", "BH00002", [(1, f"{a} و {b}"), (2, f"{c} ء {d}… {e} انتهى و{a}"), (3, "19 -")]),
                           ("BB00001", "BB00001", [(1, a)])])
    names = [corpus.names[x] or "/" for x in corpus.ids]
    equal(names, [a, "/", a, b, c, d, "/", e, "/", a, "/"], "tokens and breaks")
    equal(corpus.words, [1, 9], "words as the published index counts them")
    equal(corpus.place(3), ["BH00002", 1, 3], "place of a word after a lone waw")
    rows = [(n, w, x.written, x.flags) for n, w, x in corpus.written(3, 5)]
    equal(rows, [(1, 2, "و", "Wa"), (1, 3, b, ""), (2, 1, c, ""), (2, 2, "ء", "fhb"), (2, 3, d, "")], "every written word")
    equal([x.written for _, _, x in corpus.written(2, 4)], [a, "و", b, c, "ء"], "a lone hamza stays with the word before it")
    true(study.language(study.spell("كتاب")) == "Arabic", "Arabic")
    for form in ("که", "گل", "وپسر", "اگر"):
        true(study.language(study.spell(form)) == "Persian", f"{form} is Persian")
    true(study.language(study.spell("آن")) == "Arabic", "ān is left out of the list")
    equal([study.language_detail(study.spell(x)) for x in ("به", "که", "كتاب")], ["only bih", "Persian", "Arabic"], "the finer label")
    true(study.language(study.spell("به")) == "Persian", "the plan's list counts bih")


def plainly(paragraphs):
    """The runs of a text worked out on a plain list. Shares only `normalize` with study.py.

    Returns ([[(place of a matching word, places of all words that belong to it, itself included), ...], ...],
    places of the words that belong to none, places of closing words). A place is (paragraph,
    word number). Every word left out looks for its host by itself: a hamza goes back to the
    nearest matching word if nothing but hamzas stands between them. Whatever does not go back
    goes on to the next matching word of its run, if there is one.
    """
    runs, closing = [[]], []
    for n, text in enumerate(paragraphs, 1):
        w = 0
        for bit in re.split(r"(\.{3,}|…)", text):
            if re.fullmatch(r"\.{3,}|…", bit):
                runs.append([])
                continue
            for form in study.normalize(bit).split():
                w += 1
                bare = form.replace("ء", "").replace("ؤ", "و")
                if form == "انتهي":
                    closing.append((n, w))
                    runs.append([])
                else:
                    runs[-1].append(((n, w), "h" if not bare else "W" if bare == "و" else "word"))
    out, nobody = [], []
    for run in runs:
        words = [i for i, (_, kind) in enumerate(run) if kind == "word"]
        units = {i: [] for i in words}
        for i, (place, kind) in enumerate(run):
            before, after = max((j for j in words if j <= i), default=None), min((j for j in words if j > i), default=None)
            back = before is not None and all(kind == "h" for _, kind in run[before + 1:i + 1])
            host = before if back else after
            (nobody if host is None else units[host]).append(place)
        if words:
            out.append([(run[i][0], units[i]) for i in words])
    return out, nobody, closing


def check_boundaries():
    """Which written words belong to a matching word: never across a break, always across a paragraph, each exactly once."""
    def read(paragraphs):
        corpus = study.Corpus([("BH00001", "BH00001", [(1, "نور ء و")]), ("BH00002", "BH00002", list(enumerate(paragraphs, 1))),
                               ("BH00003", "BH00003", [(1, "ء و نور")])])
        return corpus, range(corpus.starts[1], corpus.starts[2])

    def said(rows):
        return " ".join(f"{word.written}{n}.{w}" for n, w, word in rows)

    # Every matching word with its own words, as written, with paragraph and word number. The first seven texts are the supervisor's.
    for paragraphs, units, nobody in (
            (["و…سبق…ء حروف و", "كتاب ء"], ["سبق1.2", "ء1.3 حروف1.4", "و1.5 كتاب2.1 ء2.2"], "و1.1"),
            (["قبل و", "بعد", "ء نور"], ["قبل1.1", "و1.2 بعد2.1 ء3.1", "نور3.2"], ""),
            (["و انتهى آية انتهى ء"], ["آية1.3"], "و1.1 ء1.5"),
            (["و…", "آية", "…ء"], ["آية2.1"], "و1.1 ء3.1"),
            (["شي", "ء", "و", "كتاب"], ["شي1.1 ء2.1", "و3.1 كتاب4.1"], ""),
            (["و", "…", "كتاب", "…", "ء"], ["كتاب3.1"], "و1.1 ء5.1"),
            (["نور و", "كتاب ء…و آخر"], ["نور1.1", "و1.2 كتاب2.1 ء2.2", "و2.3 آخر2.4"], ""),
            (["شي ء ء و ء و كتاب"], ["شي1.1 ء1.2 ء1.3", "و1.4 ء1.5 و1.6 كتاب1.7"], ""),
            (["سبق……و…...... ء…كتاب ..."], ["سبق1.1", "كتاب1.4"], "و1.2 ء1.3"),
            (["نور و… كتاب و", "19 -", "و"], ["نور1.1", "كتاب1.3"], "و1.2 و1.4 و3.1"),
            (["و ء", "ء"], [], "و1.1 ء1.2 ء2.1"),
            (["شي", "19 -", "ء", "و", "***", "كتاب"], ["شي1.1 ء3.1", "و4.1 كتاب6.1"], ""),
            (["ؤ كتاب وء نور ؤء"], ["ؤ1.1 كتاب1.2", "وء1.3 نور1.4"], "ؤء1.5"),
            (["قال انتهى ء و قال"], ["قال1.1", "ء1.3 و1.4 قال1.5"], ""),
            (["كتاب . . . و نور"], ["كتاب1.1", "و1.2 نور1.3"], ""),
            ([], [], "")):
        corpus, tokens = read(paragraphs)
        equal([said(corpus.written(i, i)) for i in tokens if corpus.ids[i]], units, f"{paragraphs}")
        left = [row for i in range(tokens[0] - 1, tokens[-1]) for row in corpus.gap(i) if row[2].flags[-1] == "u"]
        equal(said(left), nobody, f"words of {paragraphs} that belong to none")
        true(all(set(w.flags) & set("Wh") for *_, w in left), "each with its flag")
    corpus, tokens = read(["و…سبق…ء حروف و", "كتاب ء"])
    first, second, third = (i for i in tokens if corpus.ids[i])
    equal([w.flags for *_, w in corpus.written(second, third)], ["fha", "", "Wa", "", "fhb"], "flags of the words left out")
    equal([(said(rows), end) for rows, end in (corpus.beside(first, False), corpus.beside(first, True), corpus.beside(second, False),
                                               corpus.beside(second, True), corpus.beside(third, False), corpus.beside(third, True))],
          [("", "omission"), ("", "omission"), ("", "omission"), ("و1.5 كتاب2.1", None), ("حروف1.4", None), ("", "end of text")],
          "what stands next to a word")
    corpus, tokens = read(["نور ء و انتهى و"])
    equal([(said(rows), end) for rows, end in (corpus.beside(tokens[0], False), corpus.beside(tokens[0], True))],
          [("", "start of text"), ("و1.3", "closing word")], "a waw before the closing word belongs to none")
    for i, j in ((first, second), (0, first), (second, first), (first - 1, first), (-1, 0)):
        refuses(lambda: read(["و…سبق…ء حروف و", "كتاب ء"])[0].written(i, j), ValueError, f"a stretch from {i} to {j}")
    # Random texts against the plain list, three at a time, so that text limits count too.
    bits = ["نور", "كتاب", "آية", "وسبق", "قال،", "و", "و", "ء", "ء", "ؤ", "وء", "…", "...", "انتهى", "19", ". . .", "و…", "ء…ء", "شي…و",
            "«و»", "ءء", "انتهى…", "……"]
    seen = Counter()
    for seed in range(400):
        rng = random.Random(seed)
        texts = [[" ".join(rng.choices(bits, k=rng.randint(1, 7))) for _ in range(rng.randint(1, 5))] for _ in range(3)]
        corpus, counts = study.Corpus([(f"BH0000{n}", f"BH0000{n}", list(enumerate(p, 1))) for n, p in enumerate(texts, 1)]), Counter()
        for r, paragraphs in enumerate(texts):
            runs, nobody, closing = plainly(paragraphs)
            tokens = [i for i in range(corpus.starts[r], corpus.starts[r + 1]) if corpus.ids[i]]
            places = lambda rows: [(n, w) for n, w, _ in rows]
            equal([places(corpus.written(i, i)) for i in tokens], [unit for run in runs for _, unit in run], f"words of each unit in {paragraphs}")
            at = 0
            for run in runs:
                here = tokens[at:at + len(run)]
                at += len(run)
                whole = corpus.written(here[0], here[-1])
                equal(places(whole), [place for _, unit in run for place in unit], "a whole run")
                for cut in range(1, len(here)):   # two slices side by side: nothing twice, nothing missing, flags the same
                    equal(corpus.written(here[0], here[cut - 1]) + corpus.written(here[cut], here[-1]), whole, "two slices of a run")
                    equal(corpus.written(here[cut - 1], here[cut - 1]) + corpus.beside(here[cut - 1], True)[0],
                          corpus.written(here[cut - 1], here[cut])[:len(corpus.written(here[cut - 1], here[cut - 1])) + len(
                              corpus.beside(here[cut - 1], True)[0])], "a word and what follows it")
                equal((corpus.beside(here[0], False)[1] is None, corpus.beside(here[-1], True)[1] is None), (False, False), "a run ends at a break")
            gaps = [row for i in range(corpus.starts[r] - 1, corpus.starts[r + 1] - 1) for row in corpus.gap(i)]
            equal(places(row for row in gaps if row[2].flags[-1] == "u"), nobody, "words that belong to none")
            counts.update(word.flags.replace("m", "").replace("c", "").replace("n", "") for *_, word in gaps)
            every = sorted(places(gaps) + closing + [(corpus.para[i], corpus.num[i]) for i in tokens])
            equal(every, [(n, w) for n, text in enumerate(paragraphs, 1) for w in range(1, len(study.normalize(text).split()) + 1)],
                  "every written word exactly once")
        equal(counts, corpus.dropped, "the words left out are counted as they are flagged")
        seen.update(counts)
    true(set(seen) == {"Wa", "Wu", "fWa", "fWu", "fha", "fhb", "fhu"} and min(seen.values()) > 50, f"every case is common: {dict(seen)}")
    return dict(sorted(seen.items()))


SPEECH = {
    1: "four score and seven years ago our fathers brought forth on this continent a new nation conceived in liberty",
    2: "seven years ago our fathers brought forth on this continent a new nation conceived in liberty",
    3: "forth on this continent a new nation conceived in liberty and dedicated to the proposition that all men",
    4: "on this continent a new nation conceived in liberty and dedicated to the proposition that all men are created equal"}


def letters(extra=None, families=None):
    """The four letters of the plan's example, each with words of its own around the quotation."""
    said = {**SPEECH, **(extra or {})}
    texts = {}
    for n, text in said.items():
        own = [word(1000 + 10 * n + i) for i in range(6)]
        pin = f"BH{n:05d}"
        texts[pin] = ((families or {}).get(n, pin), [own[:3] + SAY(text) + own[3:]])
    return texts


def check_example():
    """The example of the plan, then the same with a text that has the whole."""
    texts = letters()
    corpus = corpus_of(texts)
    build = study.Build(corpus)
    equal([m.kind for m in build.made], ["new"], "one new join")
    rows = study.Report(build)
    row = next(rows.records())
    passage = SAY("seven years ago our fathers brought forth on this continent a new nation conceived in liberty "
                  "and dedicated to the proposition that all men")
    equal(rows.passages[row["passage"]]["words"], passage, "the passage")
    equal((row["left"]["pin"], row["right"]["pin"]), ("BH00001", "BH00003"), "letter 1 gives way to letter 3")
    equal(row["words"], SAY("ago our fathers brought forth on this continent a new nation conceived in liberty and dedicated to the"),
          "words across")
    equal((row["overlap"], row["sides"], row["overlap_families"]), (10, [6, 8], 3), "overlap, sides and families")
    equal(row["exact"], {"overlap": [3, 3], "left": [2, 2], "right": [1, 1], "across": [0, 0]}, "exact support")
    equal(rows.passages[row["passage"]]["read_on"], "1" * 17, "each step was the only word")
    shown = [r[2] for r in row["left"]["shown"] + row["right"]["shown"]]
    equal(shown, passage, "the words shown to readers")
    # A fifth letter with the whole passage, two words changed and one added, makes the join known.
    whole = SPEECH[2].replace("fathers", "parents") + " indeed and dedicated to the proposition that all men"
    texts = letters({5: whole})
    corpus = corpus_of(texts)
    kinds = sorted((m.kind, m.proof) for m in study.Build(corpus).made)
    equal(kinds, [("held", None), ("known", "rebuilt")], "held by one family, so known without it")
    # Letter 3 now belongs to the family of letter 1. The tie with letter 4 still goes to the lower number.
    build = study.Build(corpus_of(letters(families={3: "BH00001"})))
    equal(([m.kind for m in build.made], build.counts["changes: related"]), ([], 1), "a change inside a family is no join")
    # If letters 3 and 4 are one family, no step after "liberty" rests on two families.
    build = study.Build(corpus_of(letters(families={3: "BH00003", 4: "BH00003"})))
    equal((build.made, build.counts["passages that one text has whole"]), ([], 1), "two texts of one family are one voice")
    # Letter 2 also has the overlap a second time, with one word of the passage on each side. Every place is on record.
    texts = letters()
    pin, (family, runs) = "BH00002", texts["BH00002"]
    texts[pin] = (family, runs + [[word(900)] + SAY("brought " + SPEECH[1].split("brought ")[1] + " and") + [word(901)]])
    row = next(study.Report(study.Build(corpus_of(texts))).records())
    equal([[r[0], r[2], r[3], r[4], r[5]] for r in row["support"]],
          [["BH00001", [1, 13], 6, 0, False], ["BH00002", [1, 10], 6, 0, False], ["BH00002", [1, 25], 1, 1, False],
           ["BH00003", [1, 4], 0, 8, False]], "one row for every place of the overlap")
    equal(row["exact"], {"overlap": [3, 3], "left": [2, 2], "right": [1, 1], "across": [0, 0]}, "a text counts once, by its best place for each side")
    equal(row["nearest"][:3], ["BH00002", "BH00002", [1, 25]], "nearest is the place with words on both sides")
    # The supervisor's exercise: two texts with the left side, two with the right, and one that has both at two places.
    lead, core, tail = SAY("sun moon star cloud"), SAY("house river stone garden mountain window silver"), SAY("bread water salt fire")
    texts = {f"BB{n:05d}": (f"BB{n:05d}", runs) for n, runs in enumerate(
        ([lead + core], [lead + core], [core + tail], [core + tail], [lead + core, core + tail]), 1)}
    row, = study.Report(study.Build(corpus_of(texts))).records()
    equal((row["kind"], row["overlap"], row["sides"]), ("new", 7, [4, 4]), "one new join")
    equal(row["exact"], {"overlap": [5, 5], "left": [3, 3], "right": [3, 3], "across": [0, 0]}, "three texts for each side, none across")
    equal([(r[0], r[2], r[3], r[4]) for r in row["support"]],
          [("BB00001", [1, 5], 4, 0), ("BB00002", [1, 5], 4, 0), ("BB00003", [1, 1], 0, 4), ("BB00004", [1, 1], 0, 4),
           ("BB00005", [1, 5], 4, 0), ("BB00005", [1, 12], 0, 4)], "the fifth text is listed at both of its places")
    # Here the fifth text has the words of the join in a row, while others reach one word farther on each side.
    texts = {f"BB{n:05d}": (f"BB{n:05d}", [run]) for n, run in enumerate(
        (SAY("comet") + lead + core, SAY("comet") + lead + core, core + tail + SAY("honey"), core + tail + SAY("honey"),
         lead + core + tail), 1)}
    kinds = {r["kind"]: r for r in study.Report(study.Build(corpus_of(texts))).records()}
    equal(sorted(kinds), ["held", "known"], "held by one text, and known without it")
    equal(kinds["held"]["exact"], {"overlap": [5, 5], "left": [3, 3], "right": [3, 3], "across": [1, 1]}, "one text across")
    equal(kinds["known"]["exact"], {"overlap": [4, 4], "left": [2, 2], "right": [2, 2], "across": [0, 0]}, "none without it")
    equal([r["loose"] for r in kinds.values()], [[["BB00005", "BB00005", [1, 2], [1, 14], 15, 1]]] * 2, "the text that has it, with one exact place")


# ---- does a text have a join? ----

def common(one, two):
    """Longest common subsequence by the textbook table."""
    table = [[0] * (len(two) + 1) for _ in range(len(one) + 1)]
    for i, a in enumerate(one):
        for j, b in enumerate(two):
            table[i + 1][j + 1] = table[i][j] + 1 if a == b else max(table[i][j + 1], table[i + 1][j])
    return table[-1][-1]


def plain_has(run, left, over, right):
    """Every first word and every way to divide the allowed space into three parts."""
    size = len(over)
    need = next(x for x in range(size + 1) if 5 * x >= 4 * size)
    room = max(s for s in range(3 * size + 40) if 4 * s <= 5 * (size + 8))
    for s in range(len(run)):
        space = run[s:s + room]
        for x in range(3, len(space)):
            if common(space[:x], left) < 3:
                continue
            for y in range(x + need, len(space)):
                if common(space[x:y], over) >= need and common(space[y:], right) >= 3:
                    return True
    return False


def check_has():
    """Exactly the clause of the plan: three of four on each side, four fifths, in order, a quarter more room."""
    equal([study.limits(m) for m in (6, 7, 8, 9, 10, 11, 14, 15, 20)],
          [(5, 17), (6, 18), (7, 20), (8, 21), (8, 22), (9, 23), (12, 27), (12, 28), (16, 35)], "rounding")
    w, x = list(range(1, 16)), 99
    left, over, right = w[:4], w[4:11], w[11:]
    ask = lambda run: study.has(run, left, over, right) is not None
    true(ask(w), "the words themselves")
    true(ask([2, 3, 4] + w[4:10] + [12, 13, 14]), "one word missing in each part")
    true(ask([1, x, 3, 4, 5, 6, x, 8, 9, 10, 11, 12, x, 14, 15]), "one word changed in each part, no three in a row on a side")
    true(not ask([3, 4] + w[4:]), "two left words are too few")
    true(not ask(w[:4] + w[4:9] + w[11:]), "five of seven are too few")
    true(not ask(w[:11] + [12, 13]), "two right words are too few")
    true(not ask(w[11:] + w[4:11] + w[:4]), "the order counts")
    true(not ask([1, 2, 3] + [5, 4] + w[5:11] + [12, 13]), "a swapped word does not serve twice")
    scattered = [1, x, 2, x, 4, 5, 6, x, 7, 8, x, 9, 10, x, 12, 13, x, 14]
    equal((len(scattered), ask(scattered)), (18, True), "twelve words scattered over eighteen places")
    true(not ask(scattered[:-1] + [x, 14]), "nineteen places are too many")
    rng = random.Random(7)
    yes = 0
    for trial in range(1500):
        size = rng.choice((6, 7, 7, 8, 9, 10))
        words = [rng.randint(1, rng.choice((3, 6, 30))) for _ in range(size + 8)]
        run = []
        for t in words:
            chance = rng.random()
            if chance < 0.1:
                continue
            run.append(rng.randint(1, 30) if chance < 0.16 else t)
            while rng.random() < 0.22:
                run.append(rng.choice(words) if rng.random() < 0.5 else 50)
        run = [50] * rng.randint(0, 2) + run
        parts = words[:4], words[4:4 + size], words[4 + size:]
        got, wanted = study.has(run, *parts), plain_has(run, *parts)
        equal(got is not None, wanted, f"trial {trial}: {run} for {parts}")
        if got:
            yes += 1
            s, e = got
            true(e - s <= study.limits(size)[1] and plain_has(run[s:e], *parts), "the place itself has the join")
            true(not plain_has(run[s + 1:e], *parts), "no shorter place ends there")
    true(300 < yes < 1200, f"both answers are common in these trials ({yes})")


def check_finder():
    """The search misses nothing that trying every run would find, for every pattern the clause allows."""
    everyday = [word(n) for n in range(40)]
    found = 0
    for seed in range(60):
        rng = random.Random(seed)
        size = rng.choice((6, 7, 8, 9, 10, 11, 15, 20))
        words = rng.choices(everyday, k=size + 8) if seed % 2 else rng.sample(range(500, 900), size + 8)
        words = [w if isinstance(w, str) else word(w) for w in words]
        need, room = study.limits(size)
        texts = {}
        for t in range(40):
            # Leave out as many words as the clause allows, or one more, and scatter others up to the room or beyond.
            lost = set(rng.sample(range(4), rng.randint(0, 2) if t % 5 == 0 else rng.randint(0, 1)))
            lost |= {4 + i for i in rng.sample(range(size), rng.randint(0, size - need + (t % 5 == 1)))}
            lost |= {4 + size + i for i in rng.sample(range(4), rng.randint(0, 2) if t % 5 == 2 else rng.randint(0, 1))}
            run = [w for i, w in enumerate(words) if i not in lost]
            for _ in range(rng.randint(0, max(0, room - len(run) + (t % 5 == 3) * 2))):
                run.insert(rng.randint(1, len(run) - 1), rng.choice(everyday))
            if t % 5 == 4:
                run.insert(rng.randint(3, len(run) - 3), OMIT.strip())
            texts[f"BH{t + 1:05d}"] = (f"BH{t + 1:05d}", [rng.choices(everyday, k=9) + run + rng.choices(everyday, k=9)])
        corpus = corpus_of(texts)
        across = tuple(corpus.vocab.get(w) for w in words)
        got = study.Finder(corpus).holders(across, size)
        wanted = set()
        for r in range(len(corpus.pins)):
            run = []
            for t in list(corpus.ids[corpus.starts[r]:corpus.starts[r + 1]]):
                if t:
                    run.append(t)
                    continue
                if study.has(run, across[:4], across[4:4 + size], across[4 + size:]):
                    wanted.add(r)
                run = []
        equal(set(got), wanted, f"holders for seed {seed}")
        found += len(wanted)
    true(400 < found < 2200, f"both answers are common ({found})")


def check_exact():
    """A broken place near the beginning of a text does not hide an unbroken one farther on."""
    words = SAY("sun moon star cloud house river stone garden mountain window silver bread water salt fire")
    x = [word(600 + n) for n in range(30)]

    def found(*runs):
        """What study.look says of one text made of these runs, one run to a paragraph."""
        corpus = study.Corpus([("BH00018", "BH00018", [(1, " ".join(x[:9]))]),
                               ("BH00019", "BH00019", [(n, " ".join(run) + " …") for n, run in enumerate(runs, 1)])])
        row, = study.look(corpus, [{"id": "join", "words": words, "overlap": 7}])
        return row["texts"][0] if row["found"] else None

    one = lambda text: (text["from"], text["to"], text["in_order"], text["unbroken"], text["exact"])
    whole = [[2, 1], [2, 15]]
    # The supervisor's case: thirteen words in a row, and all fifteen in the next paragraph.
    equal(one(found(words[1:-1], words)), ([1, 1], [1, 13], 13, False, [whole]), "the broken place first")
    equal(one(found(words, words[1:-1])), ([1, 2], [1, 14], 15, True, [[[1, 1], [1, 15]]]), "the whole place first")
    # in_order and unbroken describe the first place. The better place in the second paragraph shows only in exact, and only if it is whole.
    broken = words[:5] + x[:1] + words[5:]
    equal(one(found(words[1:-1], broken)), ([1, 1], [1, 13], 13, False, []), "a better place that is not whole is not reported")
    equal(one(found(broken)), ([1, 2], [1, 15], 15, False, []), "all words in order, but not in a row")
    equal(one(found(words[:1] + x[:1] + words[1:]))[2:], (14, False, []), "a first word two places off is not counted")
    equal(one(found(words[1:-1], x[:4] + words + x[4:6] + words))[4], [[[2, 5], [2, 19]], [[2, 22], [2, 36]]], "every unbroken place")
    equal(found(words[:4] + words[7:]), None, "four words of the overlap are too few")
    equal(found(words[:8], words[8:]), None, "a break inside is no unbroken place and no place at all")
    corpus = study.Corpus([("BH00019", "BH00019", [(1, " ".join(words[:8])), (2, " ".join(words[8:]))])])
    equal(list(study.Finder(corpus).exact(tuple(corpus.vocab[w] for w in words))), [0], "but a paragraph break does not matter")
    equal(list(study.Finder(corpus).exact((1, None, 2))), [], "a word that the texts do not have")
    # Many random texts of few words, against looking at every place.
    many = 0
    for seed in range(60):
        rng = random.Random(seed)
        some = [word(n) for n in range(4)]
        corpus = corpus_of({f"BH{n:05d}": (f"BH{n:05d}", [rng.choices(some, k=rng.randint(0, 60)) for _ in range(3)]) for n in range(1, 6)})
        finder = study.Finder(corpus)
        for size in (1, 3, 4, 5):
            wanted = tuple(corpus.vocab.get(w) for w in rng.choices(some, k=size))
            places = [p for p in range(len(corpus.ids)) if tuple(corpus.ids[p:p + size]) == wanted]
            equal(sorted(finder.exact(wanted)), places, f"places for seed {seed}")
            many += len(places)
    true(many > 1000, f"there is something to find ({many})")


def check_spellings():
    """The clause works on matching words: other spellings are the same word, a really different word is a missing one."""
    left, over, right = "رحمة مؤمن گفتند شيء", "بئر دعاء چشم وجوه پدر کتاب سماء", "أمر ژرف قراءة لؤلؤ"
    forms = {"رحمة": "وَرَحْمَه", "مؤمن": "مومن", "گفتند": "كفتند", "شيء": "شی", "بئر": "بير", "دعاء": "دعا", "چشم": "و جشم", "وجوه": "و وجوة",
             "پدر": "بدر", "کتاب": "«كِتـاب»", "سماء": "سَما،", "أمر": "امر", "ژرف": "زرف", "قراءة": "قراه", "لؤلؤ": "لولو"}
    pattern = " ".join((left, over, right)).split()
    others = [word(n) for n in range(40)]

    def holds(words):
        """Whether a text of these written words has the join, by the finder that the study uses."""
        texts = [("BH00001", "BH00001", [(1, " ".join(pattern))]), ("BH00002", "BH00002", [(1, " ".join(others[:8] + words + others[8:16]))])]
        corpus = study.Corpus(texts)
        keys = tuple(corpus.ids[i] for i in range(len(pattern)))
        return 1 in study.Finder(corpus).holders(keys, 7)

    respelled = [forms[w] for w in pattern]
    true(all(a != b for a, b in zip(respelled, pattern)) and holds(respelled), "every word in another spelling")
    swap = lambda some: [others[20 + i] if i in some else w for i, w in enumerate(respelled)]
    true(holds(swap({1, 6, 13})), "one different word in each part")
    true(not holds(swap({1, 2})) and not holds(swap({5, 6})) and not holds(swap({12, 13})), "two in one part are too many")

    def strewn(n):
        """The respelled words with n others between the second word and the last but one."""
        out = respelled[:]
        for i in range(n):
            out.insert(12 - 2 * i, others[30 + i])
        return out

    # The first and the last word may be missing, so the space is counted from the second to the last but one.
    equal((holds(strewn(5)), holds(strewn(6))), (True, False), "thirteen words over eighteen places and over nineteen")
    true(holds([w for i, w in enumerate(respelled) if i not in (0, 7, 14)]), "neither the first nor the last word is an anchor")
    for gone in range(15):
        true(holds([w for i, w in enumerate(respelled) if i != gone]), f"no single word is needed ({gone})")
    # The plan leaves out one opening waw and no more, so a second one hides a word that begins with waw itself.
    equal([study.spell(w)[-1].key for w in ("وجوه", "و وجوه".split()[1], "ووجوه")], ["جوه", "جوه", "وجوه"], "one waw is left out")


# ---- the rule against its plain double ----

def without(texts, family):
    return {pin: t for pin, t in texts.items() if t[0] != family}


def once(build):
    """No build makes a join twice among the tested kinds, nor among the joins made from all families. The proof is in specification.md."""
    for kinds in (study.TESTED, ("new", "held")):
        many = Counter(made.join.words for made in build.made if made.kind in kinds)
        true(max(many.values(), default=1) == 1, f"a join stands twice among {kinds}")


def check_rule(seeds=24, rebuilt=4):
    """Joins of every kind equal those of a plain double that shares no code with the graph."""
    seen, trials = Counter(), [(seed, 7) for seed in range(seeds)] + [(seed, k) for k in study.OTHER_K for seed in range(4)]
    for seed, k in trials:
        texts = invented(seed)
        corpus = corpus_of(texts)
        build = study.Build(corpus, k)
        got = summary(corpus, build)
        plain = Plain(texts, k)
        made = {row: plain.holders(row[0]) for row in plain.made()}
        wanted = {"new": {row for row, who in made.items() if not who}, "held": {row for row, who in made.items() if who},
                  "false": plain.false()}
        if seed < (rebuilt if k == 7 else 1):
            wanted["known"] = set()
            for family in sorted({f for f, _ in texts.values()}):
                rest = Plain(without(texts, family), k)
                for row in rest.made():
                    if not rest.holders(row[0]) and plain.holders(row[0]):
                        wanted["known"].add(row + (family,))
        for kind in wanted:
            equal(got[kind], wanted[kind], f"{kind} joins for seed {seed} and {k} words")
            seen[kind] += len(wanted[kind])
        once(build)
        words = lambda edges: tuple(corpus.names[x] for x in build.graph.words(edges))
        starts = {tuple(p) for p in plain.passages()}
        g = build.graph
        equal({words(p) for p in (g.passage(c) for c in range(len(g.nexts))) if p}, starts, "passages")
        seen.update({"passages": len(starts)})
        for name in ("reading on: v", "reading on: t", "reading on: f", "reading on: s", "reading on: e",
                     "passages dropped as circles", "changes: related", "changes: short",
                     "passages whose every join some text has"):
            seen[name] += build.counts[name]
    true(all(seen[name] > 0 for name in seen), f"some case never occurs in the invented texts: {dict(seen)}")
    return dict(seen)


def check_ways(trials=2000):
    """The choice where several words follow equals the plain double's, both ways and with each family left out."""
    seen, reasons = Counter(), {"s": "stock", "0": "nothing", "e": "short"}

    def compare(corpus, g, plain, left=None):
        for c in range(len(g.nexts)):
            p = g.context_places[c][0]
            words = tuple(corpus.names[x] for x in corpus.ids[p:p + 7])
            for forward in (True, False):
                (e, why), (kind, wanted) = g.step(c, forward, left), plain.read(words, forward)
                seen[why + ("" if left is None else " without a family")] += 1
                if why == "f":
                    ways = g.branches(c, forward, None if left is None else left.family)[0]
                    got = [(g.new_word(w.edge, forward), {corpus.family_names[f] for f in w.families},
                            sorted([corpus.names[x] for x in run] for run in w.words)) for w in ways]
                    equal((kind, got), ("fork", [(w, set(who), sorted(map(list, runs))) for w, who, runs in wanted]), "a fork")
                elif e is None:
                    equal((kind, wanted), ("stop", reasons[why]), "a stop")
                else:
                    equal((kind, wanted), ("step", g.new_word(e, forward)), "a step")

    for seed in range(trials):
        rng = random.Random(seed)
        passage, ways, texts = [word(n) for n in range(31)], [], {}
        for w in range(rng.randint(2, 5)):
            way = passage[17:31] if w == 0 else [word(100 * w + i) for i in range(14)]
            if w and rng.random() < 0.7:     # it comes back to an earlier way, soon enough or not
                back = rng.randint(1, 10)
                way[back:] = rng.choice(ways)[back:]
            ways.append(way)
        for t in range(rng.randint(5, 14)):
            own = [word(5000 + 20 * t + i) for i in range(8)]
            run = own[:4] + passage[rng.randint(0, 9):17] + rng.choice(ways)[:rng.choice((4, 9, 10, 12, 14))] + own[4:]
            family = f"BH{t if t and rng.random() < 0.2 else t + 1:05d}"
            texts[f"BH{t + 1:05d}"] = (family, [run if seed % 2 else run[::-1]])
        corpus = corpus_of(texts)
        g = study.Graph(corpus)
        compare(corpus, g, Plain(texts))
        if seed % 4 < 2:
            for f, family in enumerate(corpus.family_names):
                compare(corpus, g, Plain(without(texts, family)), study.Left(g, f))
    true(all(seen[x] > 20 and seen[x + " without a family"] > 50 for x in "1tv0ef"), f"every case is common: {dict(seen)}")
    return dict(sorted(seen.items()))


def check_known(seeds=30):
    """Leaving out a family through the local proof equals building the whole graph without its texts."""
    seen = Counter()
    for seed in range(100, 100 + seeds):
        texts = invented(seed)
        corpus = corpus_of(texts)
        build = study.Build(corpus, stages=("base", "known"))
        wanted = set()
        for family in sorted({f for f, _ in texts.values()}):
            rest = corpus_of(without(texts, family))
            again = summary(rest, study.Build(rest, stages=("base",)))["new"]
            left_out = corpus_of({pin: t for pin, t in texts.items() if t[0] == family})
            finder = study.Finder(left_out)
            for row in again:
                if finder.holders(tuple(left_out.vocab.get(w) for w in row[0]), row[1]):
                    wanted.add(row + (family,))
        equal(summary(corpus, build)["known"], wanted, f"known joins for seed {seed}")
        once(study.Build(corpus))
        for made in build.made:
            if made.kind == "known":
                seen[made.proof] += 1
                true(made.without not in {corpus.family[s.rec] for s in made.path}, "the family left out carries nothing")
    true(seen["rebuilt"] and seen["unchanged"], f"both ways of making a known join occur: {dict(seen)}")
    return dict(seen)


# ---- single steps ----

def quoting(quotations):
    """One text and family for each run of words, with words of its own on both sides."""
    out = {}
    for n, run in enumerate(quotations, 1):
        own = [word(40000 + 20 * n + i) for i in range(8)]
        out[f"BH{n:05d}"] = (f"BH{n:05d}", [own[:4] + list(run) + own[4:]])
    return out


def step_after(texts, words, forward=True):
    """How study.Graph reads on (or back) from these seven words: (reason, next word)."""
    corpus = corpus_of(texts)
    g = study.Graph(corpus)
    for c in range(len(g.nexts)):
        p = g.context_places[c][0]
        if [corpus.names[x] for x in corpus.ids[p:p + 7]] == list(words):
            e, why = g.step(c, forward)
            return why, None if e is None else g.new_word(e, forward)
    raise AssertionError("the words are no context")


def check_steps():
    """One word, a way that ends early, variants, forks, a stock phrase and a circle, forwards and backwards."""
    p, q, extra = [word(n) for n in range(60)], [word(n) for n in range(100, 160)], [word(n) for n in range(200, 260)]
    at, new = p[23:30], p[30]
    flip = lambda runs: [run[::-1] for run in runs]

    def both(runs, reason, wanted, what):
        equal(step_after(quoting(runs), at), (reason, wanted), what)
        equal(step_after(quoting(flip(runs)), at[::-1], False), (reason, wanted), what + ", reading back")

    both([p, p], "1", new, "one word follows")
    both([p, p, p[10:30] + extra[:4], p[12:30] + extra[:4]], "t", new, "a way of four words is dropped")
    both([p, p, p[10:30] + extra[:9], p[12:30] + extra[:9]], "t", new, "a way of nine words is dropped")
    both([p, p, p[10:30] + extra[:10], p[12:30] + extra[:10]], "f", None, "a way of ten words makes a fork")
    both([p[:33], p[2:33], p[10:30] + extra[:4], p[12:30] + extra[:4]], "e", None, "both ways end early")
    changed = p[:30] + extra[:1] + p[31:]
    both([p, p[3:], changed, changed[3:]], "v", new, "equal variants: the lower catalogue number")
    both([changed, changed[3:], p, p[3:]], "v", extra[0], "and the other way round")
    both([p, p[3:], changed, changed[3:], changed[5:]], "v", extra[0], "the variant in more families")
    far = p[:30] + extra[:7] + p[37:]
    both([p, p[3:], far, far[3:]], "v", new, "three words in common at the end of the ten")
    far = p[:30] + extra[:8] + p[38:]
    both([p, p[3:], far, far[3:]], "f", None, "two words in common are too few")
    third = p[:30] + extra[:3] + p[33:36] + q[7:14]
    other = p[:30] + q[:14]
    both([p, p[3:], third, third[3:], other, other[3:], other[5:]], "v", q[0], "variants through a third one")
    both([p, p[3:], other, other[3:]], "f", None, "and a fork without it")
    # A stock phrase is in more than 24 families. Two texts of one family count once.
    phrase = [p] * 2 + [p[20:30]] * 22
    both(phrase, "1", new, "24 families")
    both(phrase + [p[20:30]], "s", None, "25 families")
    texts = quoting(phrase + [p[20:30]])
    texts["BH00025"] = ("BH00024", texts["BH00025"][1])
    equal(step_after(texts, at), ("1", new), "25 texts of 24 families")
    ring = [word(n) for n in range(300, 309)]
    build = study.Build(corpus_of(quoting([ring * 3, ring * 3])))
    equal((build.made, build.counts["passages"], build.counts["passages dropped as circles"]), ([], 0, 1), "a circle")
    # The false joins of a fork: the lead of each way goes along the other one.
    s = extra[:9]
    texts = quoting([p[:20] + s + p[20:40], p[2:20] + s + p[20:40], q[:20] + s + q[20:40], q[4:20] + s + q[20:40]])

    def false_ones(more=None):
        corpus = corpus_of({**texts, **({"BH00009": ("BH00009", [more])} if more else {})})
        return {(row[0], row[1]) for row in summary(corpus, study.Build(corpus))["false"]}

    one, two = (tuple(p[16:20] + s + q[20:24]), 9), (tuple(q[16:20] + s + p[20:24]), 9)
    equal(false_ones(), {one, two}, "two crossings, the same reading on and back")
    equal(false_ones(s + q[20:35]), {one, two}, "a third text on one way")
    equal(false_ones(p[17:20] + s + q[20:23]), {two}, "a text has one of them, loosely")
    rows = study.Report(study.Build(corpus_of({**texts, "BH00009": ("BH00009", [p[17:20] + s + q[20:23]])}))).smaller()
    equal([(r["words"], [(x[0], x[4], x[5]) for x in r["loose"]]) for r in rows if r["set aside"] == study.AT_FORK],
          [(list(one[0]), [("BH00009", 15, 0)])], "it is listed with that text, which has it at no place whole")
    equal(false_ones(s[-7:] + p[20:35]), {one, two}, "a text that begins inside the overlap changes nothing")
    # Only a fork reading back: one continuation is shared for just five words, so reading on has a single way.
    short = quoting([p[:20] + s + p[20:40], p[2:20] + s + p[20:40], q[:20] + s + q[20:25], q[4:20] + s + q[20:25]])
    corpus = corpus_of(short)
    build = study.Build(corpus)
    equal((build.counts["reading on: f"], build.counts["reading back: f"]), (0, 1), "one fork, reading back")
    equal({(row[0], row[1]) for row in summary(corpus, build)["false"]}, {one, two}, "it gives the same two crossings")
    third = [word(n) for n in range(500, 560)]
    # Two families go both ways at the first pair, so the next pair makes the joins.
    both_ways = {f"BH{n:05d}": (f"BH{n:05d}", [p[:20] + s + p[20:40], q[:20] + s + q[20:40]]) for n in (1, 2)}
    lone = {f"BH{n:05d}": (f"BH{n:05d}", [third[:20] + s + third[20:40]]) for n in (3, 4)}
    corpus = corpus_of({**both_ways, **lone})
    got = {row[0] for row in summary(corpus, study.Build(corpus))["false"]}
    wanted = set()
    for at in (20, 19):   # equal in families and catalogue number, so by the word itself, reading on and back
        run = min(p, q, key=lambda run: run[at])
        wanted |= {tuple(run[16:20] + s + third[20:24]), tuple(third[16:20] + s + run[20:24])}
    equal(got, wanted, "ways with the same families are passed over")


def check_collisions():
    """Equal hashes of different words are noticed, and the graph starts again with another base."""
    texts = invented(1)
    corpus = corpus_of(texts)
    wanted = summary(corpus, study.Build(corpus))
    seen = []

    class Counting(study.Graph):
        def _build(self, base):
            seen.append(base)
            super()._build(base)

    # With base 0 the hash of a run is its last word, so different runs collide at once.
    g = Counting(corpus, bases=(0, study.BASES[1]))
    equal(seen, [0, study.BASES[1]], "the bad base is given up")
    equal(len(g.places), len(study.Graph(corpus).places), "and the graph is the same")
    true(any(wanted.values()), "there is something to compare")


# ---- planted passages ----

def loose_texts(count=700, size=170, seed=5, start=200000):
    """Texts without any shared wording, one family each, both authors."""
    rng = random.Random(seed)
    words = [word(start + n) for n in range(3000)]
    return {f"{'BB' if n % 3 == 0 else 'BH'}{n + 1:05d}": (f"{'BB' if n % 3 == 0 else 'BH'}{n + 1:05d}", [rng.choices(words, k=size)])
            for n in range(count)}


def check_plant():
    """The planted check finds what its pieces allow, and fails where the rule cannot work."""
    equal(study.by_hand([(0, 30), (2, 30), (20, 55), (22, 50)], 60), [(20, 30)], "one join")
    equal(study.by_hand([(0, 30), (2, 30), (20, 55), (22, 50), (10, 40)], 60), [], "a piece spans it")
    equal(study.by_hand([(0, 30), (2, 30), (25, 55), (25, 55)], 60), [], "six words in common are too few")
    equal(study.by_hand([(0, 30), (2, 30), (24, 55), (24, 55)], 60), [(24, 30)], "seven are enough")
    equal(study.by_hand([(0, 30), (2, 30), (20, 33), (20, 33)], 60), [], "three words on a side are too few")
    corpus = corpus_of(loose_texts())
    result = study.plant(corpus)
    true(result["passed"] and result["joins allowed"] >= 15, f"planted joins are made: {result['joins made']} of {result['joins allowed']}")
    equal(result, study.plant(corpus), "planting twice gives the same")
    real = study.Build

    class Blind(real):
        def _base(self):
            pass

    study.Build = Blind
    try:
        true(not study.plant(corpus)["passed"], "a rule that makes nothing fails")
    finally:
        study.Build = real
    return {"joins allowed": result["joins allowed"], "joins made": result["joins made"]}


# ---- every stage, in a folder that exists only in memory ----

class Memory:
    """The few methods of pathlib.Path that the stages use, on a dictionary instead of a disk."""

    def __init__(self, files=None, parts=("out",)):
        self.files, self.parts = {} if files is None else files, parts

    def __truediv__(self, name):
        return Memory(self.files, self.parts + (name,))

    def __eq__(self, other):
        return self.files is other.files and self.parts == other.parts

    def __hash__(self):
        return hash(self.parts)

    name = property(lambda self: self.parts[-1])
    parents = property(lambda self: [Memory(self.files, self.parts[:n]) for n in range(len(self.parts) - 1, 0, -1)])

    def mkdir(self, parents=False, exist_ok=False):
        pass

    def is_file(self):
        return self.parts in self.files

    exists = is_file

    def resolve(self):
        return self

    def read_bytes(self):
        return self.files[self.parts]

    def open(self, mode):
        if mode == "xb" and self.is_file():
            raise FileExistsError("/".join(self.parts))
        memory, old = self, self.files.get(self.parts, b"") if mode == "ab" else b""

        class File(io.BytesIO):
            def close(self):
                if not self.closed:
                    memory.files[memory.parts] = old + self.getvalue()
                super().close()

        return File()


def dress(run, rng, style):
    """The same matching words as someone might type them: marks, waws, hamzas, two kāfs and yāʾs, punctuation, paragraphs."""
    out = []
    for w in run:
        if style and rng.random() < 0.3:
            w = w[0] + "َ" + w[1:]
        if style == 2:
            w = w.replace("ك", "ک")
        chance = rng.random()
        w = "و " + w if chance < 0.06 else "و" + w if chance < 0.12 else w + "،" if chance < 0.15 else w
        # Words that are left out for matching, some of them in another paragraph than the word they belong to.
        w = "و\n" + w if chance > 0.985 else w + " ء" if chance > 0.975 else w + "\nء" if chance > 0.965 else "ؤ " + w if chance > 0.96 else w
        out.append(w + ("\n" if rng.random() < 0.02 else ""))
    text = " ".join(out)
    return [(n, part.strip()) for n, part in enumerate((p for p in text.split("\n") if p.strip()), 1)]


def staged(seed=11, hosts=900, new=90, known=260, forks=90):
    """Texts with many joins of every kind. Returns (readings, {first word of a passage: its kind}, words seen before)."""
    rng = random.Random(seed)
    fresh = iter(range(400000, 999999))
    make = lambda n: [word(next(fresh)) for _ in range(n)]
    texts = loose_texts(hosts, 120, seed)
    pins, runs = sorted(texts), {pin: [list(texts[pin][1][0])] for pin in texts}

    def quote(pieces):
        for pin, piece in zip(rng.sample(pins, len(pieces)), pieces):
            at = rng.randint(0, len(runs[pin]))
            runs[pin].insert(at, piece)

    kinds = {}
    for n in range(new + known):
        p = make(rng.randint(56, 72))
        if n % 3 == 0:
            p[24] = p[31] = "است"     # makes the stretch Persian by the word list
        a, b = rng.randint(17, 22), rng.randint(31, 36)
        pieces = [p[:b], p[2:b], p[5:b - 1], p[a:], p[a + 1:], p[a + 1:-3]]
        pieces += [p[a - 1:b + 1] for _ in range(rng.randint(0, 2))]
        for holder in range(0 if n < new else 1 if rng.random() < 0.55 else 2):
            whole = list(p[4:-4])
            if (n + holder) % 2:   # a loose quotation: a word changed here and there, none of them close together
                for i in range(3, len(whole), 9):
                    whole[i] = word(next(fresh))
            pieces.append(whole)
        kinds[p[0]] = "known" if n >= new else "new"
        quote(pieces)
        if n == 0:
            seen = " ".join(p[10:30])
    for n in range(forks):
        s, p, q = make(rng.randint(7, 13)), make(50), make(50)
        if n % 3 == 0:
            p[24] = q[24] = p[27] = q[27] = "است"
        for one in (p, q):
            whole = one[:25] + s + one[25:]
            quote([whole, whole[3:-2], whole[6:]])
            kinds[one[0]] = "false"
    out = []
    for n, pin in enumerate(pins):
        joined = [w for run in runs[pin] for w in run]
        label = pins[n - 1] if n % 50 == 1 else pin
        out.append((pin, label, dress(joined, rng, n % 3)))
    return out, kinds, [seen]


def invented_sources(made, seen=()):
    def texts(folder, keep=None):
        return study.Corpus(r for r in made if keep is None or study.part_of(r[1]) in keep)

    def outside(folder, quran=None):
        yield "Abdu'l-Baha", study.Corpus([("AB00001", "AB00001", made[0][2])])
        yield "first lines", study.Corpus([])

    return study.Sources(texts, lambda: {pin: "Ara" for pin, _, _ in made}, lambda: study.strings_seen(seen), outside)


def refuses(call, error, what):
    try:
        call()
    except error:
        return
    raise AssertionError(what)


DONE = {}


def pipeline():
    """Runs every stage once and keeps the result for the checks that follow."""
    if not DONE:
        made, kinds, seen = staged()
        out, sources = Memory(), invented_sources(made, seen)
        go = lambda stage, **more: study.run(stage, None, out, sources=sources, **more)
        refuses(lambda: go("census"), SystemExit, "nothing runs before the freeze")
        go("freeze")
        go("census")
        refuses(lambda: go("fold", part=0), SystemExit, "no build before the planted check")
        true(go("plant")["passed"], "the planted check passes")
        for part in range(study.PARTS):
            go("fold", part=part)
        refuses(lambda: go("open"), SystemExit, "nothing is opened before joins are assigned")
        go("assign")
        go("open")
        DONE.update(made=made, kinds=kinds, seen=seen, out=out, sources=sources, go=go, test1=go("test1"), full=go("full"))
    return DONE


def check_stages():
    """Building, assigning, opening and counting, with no way for a part left out to be heard too early."""
    d = pipeline()
    out, made, sources = d["out"], d["made"], d["sources"]
    folder = out / "k7"
    folds = [list(study.frozen_rows(folder, f"fold-{n}")) for n in range(3)]
    full, assigned = list(study.frozen_rows(folder, "full")), list(study.frozen_rows(folder, "assigned"))
    log = [json.loads(line) for line in (out / "log.jsonl").read_bytes().decode("utf-8").splitlines()]
    begun, ended = (Counter(x["stage"] for x in log if x["event"] == event) for event in ("begins", "ends"))
    equal(begun - ended, Counter({"fold 0 k7": 1, "open k7": 1}), "a stage that was refused leaves a trace in the log")
    # The build without a part is the same whatever the texts of that part say.
    for part in (0, 1):
        junk = [(pin, label, [(1, "كتاب " * 9)] if study.part_of(label) == part else paragraphs) for pin, label, paragraphs in made]
        other = Memory()
        study.run("freeze", None, other)
        (other / "k7" / "plant.json").open("xb").close()
        other.files[other.parts + ("k7", "plant.json")] = (folder / "plant.json").read_bytes()
        study.run("fold", None, other, part=part, sources=invented_sources(junk, d["seen"]))
        for name in (f"fold-{part}.jsonl.gz", f"fold-{part}-passages.jsonl.gz", f"fold-{part}-smaller.jsonl.gz", f"fold-{part}.json"):
            equal((other / "k7" / name).read_bytes(), (folder / name).read_bytes(), f"{name} with other texts in part {part}")
    # The order in which texts arrive changes nothing.
    again = study.Build(study.Corpus(reversed(made)), exposed=study.strings_seen(d["seen"]))
    report = study.Report(again, {pin: "Ara" for pin, _, _ in made})
    equal(list(report.records()), full, "the full build from reversed input")
    # Every join is counted in one round, chosen by its hash among the rounds that make it.
    ids = [r["id"] for r in assigned]
    equal(ids, sorted(set(ids)), "each join once")
    arises = {}
    for part, rows in enumerate(folds):
        for r in rows:
            if r["kind"] in study.TESTED:
                arises.setdefault(r["id"], {})[part] = r["kind"]
    equal(set(ids), set(arises), "no join is lost")
    for r in assigned:
        rounds = arises[r["id"]]
        equal(r["rounds"], {str(k): v for k, v in rounds.items()}, "the rounds that make it")
        equal(r["round"], min(rounds, key=lambda p: study.digest(f"opus-third/round/{r['id']}/{p}")), "its round")
        equal(r["kind"], rounds[r["round"]], "its kind in that round")
    true(sum(len(set(v.values())) > 1 for v in arises.values()) > 5, "some joins are new in one round and known in another")
    # Every row of the builds is accounted for, by file, line and hash. No build lists a tested join twice.
    account, frozen = study.load_json(folder / "assigned.json"), study.sha256((out / "frozen.json").read_bytes()).hexdigest()
    tested = [[r["id"] for r in rows if r["kind"] in study.TESTED] for rows in folds]
    equal((account["rows of tested joins"], account["distinct joins"], account["joins that stand twice in one build"]),
          (sum(map(len, tested)), len(ids), 0), "rows and joins")
    true(all(len(set(some)) == len(some) for some in tested), "no join twice in one build")
    equal(sum(account["kinds in the rounds that make a join"].values()), len(ids), "every join by the kinds it had")
    equal(account["made from"], {f"fold-{n}": study.sha256((folder / f"fold-{n}.jsonl.gz").read_bytes()).hexdigest() for n in range(3)}, "input files")
    for name in ("census.json",) + tuple(f"k7/{x}.json" for x in ("plant", "fold-0", "full", "assigned", "opened", "test1")):
        some = study.load_json(Memory(out.files, out.parts + tuple(name.split("/"))))
        equal((some["seed"], some["frozen.json"]), (20261222, frozen), f"seed and hash of the frozen files in {name}")
    for r in assigned:
        for part, source in r["sources"].items():
            row = folds[int(part)][source["line"] - 1]
            equal((row["id"], row["kind"], row["exposed"]), (r["id"], r["rounds"][part], source["exposed"]), "the source row")
            equal(source["round_hash"], study.digest(f"opus-third/round/{r['id']}/{part}"), "the hash that dealt it")
    # If a build did list one twice, the stage would stop, assign nothing and keep all rows concerned.
    twice, name = Memory(), folds[1][0]["id"]
    study.run("freeze", None, twice)
    for n, rows in enumerate(folds):
        lines = study.save_lines(twice / "k7" / f"fold-{n}.jsonl.gz", rows + rows[:1] * (n == 1))
        study.save_json(twice / "k7" / f"fold-{n}.json", {"files": {f"fold-{n}.jsonl.gz": lines}})
    refuses(lambda: study.run("assign", None, twice), SystemExit, "a join twice in one build")
    kept = [(x["round"], x["line"], x["row"]) for x in study.load_lines(twice / "k7" / "repeats.jsonl.gz")]
    equal(kept, [(n, line, r) for n, rows in enumerate(folds) for line, r in enumerate(rows + rows[:1] * (n == 1), 1) if r["id"] == name],
          "every row that lists it")
    true(not any(path[-1].startswith("assigned") for path in twice.files), "nothing is assigned")
    # Truth is known here: a new join is found exactly if a text of the part left out has it.
    opened = {r["id"]: r for r in study.frozen_rows(folder, "opened")}
    label = {pin: family for pin, family, _ in made}
    for r in assigned:
        for t in opened[r["id"]]["texts"]:
            equal(study.part_of(label[t["pin"]]), r["round"], "matches come from the part left out")
    test = study.load_json(folder / "test1.json")
    equal(test["verdict"], "passes", "the first test on texts made to pass")
    equal(test["found of all"]["false"][0], 0, "no false join is found")
    n = test["found of all"]
    equal(n["new"][1] + n["known"][1] + n["false"][1], sum(not r["exposed"] for r in assigned), "all joins counted")
    true(any(r["exposed"] for r in assigned) and all(not r["exposed"] or r["words"] for r in assigned), "seen passages are set apart")
    used = [p[1] for p in test["matched"]["pairs"]]
    equal(len(used), len(set(used)), "no false join is matched twice")
    # Records can be checked by hand.
    texts, flat = {pin: dict(paragraphs) for pin, _, paragraphs in made}, {}
    passages = {p["passage"]: p for p in study.load_lines(folder / "full-passages.jsonl.gz")}

    def neighbors(pin, rows):
        """Do these rows follow one another in the text as it is written, with nothing left out and nothing twice?"""
        if pin not in flat:
            places = ((n, w) for n in sorted(texts[pin]) for w in range(1, len(study.normalize(texts[pin][n]).split()) + 1))
            flat[pin] = {place: i for i, place in enumerate(places)}
        at = [flat[pin][n, w] for n, w, *_ in rows]
        return at == list(range(at[0], at[0] + len(at)))

    # Exact places are what they say, counted once more on the written texts. unbroken speaks of one place, exact of the whole text.
    run_of = {}
    for pin, some in texts.items():
        run = run_of[pin] = []
        for n in sorted(some):
            words = [w for w in study.words_of(some[n]) if w]
            run += [(w.key, [n, at]) for at, w in enumerate(words, 1) if w.key]

    def whole(pin, words):
        """Where these matching words stand in a row in a text without breaks, as the invented ones are."""
        run, size = run_of[pin], len(words)
        return [[run[i][1], run[i + size - 1][1]] for i in range(len(run) - size + 1) if [key for key, _ in run[i:i + size]] == words]

    broken = 0
    for r in assigned:
        for t in opened[r["id"]]["texts"]:
            equal(t["exact"], whole(t["pin"], r["words"]), "every unbroken place in the text")
            true(t["unbroken"] <= bool(t["exact"]), "an unbroken place is among them")
            broken += not t["exact"]
    true(broken > 5, "some texts have a join only loosely")
    for r in full:
        equal([x[5] for x in r["loose"]], [len(whole(x[0], r["words"])) for x in r["loose"]], "the number of unbroken places")

    seen = Counter()
    for r in full:
        if r["kind"] == "held":
            continue
        left, right = r["left"], r["right"]
        # The split: the first text up to its last shown word and what it has next, the second from what it has before.
        true(neighbors(left["pin"], left["shown"] + left["after"]["words"]), "the first text through the split")
        true(neighbors(right["pin"], right["before"]["words"] + right["overlap_written"] + right["shown"]), "the second text through the split")
        # No longer overlap is possible: the first text goes on with another word than the second, or stops. So does the second going back.
        for side, at, beside in (("after", -1, r["words"][-4]), ("before", 0, r["words"][3])):
            next_to = (left if side == "after" else right)[side]
            seen[f"{side}: {next_to['break']}"] += 1
            if next_to["break"] is None:
                true(next_to["words"][at][3] not in ("", beside), "the texts part at the end of the overlap")
        for row in left["shown"] + right["overlap_written"] + right["shown"] + r["further"]:
            *_, key, flags = row
            true(bool(key) != (flags[-1:] in ("a", "b") and bool(set("Wh") & set(flags))), "a word is matched, or flagged with its host")
            seen[flags[-1:] if not key else "matched"] += 1
        rows = left["shown"] + right["shown"]
        seen["left out at the edge of a paragraph"] += sum(one[0] != two[0] and not (one[3] and two[3]) for one, two in zip(rows, rows[1:]))
        for side in ("left", "right"):
            for n, w, written, key, flags in r[side]["shown"]:
                words = [x for x in study.words_of(texts[r[side]["pin"]][n]) if x]
                equal((words[w - 1].written, words[w - 1].key), (written, key), "a shown word is where the record says")
        equal([x[3] for x in r["left"]["shown"] if x[3]][-r["overlap"]:], r["words"][4:-4], "the overlap in the first text")
        equal([x[3] for x in r["right"]["overlap_written"] if x[3]], r["words"][4:-4], "the overlap in the second text")
        equal([x[3] for x in r["right"]["shown"] if x[3]][:4], r["words"][-4:], "the words after it")
        true(r["exact"]["overlap"][1] == r["overlap_families"] >= 2, "families with the whole overlap")
        if r["kind"] == "known":
            equal({t[1] for t in r["loose"]}, {r["without"]}, "only the family left out has a known join")
            true(all(s[1] != r["without"] for s in passages[r["passage"]]["stretches"]), "and it supports no step")
        else:
            equal(r["loose"], [], "no text has it")
        if r["kind"] == "false":
            where = r["fork"]["words"]
            true(any(r["words"][i:i + 7] == where for i in range(len(r["words"]) - 6)), "the fork lies in the overlap")
            true(len(r["fork"]["ways"]) >= 2 and all(len(w["families"]) >= 2 for w in r["fork"]["ways"]), "two families each way")
            ways = [set(w["families"]) for w in r["fork"]["ways"]]
            true(any(r["left"]["family"] in a - b and r["right"]["family"] in b - a for a in ways for b in ways), "one text from each way")
        equal(sum(r["flags"].values()), sum(len(x[4]) for s in ("left", "right") for x in r[s]["shown"]), "flags are counted")
        if r["passage"]:
            p = passages[r["passage"]]
            size = len(p["words"]) - 7
            equal((len(p["read_on"]), len(p["read_back"])), (size, size), "a reason for each step both ways")
            for j in range(size):
                carriers = {s[1] for s in p["stretches"] if s[3] <= j and s[4] >= j + 7}
                true(len(carriers) >= 2, "two families have every eight words")
    true(all(seen[name] > 20 for name in ("a", "b", "left out at the edge of a paragraph", "after: None", "before: None")), f"{dict(seen)}")
    true(seen["after: end of text"] and seen["before: start of text"], f"some texts stop at the split: {dict(seen)}")
    refuses(lambda: d["go"]("full"), FileExistsError, "a stage never overwrites an outcome")
    path = out.parts + ("k7", "assigned.jsonl.gz")
    kept = out.files[path]
    out.files[path] = kept[:-1] + b"x"
    refuses(lambda: study.frozen_rows(folder, "assigned"), SystemExit, "a changed file is refused")
    out.files[path] = kept
    for k in study.OTHER_K:
        for part in range(3):
            d["go"]("fold", part=part, k=k)
        d["go"]("assign", k=k), d["go"]("open", k=k)
        true(d["go"]("test1", k=k)["verdict"] == "passes", f"the comparison run with {k} words")
    refuses(lambda: d["go"]("outside"), SystemExit, "outside texts wait for the ratings")
    said = d["go"]("outside", ratings=out / "frozen.json")
    equal((said["Abdu'l-Baha"]["texts"], said["Abdu'l-Baha"]["of"]), (1, sum(r["kind"] == "new" for r in full)), "outside texts")
    # The kinds in the full build are those the texts were made to have.
    kinds, wrong = Counter(r["kind"] for r in full), Counter()
    for r in full:
        if r["passage"]:
            wrong[r["kind"], d["kinds"].get(passages[r["passage"]]["words"][0])] += 1
    true(wrong["new", "known"] == 0 and wrong["known", "new"] == 0, f"kinds as made: {dict(wrong)}")
    return {"assigned": len(assigned), **{f"{k} found of all": f"{v[0]}/{v[1]}" for k, v in test["found of all"].items()},
            "p": f"{test['p']:.2g}", **{f"full build, {k}": v for k, v in kinds.items()}}


# ---- packets and ratings ----

def filled(data, answer):
    """A reader's sheet with invented answers. answer(code) gives the cells."""
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8"))))
    if not rows:
        return data
    out = io.StringIO()
    writer = csv.DictWriter(out, list(rows[0]))
    writer.writeheader()
    for row in rows:
        writer.writerow({**row, **answer(row["item"])})
    return out.getvalue().encode("utf-8")


def check_packet():
    """Items chosen as planned, nothing used twice, nothing given away, and every original waw in its place."""
    d = pipeline()
    corpus, full = d["sources"].texts(None), list(study.frozen_rows(d["out"] / "k7", "full"))
    before, words_of = d["sources"].seen(), {p["passage"]: p["words"] for p in study.load_lines(d["out"] / "k7" / "full-passages.jsonl.gz")}
    pack = lambda rows, mask="invented", seen=before, words_of=words_of: packet.make(rows, corpus, mask, seen=seen, words_of=words_of)
    files, key = pack(full)
    equal((files, key), pack(list(reversed(full))), "the same packet from rows in another order")
    items, rows = key["items"], {(r["kind"], r["id"]): r for r in full}
    # Another mask gives the same items other codes and orders, so the public seed does not unmask a packet.
    other = pack(full, "another mask")[1]
    what = lambda some: sorted((x["kind"], x.get("join", ""), json.dumps(x["rows"])) for x in some["items"].values())
    equal(what(other), what(key), "the mask changes no item")
    true(sum(items[c]["rows"] != other["items"][c]["rows"] for c in items) > 100, "but nearly every code")
    true(all(other["orders"][name] != key["orders"][name] for name in key["orders"]), "and the orders")
    equal(key["counts"], {"new": 32, "known": 32, "false": 32, "ordinary": 8, "shuffled": 8}, "items of each kind")
    # The new joins alternate between authors in SHA-256 order. Each control is of the same first author and language.
    new = [items[s["new"]] for s in key["sets"]]
    equal([x["authors"][0] for x in new[:20]], ["BB", "BH"] * 10, "authors take turns")
    for author in ("BB", "BH"):
        mine = [x["join"] for x in new if x["authors"][0] == author]
        equal(mine, sorted(mine), "SHA-256 order")
    for s in key["sets"]:
        for kind in ("known", "false"):
            equal((items[s[kind]]["authors"][0], items[s[kind]]["language"]),
                  (items[s["new"]]["authors"][0], items[s["new"]]["language"]), f"a {kind} join like the new one")
    true(len({x["language"] for x in new}) == 2, "both languages occur")
    used = [(x["kind"] if x["kind"] != "shuffled" else "known", x["join"]) for x in items.values() if "join" in x]
    equal(len(used), len(set(used)), "no join is used twice")
    true(all(not rows[u]["exposed"] and min(rows[u]["sides"]) >= 8 for u in used), "only eligible joins")
    passages = [rows[u]["passage"] for u in used if u[0] != "false"]
    pairs = [frozenset((rows[u]["left"]["pin"], rows[u]["right"]["pin"])) for u in used]
    true(len(set(passages)) == len(passages) and len(set(pairs)) == len(pairs), "one from each passage and pair of texts")
    runs = Counter()
    for item in items.values():
        keys = [r[3] for r in item["rows"] if r[3]] + [r[4] for r in item.get("further", ()) if r[4]]
        runs.update({tuple(keys[i:i + 7]) for i in range(len(keys) - 6)})
    equal(max(runs.values()), 1, "no two items share seven words in a row, counting the words that follow a join")
    for x in items.values():
        if "join" in x:
            r = rows["known" if x["kind"] == "shuffled" else x["kind"], x["join"]]
            equal((x["texts"], x["families"], x["without"]), ([r["left"]["pin"], r["right"]["pin"]],
                  [r["left"]["family"], r["right"]["family"]], r["without"]), "the key names the sources")
    # Every shown word can be looked up in its text, in shuffled items too, and the split lies between two of them.
    texts = {pin: dict(paragraphs) for pin, _, paragraphs in d["made"]}
    for x in items.values():
        equal(len(x["from_text"]), len(x["rows"]), "a text for every word")
        for at, (n, w, written, matching, _) in zip(x["from_text"], x["rows"]):
            there = [y for y in study.words_of(texts[x["texts"][at]][n]) if y][w - 1]
            equal((there.written, there.key), (written, matching), "a shown word stands in the text that the key names")
        if "split" in x:
            cut = x["from_text"].index(1)
            equal(x["from_text"], [0] * cut + [1] * (len(x["rows"]) - cut), "first the one text, then the other")
            equal(x["split"], [[x["texts"][0], *x["rows"][cut - 1][:2]], [x["texts"][1], *x["rows"][cut][:2]]], "the split")
            true(x["overlap_at"][1] == cut, "the split follows the overlap")
    true(any(0 < x["from_text"].index(1) < len(x["rows"]) - 1 and sorted(x["from_text"]) != x["from_text"]
             for x in items.values() if x["kind"] == "shuffled"), "shuffled words of both texts are told apart")
    # Nothing seen before is shown, whatever the kind. A stretch that was seen before gives way to another.
    shows = lambda some, strings: [x["kind"] for x in some["items"].values() if packet.seen_before([r[3] for r in x["rows"] if r[3]], strings)]
    true(before and not shows(key, before), "no item shows what was seen before")
    for kind in ("new", "known", "false", "ordinary", "shuffled"):
        one = next(x for x in items.values() if x["kind"] == kind)
        strings = {tuple(k) for k in zip(*[[r[3] for r in one["rows"] if r[3]][i:] for i in range(8)])}
        rows_now = [dict(r, exposed=True) if one.get("join") == r["id"] else r for r in full]    # as study.py marks its passage
        again = pack(rows_now, seen=before | strings)[1]
        equal((shows(key, strings), shows(again, strings), again["counts"]), ([kind], [], key["counts"]), f"a {kind} item that was seen before")
    unmarked = next(x for x in items.values() if x["kind"] == "new")
    strings = {tuple([r[3] for r in unmarked["rows"] if r[3]][:8])}
    refuses(lambda: pack(full, seen=strings), ValueError, "a join seen before that is not marked is noticed")
    # A passage made again without a family has another name. It still counts as the same passage, by its words.
    name = lambda x: rows["known" if x["kind"] == "shuffled" else x["kind"], x["join"]]["passage"]
    ground = Counter(w for x in items.values() if "join" in x and x["kind"] != "false" for w in packet.Used.strings_of(words_of[name(x)]))
    equal(max(ground.values()), 1, "no seven words in a row stand in the passages of two items")
    one, two = (items[key["sets"][0][kind]] for kind in ("new", "known"))
    changed = {**words_of, name(two): words_of[name(one)][:20] + words_of[name(two)]}
    used_now = {x["join"] for x in pack(full, words_of=changed)[1]["items"].values() if "join" in x}
    true(one["join"] in used_now and two["join"] not in used_now, "a known join from the passage of a new one is no control")
    # What readers see.
    allowed = re.compile(r"[ء-يٱ-ۓ‌ٕٔ ]+")
    for n in (1, 2):
        text = files[f"reader-{n}.md"].decode("utf-8")
        blocks = re.findall(r"\n## (Q\d+)\n\n(.*)\n\n(.*)\n", text)
        equal([b[0] for b in blocks], key["orders"][f"reader-{n}"], "items in the reader's own order")
        for code, body, numbers in blocks:
            true(allowed.fullmatch(body), f"only letters and spaces in {code}: {body}")
            true(not set("کیى") & set(body), "one kāf and one yāʾ")
            equal(numbers, chr(0x200F) + " · ".join(f"{i} {w}" for i, w in enumerate(body.split(" "), 1)), "numbered words")
            equal(len(body.split(" ")), len(items[code]["rows"]), "every written word is shown")
    true(key["orders"]["reader-1"] != key["orders"]["reader-2"], "two orders")
    true(any(r[2] == "و" for x in items.values() for r in x["rows"]), "a lone waw is among the shown words")
    true(all(x["rows"][-1][3] or x["rows"][-1][4].endswith("b") for x in items.values()), "none ends with a waw of the next word")
    true(any(r[0] != s[0] and r[4].endswith("a") for x in items.values() for r, s in zip(x["rows"], x["rows"][1:])),
         "a lone waw at the end of a paragraph is shown with the word that begins the next")
    a, b = [1, 1, "نور", "نور", ""], [1, 3, "كتاب", "كتاب", ""]
    equal([len(u) for u in packet.units([[1, 0, "و", "", "Wa"], a, [1, 2, "ء", "", "fhb"], [1, 2, "ء", "", "fha"], b])], [3, 2], "words with their own")
    for wrong in ([a, [1, 2, "و", "", "Wu"]], [a, [1, 2, "و", "", "Wa"]], [[1, 0, "ء", "", "fhb"], a], [a, [1, 2, "و", "", "Wa"], [1, 2, "ء", "", "fhb"], b]):
        refuses(lambda: packet.units(wrong), ValueError, f"accepted {wrong}")
    refuses(lambda: packet.masked({"reader-1.md": "x\n## Q001\n\nBH00001\n".encode()}), ValueError, "a source is noticed")
    refuses(lambda: packet.masked({"reader-1.csv": b"item\nQ001,known\n"}), ValueError, "a kind is noticed")
    equal(packet.show("ٱلْمَسـْأَلَةُ"), "المسأله".replace("ه", "ة"), "marks go, hamzas and letters stay")
    equal([packet.show(w) for w in ("کِتاب", "علیٰ", "هی", "رؤیا", "هٔ", "می‌شود")], ["كتاب", "علي", "هي", "رؤيا", "هٔ", "مي‌شود"], "one form")
    for code, x in items.items():
        if "overlap_at" in x:
            a, b = x["overlap_at"]
            r = rows[x["kind"], x["join"]]
            equal([y[3] for y in x["rows"][a - 1:b] if y[3]], r["words"][4:-4], "where the overlap stands")
            equal([y[3] for y in x["rows"][b:] if y[3]][:4], r["words"][-4:], "what follows it")
    # Ordinary prose is repeated nowhere. Shuffled items keep their words and their ends, and use the strongest order.
    strings = {}
    for p, h in enumerate(study.hashes(corpus.ids, 7)):
        if h:
            strings.setdefault(tuple(corpus.names[x] for x in corpus.ids[p:p + 7]), set()).add(corpus.pins[corpus.rec_at[p]])
    beside = Counter()
    for p in range(len(corpus.ids) - 1):
        a, b = corpus.ids[p], corpus.ids[p + 1]
        if a and b:
            beside[corpus.names[a], corpus.names[b], corpus.labels[corpus.rec_at[p]]] += 1
    for x in items.values():
        keys = [r[3] for r in x["rows"] if r[3]]
        if x["kind"] == "ordinary":
            true(all(strings[tuple(keys[i:i + 7])] == {x["source"]["pin"]} for i in range(len(keys) - 6)), "ordinary prose")
            true(x["authors"][0] == x["source"]["pin"][:2], "its author")
        if x["kind"] == "shuffled":
            r = rows["known", x["join"]]
            parts, own = packet.pieces(r), {r["left"]["family"], r["right"]["family"], r["without"]}
            true(sorted(keys) == sorted(packet.key_of(u) for part in parts for u in part), "the same words")
            order, last = x["source"]["order"], len(parts) - 1
            true(order[0] == 0 and order[-1] == last and all(b != a + 1 for a, b in zip(order, order[1:])), "new neighbors")
            best = (-1, -1)
            for inner in permutations(range(1, last)):
                o = (0, *inner, last)
                if any(b == a + 1 for a, b in zip(o, o[1:])):
                    continue
                n = [sum(v for (v1, v2, f), v in beside.items() if (v1, v2) == (packet.key_of(parts[a][-1]), packet.key_of(parts[b][0]))
                         and f not in own) for a, b in zip(o, o[1:])] if last < 6 else [0]
                best = max(best, (sum(v > 0 for v in n), sum(n)))
            true(last >= 6 or tuple(x["source"]["score"]) == best, "the strongest of all orders")
    # Few joins: controls run out and are reported, never reused. Thirty known joins still give eight shuffled items.
    some = [r for r in full if r["kind"] == "new"] + packet.eligible(full, "known")[:30]
    few = pack(some, "few")[1]
    count = few["counts"]
    true(count["new"] == 32 and count["shuffled"] == 8 and 0 < count["known"] <= 22, f"thirty known joins are enough: {count}")
    equal(sum("known" in s for s in few["sets"]), count["known"], "the rest of the new joins have no known one")
    true(not any("false" in s for s in few["sets"]), "no false join to be had")
    used = [x["join"] for x in few["items"].values() if x["kind"] in ("known", "shuffled")]
    equal(len(used), len(set(used)), "nothing is used twice")
    equal(pack([], "none")[1]["counts"], {}, "an empty packet")
    d.update(files=files, key=key)
    return key["counts"]


def check_ratings():
    """Sheets are checked, the counts follow the plan, and each row of the plan's table can be reached."""
    d = pipeline()
    if "key" not in d:
        check_packet()
    out, sources = d["out"], d["sources"]
    readers, keys = Memory(out.files, ("readers",)), Memory(out.files, ("keys",))
    refuses(lambda: packet.run("make", (None, out, readers, readers / "keys"), sources), SystemExit, "keys inside the readers' folder")
    said = packet.run("make", (None, out, readers, keys), sources, "invented")
    log = [json.loads(line) for line in (out / "log.jsonl").read_bytes().decode("utf-8").splitlines()]
    equal([(x["event"], x.get("result")) for x in log if x["stage"] == "packet make"], [("begins", None), ("begins", None), ("ends", said)],
          "every attempt to make a packet is on record")
    equal(said["key.json"], study.sha256((keys / "key.json").read_bytes()).hexdigest(), "the hash of the key is told at once")
    refuses(lambda: packet.run("make", (None, out, readers, Memory(out.files, ("other",))), sources), SystemExit, "a packet is never overwritten")
    key = study.load_json(keys / "key.json")
    equal(key.pop("programs"), study.fingerprints(), "the programs are on record")
    equal(key.pop("made from"), {"full.json": study.sha256((out / "k7" / "full.json").read_bytes()).hexdigest()}, "and the build")
    equal(key, json.loads(json.dumps(d["key"])), "the key on file")
    chance = Memory({}, ("out",))
    chance.files.update({k: v for k, v in out.files.items() if k[0] == "out"})
    for name in ("a", "b"):
        packet.run("make", (None, chance, Memory(chance.files, ("readers", name)), Memory(chance.files, ("keys", name))), sources)
    masks = [study.load_json(Memory(chance.files, ("keys", name)) / "key.json")["mask"] for name in ("a", "b")]
    true(masks[0] != masks[1] and all(re.fullmatch("[0-9a-f]{32}", m) for m in masks), "a new random mask each time")
    # The state of things can be asked for before the readers answer, and that does not block the conclusion.
    early = packet.run("conclude", (out, keys))
    true(early["conclusion"].startswith("open") and [c["holds"] for c in early["conditions"]] == [True] * 7 + [None] * 5, f"{early}")
    kind = {code: x["kind"] for code, x in key["items"].items()}
    end = {code: x.get("overlap_at", [0, 1])[1] for code, x in key["items"].items()}
    one = {"translation": "words", "places": "one", "list_or_set_phrase": "no"}
    two = lambda code: {**one, "places": "Two ", "second_begins_at": str(end[code] + 1)}
    good = lambda code: one if kind[code] in ("new", "known", "ordinary") else two(code)
    sheets = lambda f, g=None: [filled(d["files"][f"reader-{n}.csv"], lambda code: {**x(code), "notes": f"reader {n}"})
                                for n, x in ((1, f), (2, g or f))]
    judge = lambda *f: packet.second_test(key, packet.ratings(key, sheets(*f)))
    # Mistakes in a sheet are named, not mended.
    first = next(iter(kind))
    for wrong in ({"translation": ""}, {"places": "both"}, {"places": "two"}, {"second_begins_at": "5"},
                  {"places": "two", "second_begins_at": "999"}, {"list_or_set_phrase": "maybe"}):
        refuses(lambda: judge(lambda code: {**one, **(wrong if code == first else {})}), ValueError, f"accepted {wrong}")
    data = filled(d["files"]["reader-1.csv"], good)
    refuses(lambda: packet.ratings(key, [data, data.replace(first.encode(), b"Q999")]), ValueError, "an unknown item")
    refuses(lambda: packet.ratings(key, [data, b"\n".join(data.split(b"\n")[:-2]) + b"\n"]), ValueError, "a missing item")
    refuses(lambda: packet.ratings(key, [data, data]), ValueError, "one reader's sheet given twice")
    # A reading that tells the kinds apart, and three that do not support the theory.
    result = judge(good)
    equal((result["verdict"], result["read on, of all"]["new"], result["read on, of all"]["false"]), ("passes", [32, 32], [0, 32]), "a clear reading")
    true(all(m[0] in kind for m in result["where joins were marked"]), "marks are kept")
    true(judge(lambda code: one)["verdict"].startswith("decides nothing"), "readers who accept everything")
    equal(judge(lambda code: two(code) if kind[code] in ("new", "false", "shuffled") else one)["verdict"], "fails", "new joins like false ones")
    equal(judge(good, lambda code: two(code) if kind[code] == "new" else good(code))["verdict"], "fails", "both readers must see one place")
    news = sorted(c for c in kind if kind[c] == "new")
    part = lambda n: judge(lambda code: two(code) if code in news[n:] else good(code))
    equal((part(16)["verdict"], part(15)["verdict"]), ("passes", "fails"), "at least half of the new joins")
    falses = sorted(c for c in kind if kind[c] == "false")
    gap = lambda n: judge(lambda code: one if code in falses[:n] else good(code))["reading is good"]
    equal((gap(22), gap(23)), (True, False), "thirty points between known and false joins (22 and 23 of 32)")
    plain = sorted(c for c in kind if kind[c] == "ordinary")
    mixed = sorted(c for c in kind if kind[c] == "shuffled")
    equal([judge(lambda code: two(code) if code in plain[:n] else good(code))["reading is good"] for n in (2, 3)], [True, False], "six of eight")
    equal([judge(lambda code: one if code in mixed[:n] else good(code))["reading is good"] for n in (2, 3)], [True, False], "two of eight")
    named = judge(lambda code: {**good(code), "recognized": "a book" if code == news[0] else ""})
    equal((named["recognized"], named["without items that a reader recognizes"]["read on, of all"]["new"]), ([news[0]], [31, 31]), "recognized items")
    said = judge(lambda code: {**good(code), "recognized": "No", "unattached_words": "كتاب" if code == news[0] else "none",
                               "list_or_set_phrase": "List" if code == news[1] else "no"})
    equal(said["recognized"], [], "a reader who writes no recognizes nothing")
    equal([said[name]["new"] for name in ("a reader names unattached words, of all", "a reader calls it a list or a set phrase, of all",
                                          "both readers say one, or both two, of all")], [[1, 32], [1, 32], [32, 32]], "the other answers are counted")
    equal(said["answers"][news[0]]["unattached_words"], ["كتاب", "كتاب"], "and kept as written")
    # The second packet and the end.
    box = Memory(out.files, ("sheets",))
    for n, data in enumerate(sheets(good), 1):
        study.write_new(box / f"{n}.csv", data)
    packet.run("fix", (keys, box / "1.csv", box / "2.csv"))
    refuses(lambda: packet.run("fix", (keys, box / "1.csv", box / "2.csv")), FileExistsError, "ratings are fixed once")
    later, path = Memory(out.files, ("readers2",)), keys.parts + ("key.json",)
    kept = out.files[path]
    out.files[path] = kept.replace(study.fingerprints()["plan.md"].encode(), b"0" * 64)
    refuses(lambda: packet.run("second", (keys, later)), SystemExit, "a plan that has changed since the packet was made")
    out.files[path] = kept
    refuses(lambda: packet.run("second", (keys, keys / "readers")), SystemExit, "a reader's folder among the keys")
    packet.run("second", (keys, later))
    then, rated = study.load_json(keys / "second.json"), study.load_json(keys / "ratings.json")["readers"]
    equal(then.pop("made from"), {n: study.sha256((keys / n).read_bytes()).hexdigest() for n in ("key.json", "ratings.json")}, "made from")
    equal(packet.second(key, rated)[1], then, "the second packet follows from the key and the ratings")
    # Ratings changed after the first count, or keys from another build, are refused.
    for place, stage, paths in ((keys / "ratings.json", "second", (keys, Memory(out.files, ("readers4",)))), (keys / "ratings.json", "conclude", (out, keys)),
                                (out / "k7" / "full.json", "conclude", (out, keys))):
        kept = out.files[place.parts]
        out.files[place.parts] = kept + b" "
        refuses(lambda: packet.run(stage, paths), SystemExit, f"{stage} with another {place.name}")
        out.files[place.parts] = kept
    # The third reader never sees a catalogue number, even if a reader writes one into a translation.
    talk = lambda code: {**good(code), **({"translation": "as in BH00005 ¶223\nfour score"} if code == news[0] else {})}
    files, told = packet.second(key, packet.ratings(key, sheets(talk)))
    text = files["meaning.md"].decode("utf-8")
    true("BH00005" not in text and "¶" not in text and "as in […] […]223 four score" in text, "a source is left out of a translation")
    equal(told["catalogue numbers left out of a translation"], [news[0]], "and that is on record")
    words = {p["passage"]: p["words"] for p in study.load_lines(out / "k7" / "full-passages.jsonl.gz")}
    words = {(r["kind"], r["id"]): words.get(r["passage"]) for r in study.frozen_rows(out / "k7", "full")}
    equal(sorted(then["meaning"].values()), sorted(c for c in kind if kind[c] in ("new", "known")), "every new and known item that reads on")
    for reader, places in then["next"].items():
        text = (later / f"{reader}.md").read_bytes().decode("utf-8")
        for name, place in places.items():
            code = place["item"]
            equal(name, f"{code}-{reader[-1]}", "a name of its own for each reader")
            true(len(set(place["from"])) == 3 and place["from"][int(place["right"]) - 1] == code, "three groups, one its own")
            own = [r[4] for r in key["items"][code]["further"] if r[4]][:10]
            whole = words[kind[code], key["items"][code]["join"]]
            shown = [r[3] for r in key["items"][code]["rows"] if r[3]]
            at = next(i for i in range(len(whole)) if whole[i:i + len(shown)] == shown)
            equal(own, whole[at + len(shown):at + len(shown) + 10], "the next ten words of the passage")
        true(all(f"\n## {name}\n" in text for name in places), "all of them asked")
    usage = Counter(c for place in then["next"]["next-1"].values() for c in place["from"])
    true(max(usage.values()) <= min(usage.values()) + 3, "other continuations are used evenly")
    yes = {"same_statement": "yes"}
    answer = [filled((later / "meaning.csv").read_bytes(), lambda code: yes)]
    choose = lambda n, step=0: filled((later / f"next-{n}.csv").read_bytes(), lambda name: {
        "choice": str((int(then["next"][f"next-{n}"][name]["right"]) - 1 + step) % 3 + 1)})
    answer += [choose(1), choose(2)]
    end_result = packet.finish(key, rated, then, answer)
    equal(set(end_result["recovered"]["new"]) - {"True", "open"}, set(), "all right answers recover every passage")
    refuses(lambda: packet.finish(key, rated, then, [answer[0], answer[2], answer[1]]), ValueError, "the two readers' sheets exchanged")
    wrong = packet.finish(key, rated, then, [answer[0], answer[1], choose(2, 1)])
    true(set(wrong["recovered"]["new"]) <= {"False", "open"}, "both readers must choose the next words")
    asked = sum(kind[place["item"]] == "new" for place in then["next"]["next-1"].values())
    equal(wrong["right continuations, of all choices (chance is one in three)"]["new"], [asked, 2 * asked], "one reader right, one wrong")
    answer[0] = filled((later / "meaning.csv").read_bytes(), lambda code: {"same_statement": "no"})
    equal(set(packet.finish(key, rated, then, answer)["recovered"]["new"]), {"False"}, "another meaning")

    # Three continuations that differ, or an open item with the reason. The words that follow the items are changed for this.
    def ask(change):
        """The second packet after a change, and what comes out if every answer in it is right."""
        some = json.loads(json.dumps(key))
        for at, code in enumerate(sorted(c for c in kind if kind[c] in ("new", "known"))):
            change(at, code, some["items"][code])
        files, told = packet.second(some, rated)
        for n in (1, 2):
            blocks = files[f"next-{n}.md"].decode("utf-8").split("\n## ")[1:]
            equal(sorted(b.split("\n")[0] for b in blocks), sorted(told["next"][f"next-{n}"]), "the items that are asked")
            for block in blocks:
                offered = re.findall(r"^[123]\. (.*)$", block, re.M)
                equal((len(offered), len(set(offered))), (3, 3), "three continuations that look different")
        sheets_now = [filled(files["meaning.csv"], lambda code: yes)]
        for n in (1, 2):
            sheets_now.append(filled(files[f"next-{n}.csv"], lambda name: {"choice": told["next"][f"next-{n}"][name]["right"]}))
        return told["not asked"], packet.finish(some, rated, told, sheets_now)

    tongue = {code: x["language"] for code, x in key["items"].items()}
    givers = {name: [c for c in sorted(kind) if kind[c] == "new" and tongue[c] == name] for name in set(tongue.values())}
    words_after = lambda code: json.loads(json.dumps(key["items"][code]["further"]))
    equal(ask(lambda at, code, x: None)[0], {}, "every item is asked")
    # Most items go on in the same words: these are offered once, never twice.
    crowd = ask(lambda at, code, x: x.update(further=words_after(givers[x["language"]][0])) if at % 8 else None)
    equal(crowd[0], {}, "enough others are left")
    # Only two continuations in each language: no item has two others. Then one item without ten further words.
    few, ends = ask(lambda at, code, x: x.update(further=words_after(givers[x["language"]][at % 2])))
    equal((set(few.values()), len(few)), ({packet.TOO_FEW}, 64), "too few others")
    equal(set(ends["recovered"]["new"]), {f"open: {packet.TOO_FEW}"}, "open for want of others")
    short, ends = ask(lambda at, code, x: x.update(further=x["further"][:3]) if code == news[0] else None)
    equal(short, {news[0]: packet.TOO_SHORT}, "no ten further words")
    equal((ends["items"][news[0]]["recovered"], ends["recovered"]["new"]), (f"open: {packet.TOO_SHORT}", {"True": 31, f"open: {packet.TOO_SHORT}": 1}),
          "open because the passage ends")
    # Another way of typing the same words is no other continuation.
    own = [r[1:] for r in words_after(news[0])]
    marked = [[n, w, form[0] + "َ" + form[1:], *rest] for n, w, form, *rest in own]
    waw = [[own[0][0], own[0][1], "و", "", "Wa"]] + own
    other = [r[1:] for r in words_after(news[1])]
    equal([packet.differ(own, x) for x in (own, marked, waw, other)], [False, False, False, True], "marks and waws make no difference")
    last = packet.run("conclude", (out, keys))
    equal((last["conclusion"], [c["holds"] for c in last["conditions"]]), ("supported", [True] * 12), "texts made to pass, readers made to agree")
    true((keys / "conclusion.json").exists() and (keys / "conclusion-before-readers.json").exists(), "both are kept")
    # The outcome names one reason. The list shows every condition that fails.
    first_result = lambda new, known, false, p: {"found of all": {"new": new, "known": known, "false": false}, "p": p, "verdict": "decides nothing: x"}
    given = {"passed": True, "joins made": 9, "joins allowed": 10}, first_result([5, 20], [9, 40], [0, 60], 0.001), None, {"known": 30, "new": 11}
    fails_now = lambda given: [c["condition"] for c in packet.conditions(*given) if c["holds"] is False]
    true(packet.conclude(*given).startswith("inconclusive: too few known"), "calibration comes first")
    equal(fails_now(given), ["at least 12 new joins have eight words on each side", "at least 10 known joins are found in unseen texts"],
          "and both reasons are on record")
    given = {"passed": False, "joins made": 1, "joins allowed": 10}, first_result([0, 20], [0, 40], [0, 0], 1.0), judge(lambda code: one), {"known": 0, "new": 0}
    equal([c["condition"] for c in packet.conditions(*given) if c["holds"]], ["at least 6 of 8 ordinary items read on",
          "at least half of the new items read on"], "of twelve conditions these two hold for readers who accept everything")
    equal(len(fails_now(given)), 10, "and the other ten are named")
    # The table of the plan.
    ok, many = {"passed": True}, {"known": 30, "new": 12}
    passes, fails, void, short = ({"verdict": v} for v in ("passes", "fails", "decides nothing: x", "not reached: x"))
    for args, wanted in (
            (({"passed": False}, passes, passes, many), "inconclusive: the planted"), ((ok, passes, passes, {"known": 29, "new": 12}), "inconclusive: fewer"),
            ((ok, passes, passes, {"known": 30, "new": 11}), "against: the texts"), ((ok, void, passes, many), "inconclusive: too few"),
            ((ok, void, passes, {"known": 30, "new": 11}), "inconclusive: too few"),
            ((ok, fails, passes, many), "against: set"), ((ok, short, passes, many), "inconclusive: support in the first test"),
            ((ok, passes, None, many), "open"), ((ok, passes, void, many), "inconclusive: the readers"),
            ((ok, passes, fails, many), "against, for"), ((ok, passes, passes, many), "supported")):
        true(packet.conclude(*args).startswith(wanted), f"{args} should give {wanted}")
    return {"continuations": len(then["next"]["next-1"]), "recovered": end_result["recovered"]["new"]["True"]}


# ---- arithmetic and the loader ----

def check_counts():
    """The exact test against a full enumeration, the thresholds of Test 1, the matching and the assignment."""
    for n, m in ((3, 4), (5, 3), (1, 6), (4, 4)):
        for a, b in product(range(n + 1), range(m + 1)):
            # Every way to spread the a + b found joins over n new and m false ones.
            draws = list(combinations(range(n + m), a + b))
            wanted = sum(sum(x < n for x in d) >= a for d in draws) / len(draws)
            true(abs(study.fisher(a, n, b, m) - wanted) < 1e-12, f"exact p for {a} of {n} and {b} of {m}")

    def made(new, known, false, exposed=0):
        """Assigned and opened rows with (found, all) of each kind."""
        rows, opened = [], []
        for kind, (found, every) in zip(study.TESTED, (new, known, false)):
            for i in range(every + exposed):
                name = f"{kind}{i:03d}"
                rows.append({"id": name, "kind": kind, "round": i % 3, "overlap": 7 + i % 9, "overlap_families": 2 + i % 4,
                             "exposed": i >= every, "authors": ["BB", "BH"], "language": "Arabic", "language_detail": "Arabic", "made": None,
                             "group": f"{kind}{i // 2}", "families": [str(i)], "texts": ["a", "b"]})
                there = i < found or i >= every
                opened.append({"id": name, "found": there, "texts": [{"pin": "x", "family": f"f{i % 2}"}] * (2 * there)})
        return rows, opened

    test = lambda *a, **b: study.first_test(*made(*a, **b))
    said = lambda *a: test(*a)["verdict"].split(":")[0]
    equal(said((5, 20), (10, 40), (0, 60)), "passes", "five new joins found")
    equal(said((4, 20), (10, 40), (0, 60)), "not reached", "four are too few for support and no evidence against")
    true(study.fisher(5, 20, 3, 60) > 0.01, "this example lies above the level")
    equal(said((5, 20), (10, 40), (3, 60)), "not reached", "so it is no support")
    equal(said((5, 20), (10, 40), (15, 60)), "fails", "as often as false ones")
    equal(said((5, 20), (10, 40), (0, 3)), "not reached", "three false joins cannot carry the test")
    equal(said((5, 20), (10, 40), (0, 0)), "not reached", "no false join to compare with")
    equal(said((9, 20), (9, 40), (0, 60)), "decides nothing", "nine known joins are too few")
    equal(said((0, 20), (10, 40), (0, 60)), "fails", "no new join is found")
    equal(said((0, 0), (10, 40), (0, 60)), "not reached", "no new join at all")
    equal((study.needed(20, 60), study.needed(200, 20), study.needed(4, 60)), (
        5, next(a for a in range(5, 201) if study.fisher(a, 200, 0, 20) <= 0.01), None), "what must be found is told beforehand")
    result = test((5, 20), (10, 40), (0, 60), exposed=4)
    equal(result["found of all"], {"new": [5, 20], "known": [10, 40], "false": [0, 60]}, "seen passages do not count")
    equal(result["seen before in fragments.csv, not counted"]["new"], [4, 4], "but are reported")
    equal(result["matched"]["of"], 20, "a false join for each new one")
    equal(result["unseen families that have at least one join, and the most joins in one of them"],
          {"new": [2, 3], "known": [2, 5], "false": [0, 0]}, "how many unseen families the matches rest on")
    rows, opened = made((5, 20), (10, 40), (0, 60))
    for a, b, far, _ in study.pairs(rows):
        a, b = (next(r for r in rows if r["id"] == x) for x in (a, b))
        true(a["round"] == b["round"] and far == study.distance(a, b)[0], "matched inside one round")
    for seed in range(20):   # the matching once more, trying every false join each time
        rng = random.Random(seed)
        some = [{"id": f"{rng.random():.6f}", "kind": rng.choice(("new", "false")), "round": rng.randrange(3),
                 "overlap": rng.randint(7, 12), "overlap_families": rng.randint(2, 6)} for _ in range(120)]
        free, wanted = [r for r in some if r["kind"] == "false"], []
        for one in sorted((r for r in some if r["kind"] == "new"), key=lambda r: r["id"]):
            far = lambda r: (abs(r["overlap"] - one["overlap"]) + abs(r["overlap_families"] - one["overlap_families"]),
                             abs(r["overlap"] - one["overlap"]), r["id"])
            two = min((r for r in free if r["round"] == one["round"]), key=far, default=None)
            if two:
                free.remove(two)
                wanted.append((one["id"], two["id"], *far(two)[:2]))
        equal(study.pairs(some), wanted, f"matching for seed {seed}")
    refuses(lambda: study.first_test(rows, opened[1:]), ValueError, "an unopened join is noticed")
    refuses(lambda: study.first_test(rows, opened + opened[:1]), ValueError, "a join opened twice is noticed")
    row = {"words": ["w"] * 15, "overlap": 7, "overlap_families": 2, "sides": [4, 4], "authors": ["BH", "BH"], "language": "Arabic",
           "language_detail": "Arabic", "exposed": False, "without": None, "made": None, "passage": None,
           "left": {"pin": "a", "family": "a"}, "right": {"pin": "b", "family": "b"},
           "support": [["a", "a", [1, 1], 4, 0, False], ["f", "f", [1, 1], 4, 4, True]]}
    many = {part: [dict(row, id=f"j{i}", kind="new", words=[str(i)] * 15) for i in range(300)] for part in range(3)}
    rounds = Counter(r["round"] for r in study.assign(many))
    true(all(70 < rounds[n] < 130 for n in range(3)), f"rounds are used evenly: {dict(rounds)}")
    equal(study.assign({0: many[0]})[0]["families"], ["a"], "the family left out is not a supporter")
    # The round depends on the words and on the rounds that make a join, and on nothing else in the rows.
    dealt = {r["id"]: r["round"] for r in study.assign(many)}
    rng = random.Random(3)
    others = {part: [dict(r, kind=rng.choice(study.TESTED), overlap_families=rng.randint(2, 9), exposed=rng.random() < 0.5, language="Persian",
                          sides=[9, 9], support=[]) for r in rng.sample(rows, len(rows))] for part, rows in many.items()}
    equal({r["id"]: r["round"] for r in study.assign(others)}, dealt, "kinds, families, exposure and the order of rows do not matter")
    for r in study.assign(many):
        chosen = r["sources"][str(r["round"])]
        equal((chosen["round_hash"], chosen["line"]), (min(study.digest(f"opus-third/round/{r['id']}/{p}") for p in range(3)), int(r["id"][1:]) + 1),
              "the lowest hash, and the line of the row")
    # A build that lists a join twice is refused. Every row is named, whether the kinds agree or not, and nothing is chosen.
    for kinds in (("new", "new"), ("new", "known"), ("known", "false")):
        rows = [dict(row, id="j0", kind=kinds[0]), dict(row, id="j1", kind="new"), dict(row, id="j0", kind="held"), dict(row, id="j0", kind=kinds[1])]
        try:
            study.assign({0: [dict(row, id="j0", kind="new")], 1: rows, 2: rows})
        except study.Repeated as error:
            equal(error.args, ({"j0": [(1, 1, kinds[0]), (1, 4, kinds[1]), (2, 1, kinds[0]), (2, 4, kinds[1])]},), "the rows that repeat")
        else:
            raise AssertionError(f"accepted {kinds} in one build")
    rows = [dict(row, id="j0", kind="held"), dict(row, id="j0", kind="known")]
    equal([(r["kind"], r["sources"]["2"]["line"]) for r in study.assign({2: rows})], [("known", 2)], "held is no tested kind")
    label = study.groups([{"id": x, "words": w} for x, w in (("a", list("abcdefghijk")), ("b", list("defghijklmn")),
                                                            ("c", list("ghijklmnopq")), ("d", list("jklmnopqrst")[3:]))])
    true(label["a"] == label["b"] == label["c"] != label["d"], "joins that share eight words, also through another")


def check_loader():
    """What study.collection refuses, and that texts of a part left out are never looked at."""
    pins = [f"BB{n:05d}" for n in range(1, 4)] + [f"BH{n:05d}" for n in range(1, 10)]
    index = [{"pin": pin, "words": "3", "main": pin if pin != "BH00009" else "BH00008"} for pin in pins]

    class Poison:
        """A paragraph that must not be read."""

        def __getattr__(self, name):
            raise AssertionError("a text of a part left out was read")

    def world(change=lambda rows: rows, records=pins, poison=None):
        def fake(base, prefix="", sample="all"):
            for pin in records:
                family = next(r["main"] for r in index if r["pin"] == pin)
                if poison is not None and study.part_of(family) in poison:
                    yield pin, family, Poison()
                else:
                    yield pin, family, [(1, f"{word(1)} و {word(2)}")]
        return change([dict(r) for r in index]), type("inclusion", (), {"readings": staticmethod(fake)})

    names = ("RECORDS", "GROUPS", "WORDS", "BAB", "BAHA", "table")
    kept, module = {n: getattr(study, n) for n in names}, sys.modules.get("inclusion")

    def load(keep=None, **more):
        rows, sys.modules["inclusion"] = world(**more)
        study.RECORDS, study.GROUPS, study.WORDS, study.BAB, study.BAHA = 12, 11, 36, 3, 9
        study.table = lambda path, fields: rows
        return study.collection("nowhere", keep)

    try:
        equal(load().pins, sorted(pins), "all texts")
        for keep in ({0}, {1, 2}, {0, 2}):
            wanted = sorted(p for p, r in zip(pins, index) if study.part_of(r["main"]) in keep)
            equal(load(keep, poison=set(range(3)) - keep).pins, wanted, f"only parts {keep}")
        refuses(lambda: load(records=pins[1:]), ValueError, "a missing text")
        refuses(lambda: load(records=pins + pins[:1]), ValueError, "a text twice")

        def other(field, value):
            return lambda rows: [dict(rows[0], **{field: value})] + rows[1:]

        refuses(lambda: load(change=other("words", "4")), ValueError, "another index")
        refuses(lambda: load(change=lambda rows: other("words", "4")(rows[:1]) + other("words", "2")(rows[1:])), ValueError, "a wrong count of words")
        refuses(lambda: load(change=other("main", "BB00002")), ValueError, "another family")
    finally:
        for n, value in kept.items():
            setattr(study, n, value)
        if module is None:
            sys.modules.pop("inclusion", None)
        else:
            sys.modules["inclusion"] = module
    refuses(lambda: study.table(study.COMPONENTS, ("pin", "no such column")), ValueError, "a label file without a needed column")
    equal(sum(study.part_of(f"BH{n:05d}") == 0 for n in range(3000)) // 100, 10, "a third of the families in each part")


def check_outside():
    """'Abdu'l-Bahá's records, first lines of works without a text, and the Qur'án, from an invented inventory."""
    a, b = [word(n) for n in range(12)], [word(n) for n in range(50, 60)]
    catalogue = ["PIN,Manuscripts,Publications,First line (original)", "AB00001,x,,", 'AB00002,",",,', "AB00003,,y,", "AB00004,x,,",
                 f"BB00001,x,,{' '.join(b)}", f"BH99999,,,{' '.join(a[:9])}", "BH99998,,,", f"BB99997,x,,{' '.join(b)}"]
    text = lambda *some: "\n\n".join(map(" ".join, some)).encode("utf-8")
    archives = {
        "metadata.tar": {"withheld-original-ids.json": json.dumps(["AB00004", "BB99997"]).encode("utf-8"),
                         "inventory.csv": (chr(0xFEFF) + "\n".join(catalogue)).encode("utf-8")},
        "original-1.tar": {"AB00001.txt": text(a[:3], a[3:6]), "AB00002.txt": text(b), "BB00001.txt": text(b)},
        "original-2.tar": {"AB00003.txt": text(b), "AB00004.txt": text(b)}}
    fake = type("inventory", (), {
        "contents": staticmethod(lambda folder, name: iter(archives[name].items())), "SNAPSHOT": {"sha256": dict.fromkeys(archives, "")},
        "paragraphs": staticmethod(lambda raw: raw.decode("utf-8").split("\n\n"))})
    book = json.dumps([{"id": 1, "verses": [{"id": 1, "text": " ".join(a[:4])}, {"id": 2, "text": " ".join(a[4:7]) + "ۥ"}]}]).encode("utf-8")
    box = Memory()
    (box / "quran.json").open("xb").close()
    box.files[box.parts + ("quran.json",)] = book
    kept, module = {n: getattr(study, n) for n in ("table", "Path", "QURAN")}, sys.modules.get("inventory")
    try:
        sys.modules["inventory"], study.Path = fake, lambda path: path
        study.table = lambda path, fields: [{"pin": "BB00001"}]
        study.QURAN = study.sha256(book).hexdigest()
        found = dict(study.outside_texts(box, box / "quran.json"))
        equal({name: corpus.pins for name, corpus in found.items()},
              {"Abdu'l-Baha": ["AB00001", "AB00003"], "first lines": ["BH99999"], "Qur'an": ["Q001"]}, "texts of each source")
        equal([study.look(c, [{"id": "x", "words": a[:4] + a[4:7] + a[3:7], "overlap": 3}])[0]["found"] for c in found.values()],
              [False] * 3, "a join that none has")
        equal([found["Qur'an"].key(i) for i in range(7)], a[:7], "a run crosses verses, and small waws and yāʾs are left out")
        equal(study.leads(found["first lines"], [{"passage": "p", "words": b[:3] + a[2:9]}, {"passage": "q", "words": b + a[3:9]}]),
              [["p", ["BH99999"]]], "a first line that shares seven words with a passage is a lead, six are not")
        equal(len(dict(study.outside_texts(box))), 2, "without a Qur'án file")
        study.QURAN = "0" * 64
        refuses(lambda: dict(study.outside_texts(box, box / "quran.json")), ValueError, "another Qur'án file")
    finally:
        for n, value in kept.items():
            setattr(study, n, value)
        if module is None:
            sys.modules.pop("inventory", None)
        else:
            sys.modules["inventory"] = module


def check_commands():
    """Every command line in the help of the two programs is accepted, and wrong ones are refused."""
    def call(module, words):
        kept, calls = (module.run, sys.argv, sys.stdout, sys.stderr), []
        module.run = lambda *given: calls.append(given) or {}
        sys.argv, sys.stdout, sys.stderr = [module.__name__] + words, io.StringIO(), io.StringIO()
        try:
            module.main()
        finally:
            module.run, sys.argv, sys.stdout, sys.stderr = kept
        return calls[0]

    said = {}
    for module in (study, packet):
        lines = re.findall(rf"^  python3 -B research/opus-third/{module.__name__}\.py (.*?)(?:  .*)?$", module.__doc__, re.M)
        said[module] = {line.split()[0]: call(module, line.replace("[", "").replace("]", "").split()) for line in lines}
    c, o, file = Path("COLLECTION"), Path("OUT"), Path("FILE")
    equal(said[study], {
        "freeze": ("freeze", o, o, 7, None, None, None), "census": ("census", c, o, 7, None, None, None),
        "plant": ("plant", c, o, 7, None, None, None), "fold": ("fold", c, o, 7, 0, None, None),
        "assign": ("assign", o, o, 7, None, None, None), "open": ("open", c, o, 7, None, None, None),
        "test1": ("test1", o, o, 7, None, None, None), "full": ("full", c, o, 7, None, None, None),
        "outside": ("outside", c, o, 7, None, file, file)}, "the commands of study.py")
    equal({stage: [str(p) for p in given[1]] for stage, given in said[packet].items()},
          {stage: paths.split() for stage, paths in packet.PATHS.items()}, "the commands of packet.py")
    equal(call(study, "fold COLLECTION OUT --part 2 --k 9".split()), ("fold", c, o, 9, 2, None, None), "a comparison run")
    for module, wrong in ((study, "fold COLLECTION OUT"), (study, "census OUT"), (study, "assign COLLECTION OUT"),
                          (study, "plant COLLECTION OUT --part 1"), (study, "fold COLLECTION OUT --part 3"),
                          (study, "full COLLECTION OUT --k 8"), (study, "score OUT"), (packet, "make COLLECTION OUT READERS")):
        refuses(lambda: call(module, wrong.split()), SystemExit, f"accepted {wrong}")


CHECKS = [check_words, check_boundaries, check_example, check_steps, check_ways, check_has, check_finder, check_exact,
          check_spellings, check_collisions,
          check_counts, check_loader, check_outside, check_commands, check_rule, check_known, check_plant, check_stages,
          check_packet, check_ratings]


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--timing", action="store_true")
    a = cli.parse_args()
    if a.timing:
        return timing()
    for check in CHECKS:
        began = time.time()
        said = check()
        print(f"{check.__name__[6:]:<14} passed in {time.time() - began:5.1f} s  {check.__doc__.splitlines()[0]}", flush=True)
        if said:
            print("               " + ", ".join(f"{k}: {v}" for k, v in said.items()), flush=True)
    def content(path, data):
        """An outcome without the hashes that change whenever a frozen file is edited, even the specification."""
        if not path[-1].endswith(".json"):
            return data
        value = json.loads(data.decode("utf-8"))
        return json.dumps({k: v for k, v in value.items() if k not in ("frozen.json", "made from", "programs", "ratings")}, sort_keys=True).encode()

    # Everything the stages wrote, except the log, which holds times. Two runs must agree, on any machine with this Python.
    files = [f"{'/'.join(path)} {study.sha256(content(path, data)).hexdigest()}" for path, data in sorted(DONE["out"].files.items())
             if path[-1] not in ("log.jsonl", "frozen.json")]
    print(f"{len(files)} files of invented outcomes, together SHA-256 {study.digest(' '.join(files))[:16]}")
    print(f"{len(CHECKS)} checks passed, peak memory {study.peak()} MB, Python {sys.version.split()[0]}")


def full_size(texts=12312, words=6155977, passages=24000, quotations=90000, seed=study.SEED):
    """Invented texts of the size of the collection, with features meant to strain the program.

    Everyday words follow a steep frequency curve. Many passages are quoted in part by many
    texts, and a third of them contain one of 300 set phrases, which makes forks. One text of
    340,000 words and thirteen shorter ones repeat 400 frames in which a word changes at regular
    places, as in a litany. Few enough texts have the frames for none to be a stock phrase.
    """
    rng = random.Random(seed)
    vocabulary = [word(n) for n in range(90000)]
    weights, total = [], 0.0
    for rank in range(len(vocabulary)):
        total += 1 / (rank + 2.7) ** 1.05
        weights.append(total)
    sizes = [max(20, int(rng.lognormvariate(5.4, 1.1))) for _ in range(texts)]
    scale = (words - 340000 - 13 * 12000) / sum(sizes)
    draw = lambda n: rng.choices(vocabulary, cum_weights=weights, k=n)
    body = [draw(max(8, int(s * scale))) for s in sizes]
    phrases, sources = [draw(rng.randint(8, 12)) for _ in range(300)], []
    for n in range(passages):
        one = draw(rng.randint(15, 90))
        if n % 3 == 0:
            at = rng.randint(0, len(one))
            one[at:at] = rng.choice(phrases)
        sources.append(one)
    popular = [1 / (n + 5) ** 0.6 for n in range(passages)]
    where = rng.choices(range(texts), weights=sizes, k=quotations)
    for t, n in zip(where, rng.choices(range(passages), weights=popular, k=quotations)):
        s = sources[n]
        size = min(len(s), rng.randint(9, 60))
        first = rng.randint(0, len(s) - size)
        piece = [w for w in s[first:first + size] if rng.random() > 0.01]
        at = rng.randrange(len(body[t]))
        body[t][at:at + size] = piece
    frames = [draw(rng.randint(20, 45)) for _ in range(400)]
    names = [draw(12) for _ in frames]
    for t, size in [(0, 340000)] + [(t, 12000) for t in range(1, 14)]:
        body[t] = []
        while len(body[t]) < size:
            n = rng.randrange(len(frames))
            frame = list(frames[n])
            for i in range(9, len(frame), 12):
                frame[i] = rng.choice(names[n])
            body[t] += frame
    label = [f"{'BB' if t < 651 else 'BH'}{t + 1:05d}" for t in range(texts)]
    for t in range(700, 978):
        label_of_family = label[t - 1 if t % 2 else t]
        yield label[t], label_of_family, [(1, " ".join(body[t]))]
    for t in list(range(700)) + list(range(978, texts)):
        half = len(body[t]) // 2
        yield label[t], label[t], [(1, " ".join(body[t][:half])), (2, " ".join(body[t][half:]))]


def timing():
    """Time and memory of every step of one build at full size, and of the search in an unseen part."""
    began = time.time()

    def lap(name, extra=""):
        nonlocal began
        print(f"{name:<34}{time.time() - began:7.1f} s   peak {study.peak()} MB   {extra}", flush=True)
        began = time.time()

    corpus = study.Corpus(full_size())
    lap("invented texts read", f"{sum(corpus.words)} words, {len(corpus.family_names)} families")
    build = study.Build(corpus, stages=())
    lap("graph and word index", f"{len(build.graph.places)} shared strings, {len(build.graph.nexts)} contexts")
    for name in ("base", "known", "false"):
        getattr(build, "_" + name)()
        lap(name, ", ".join(f"{k} {v}" for k, v in sorted(Counter(m.kind for m in build.made).items())))
    folder = Memory()
    said = study.save_build(folder, "full", corpus, build, {})
    lap("records written", ", ".join(f"{name} {len(data) / 1e6:.1f} MB" for (*_, name), data in sorted(folder.files.items())))
    rows = [r for r in study.frozen_rows(folder, "full") if r["kind"] in study.TESTED]
    study.look(corpus, rows[:3000])
    lap("the same joins looked for again", "at most 3000")
    words_of = {p["passage"]: p["words"] for p in study.frozen_rows(folder, "full", "-passages")}
    files, key = packet.make([{k: v for k, v in r.items() if k not in ("support", "loose", "exact")} for r in rows], corpus, "timing",
                             words_of=words_of)
    lap("packets", str(key["counts"]))
    print(json.dumps(said, sort_keys=True))


if __name__ == "__main__":
    main()
