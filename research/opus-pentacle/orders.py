"""Count variant readings of three predicates. Run on local originals only.

See order-sensitivity-plan.md. No excerpts are copied to the output files.
The Qur'an control uses the Tanzil Project, https://tanzil.net/ (v1.1 Simple Clean).
Download text with verse numbers and retain the full original and its copyright.
"""
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
import argparse
import csv
import json
import re

from protection import (EDITIONS, sections, groups, BIDI, inclusion, digest, txt,
                        MARK, SHAY, STEMS, NOUN, PREFIX, NUMBERS, GLOSS, keep_numbers,
                        triples, count_words)

HERE = Path(__file__).resolve().parent
ORDERS = tuple("".join(p) for p in permutations("CKP"))
LEVELS = ("initial", "spelling", "adjective", "broad")
QID = "7c74ab21103b99d8d0bacd94e7c11f5f5855b22d3f0d32e1f09fb6cd73764b58"
NOUN2 = re.compile("ش(?:ي[يئ]{0,2}ء?|ئ)")
MARK2 = re.compile("[وف]?[بلك]?كل")
BOUND = re.compile(MARK2.pattern + NOUN2.pattern)
INC = {
    "C": re.compile("^[وف]?[بلك]?(?:ال)?امر"),
    "K": re.compile("علم|عليم"),
    "P": STEMS["P"]
}
BROAD = {
    "C": re.compile("^[وف]?[بلك]?(?:ال)?امر|اوامر"),
    "K": re.compile("علم|عليم|عالم"),
    "P": re.compile("قدر|قدير|اقدار|قادر|مقتدر")
}
PATTERNS = (STEMS, STEMS, INC, BROAD)
# Inventory, normal spacing as in the sealed run. Each clause includes its
# initial conjunction if syntactically connected.
CLAUSES = (
    "و انه قد احاط بكل شيء علما",
    "و يخلق كل شيء بامره اذا شاء",
    "انه كان علي كل شيء قديرا",
)


def reference(path):
    # Same data line hash as research/order-clues/verify_187.py.
    verses = [l for l in path.read_text(encoding="utf8").splitlines() if l and l[0].isdigit()]
    if not len(verses) == 6236 or digest("\n".join(verses)) != QID:
        raise ValueError("Use Tanzil Simple Clean 1.1, lines sura|verse|Arabic")
    q = defaultdict(list)
    for line in verses:
        s, v, t = line.split("|")
        q[int(s)].append((int(v), t))
    assert sorted(q) == list(range(1, 115))
    for s, rows in q.items():
        yield "Q", f"Q{s:03}", str(s), rows


def other_texts(files):
    for name in EDITIONS:
        src = sections((files / (name + ".html")).read_text(encoding="utf8"), name)
        for n, raw in src.items():
            # Section as one paragraph. Keep every invocation including the two
            # at the end of section 70. Same baseline as the word comparison.
            body = " ".join("يا " + a for a in groups(raw, True))
            yield name, name + f"{n:03}", str(n), [(n, body)]
    yield from reference(files / "qsimple.txt")


def mark_list(words, expand):
    """Yield start, final word of the marker, and exactly which form matched."""
    for i, w in enumerate(words):
        if "كل" not in w:
            continue
        j = i + 1
        if expand:
            if BOUND.fullmatch(w):
                j = i
            elif j >= len(words) or not MARK2.fullmatch(w) or not NOUN2.fullmatch(words[j]):
                continue
        elif j >= len(words) or not MARK.fullmatch(w) or words[j] not in SHAY:
            continue
        if words[j].endswith("ي") and j + 1 < len(words) and words[j + 1] == "ء":
            j += 1
        yield i, j, " ".join(words[i:j+1])


def candidates(words, locations, triple, patterns, distance, within):
    lo, hi = 0, len(words)
    if within:
        k = locations[triple[0][0]][0]
        if k != locations[triple[2][1]][0]:
            return None
    choices = []
    for start, stop, form in triple:
        nearby = range(max(lo, start - distance), min(hi, start + distance + 1))
        options = [p for p in nearby if not within or locations[p][0] == k]
        choices.append({t: [p+1 for p in options if patterns[t].search(words[p])]
                        for t in "CKP"})
    found = {}
    for order in ORDERS:
        left, middle, right = (choices[i][t] for i, t in enumerate(order))
        ok = [(a, b, c) for a, b, c in product(left, middle, right) if a < b < c]
        if ok:
            found[order] = ok
    return found


def join_waw(words):
    """Keep all spelling. Only the word boundary after an isolated و can go."""
    made, offsets = [], []
    first = 0
    for i, w in enumerate(words):
        if w != "و" or i == len(words) - 1:
            made.append("".join(words[first:i+1]))
            offsets.append((first+1, i+1))
            first = i+1
    return made, offsets


class Longest:
    """Track every tie. Output locations for long matches and hashes for small ones."""
    def __init__(self, key, join):
        self.needles = {}
        self.starts = defaultdict(list)
        self.key, self.join = key, join
        for name, text in zip(("K", "C", "P", "KCP"), (*CLAUSES, " ".join(CLAUSES))):
            w = text.split()
            if join:
                w = join_waw(w)[0]
            self.needles[name] = w
            for i, a in enumerate(w):
                self.starts[a].append((name, i))
        self.maxima = Counter()
        self.found = defaultdict(list)

    def add(self, pin, paragraph, words):
        if self.join:
            ww, off = join_waw(words)
        else:
            ww, off = words, None
        for j, token in enumerate(ww):
            for name, i in self.starts.get(token, ()):
                seq = self.needles[name]
                if min(len(seq)-i, len(ww)-j) < self.maxima[name]:
                    continue
                n = 1
                while i+n < len(seq) and j+n < len(ww) and ww[j+n] == seq[i+n]:
                    n += 1
                if n > self.maxima[name]:
                    self.maxima[name] = n
                    self.found[name].clear()
                if n == self.maxima[name]:
                    a = off[j][0] if off else j+1
                    b = off[j+n-1][1] if off else j+n
                    self.found[name].append((pin, paragraph, a, b, i+1))

    def rows(self):
        for name, w in self.needles.items():
            hits = sorted(self.found[name])
            sample = hits if len(hits) <= 100 else hits[:12]
            yield [self.key, "joined" if self.join else "literal", name, len(w),
                   self.maxima[name], len(hits), len(set(h[0] for h in hits)),
                   " ".join("/".join(map(str, h)) for h in sample),
                   digest(json.dumps(hits, separators=(",", ":")))]


def numbers_fixed(words):
    """Recheck the earlier numeral candidates without overrunning a match."""
    for i, j, value in count_words(words):
        s = "".join(words[i:j+1])
        for form in (s, PREFIX.sub("", s, 1)):
            z = GLOSS.search(form)
            stem = form[:z.start()] if z else form
            if NUMBERS.get(stem) != value:
                continue
            # The final token has to contain part of the numeral itself.
            if z and len(form) - z.start() >= len(words[j]):
                continue
            nearby = [p+1 for p in range(max(0, i-12), min(len(words), j+13))
                      if NOUN.search(words[p])]
            if nearby:
                yield i+1, j+1, value, " ".join(words[i:j+1]), " ".join(map(str, nearby))
            break


def trial():
    assert list(numbers_fixed("هزار و يك اسم نوشته شود".split())) == [(1, 3, 1001, "هزار و يك", "4")]
    assert list(numbers_fixed("هزار و يكاسم نوشته".split())) == [(1, 3, 1001, "هزار و يكاسم", "3")]
    assert list(numbers_fixed("دوهزارويك اسم".split())) == [(1, 1, 2001, "دوهزارويك", "2")]
    assert list(mark_list("فبكل شي ء و لكل شييء بكلشيء وكل شيئ شيئيه".split(), True)) == [
        (0, 2, "فبكل شي ء"), (4, 5, "لكل شييء"), (6, 6, "بكلشيء"), (7, 8, "وكل شيئ")]
    assert list(mark_list("كل شيئا شيي ياكل شي".split(), True)) == []
    assert join_waw("و ا و و ج و".split()) == (["وا", "ووج", "و"], [(1,2), (3,5), (6,6)])
    w = " ".join(CLAUSES).split()
    p = list(mark_list(w, False))
    assert candidates(w, [(1,i) for i in range(len(w))], p, INC, 4, True) == {"KCP": [(7,12,20)]}
    assert candidates(w, [(i,i) for i in range(len(w))], p, INC, 4, True) is None
    q = Longest("x", False)
    q.add("t", 1, w)
    assert all(q.maxima[n] == len(seq) for n,seq in q.needles.items())


def main(collection, files, out, contexts):
    trial()
    out.mkdir(exist_ok=True, parents=True)
    pages = {}
    counts = defaultdict(Counter)
    baseline, lines, numerals, possibilities = [], [], [], []
    forms = defaultdict(Counter)
    docs = Counter()
    inventory = ((pin[:2], pin, fam, paras) for pin, fam, paras in inclusion.readings(collection))
    seen = False
    for stream in (other_texts(files), inventory):
        for group, pin, fam, pars in stream:
            docs[group] += 1
            where, words = [], []
            if group not in pages:
                pages[group] = [Longest(group, False), Longest(group, True)]
            for n, raw in pars:
                t = keep_numbers(raw.translate(BIDI))
                where.extend((n, k+1) for k in range(len(t)))
                words.extend(t)
                if pin == "BB00003" and n == 1399:
                    assert " ".join(t).endswith(" ".join(CLAUSES))
                    seen = True
                if pin != "BB00003":
                    for profile in pages[group]:
                        profile.add(pin, n, t)
            if group in ("BB", "BH"):
                for i, j, v, form, cues in numbers_fixed(words):
                    numerals.append([pin, *where[i-1], i, j, v, form, cues])
            keys = {flag: list(mark_list(words, flag)) for flag in (False, True)}
            for flag, marks in keys.items():
                forms[group, flag].update(m[2] for m in marks)
            initial = {}
            for level, name in enumerate(LEVELS):
                marks = keys[bool(level)]
                for j in range(len(marks)-2):
                    triple = marks[j:j+3]
                    a,b,c = [t[0] for t in triple]
                    if c-a > 22:
                        continue
                    same = where[a][0] == where[triple[2][1]][0]
                    loc = [group, pin, fam, *where[a], *where[c], a+1, b+1, c+1, c-a]
                    shapes = "|".join(t[2] for t in triple)
                    by_distance = []
                    for distance in (3, 4, 5):
                        for within in (False, True):
                            hits = candidates(words, where, triple, PATTERNS[level], distance, within)
                            if hits is None:
                                assert not same
                                by_distance.append("-")
                                continue
                            tally = counts[(group, name, distance, "paragraph" if within else "record")]
                            tally["windows"] += 1
                            tally["success"] += bool(hits)
                            tally.update(hits.keys())
                            by_distance.append("/".join(sorted(hits)))
                            if not within and level == 0 and distance == 4:
                                initial[a,b,c] = hits
                                if group in ("BB", "BH"):
                                    baseline.append([pin, fam, *where[a], a+1, b+1, c+1, c-a,
                                                     json.dumps(hits, separators=(",",":"), sort_keys=True)])
                            for order, matches in hits.items():
                                for x, y, z in matches:
                                    lines.append([*loc, shapes, name, distance, int(within), order,
                                                  x, y, z, words[x-1], words[y-1], words[z-1]])
                            if contexts and hits and not within and distance == 4:
                                print(name, pin, where[a][0], a+1, ",".join(hits),
                                      " ".join(words[max(0,a-7):c+9]))
                    possibilities.append([*loc, name, shapes, *by_distance])
            if initial:
                assert initial == {tuple(p): h for p, h in triples(words)}
    assert seen and sum(docs[k] for k in ("BB", "BH")) == 12312
    with (HERE / "all-things.csv").open(encoding="utf8") as f:
        old = list(csv.reader(f))[1:]
    assert [list(map(str, row)) for row in sorted(baseline)] == old
    loc = "group pin family paragraph offset end_paragraph end_offset first second third width"
    txt(sorted(lines), out, "predicate-hits.csv", loc + " forms level radius paragraph_only order x y z word_x word_y word_z")
    txt(sorted(possibilities), out, "predicate-tests.csv", loc + " level forms r3 p3 r4 p4 r5 p5")
    rows = []
    for k in sorted(docs):
        for name, distance, scope in product(LEVELS, (3,4,5), ("record","paragraph")):
            totals = counts[k, name, distance, scope]
            rows.append([k, docs[k], name, distance, scope, totals["windows"],
                         totals["success"], *[totals[o] for o in ORDERS]])
    txt(rows, out, "predicate-counts.csv",
        "group documents level radius scope windows at_least_one " + " ".join(ORDERS))
    txt(sorted(numerals), out, "adjusted-cues.csv", "pin paragraph offset first last value form cue_positions")
    txt([[g, "expanded" if b else "initial", form, n] for (g,b), ts in sorted(forms.items())
         for form, n in sorted(ts.items())], out, "marker-forms.csv", "group markers spelling count")
    txt([row for k in sorted(pages) for d in pages[k] for row in d.rows()], out, "clause-overlap.csv",
        "group profile part size longest ties documents pin_paragraph_start_end_partStart positions_sha256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("files", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--contexts", action="store_true")
    a = parser.parse_args()
    main(a.collection, a.files, a.out, a.contexts)
