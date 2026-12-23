"""Records laid end to end. Every word can be traced to its catalogue number, paragraph and place.

Places inside the program count from 0 over all loaded records. Places in every file count from 1 inside the
record, in the words of the project's normalization, where a و that stands alone is a word.
"""
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

import fifth_words as W

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
ASIDE = ("BB00003", "BB00015", "BH00002", "BH00005", "BH00012")
EXPECT = {"records": 12312, "BB": 651, "BH": 11661, "words": 6155977, "works": 12034, "third": 10908}
LANGUAGES = ("Ara", "Per", "mixed")
RATE = 4000                # a telling word stands no oftener than once in 4,000 words of its author
SAY_NEAR = 8               # a word of saying within the eight words before a quotation


class Stop(Exception):
    """A stage ends here and leaves no sealed output."""


def label(language):
    return language if language in LANGUAGES else "other"


class Source:
    """Either the pinned collection or a small invented fixture. The two are never mixed."""

    def __init__(self, collection=None, fixture=None):
        if bool(collection) == bool(fixture):
            raise Stop("Give either --collection or --fixture.")
        self.folder = Path(collection) if collection else None
        self.data = None
        if fixture:
            raw = Path(fixture).read_bytes()
            self.data = json.loads(raw.decode("utf-8"))
            if self.data.get("invented") is not True:
                raise Stop("A fixture must say that it is invented.")
            self.identity = {"kind": "fixture", "sha256": sha256(raw).hexdigest()}
        else:
            # The loader compares every archive with these checksums each time it is read.
            raw = (RESEARCH / "partial-inventory" / "snapshot.json").read_bytes()
            self.identity = {"kind": "collection", "sha256": sha256(raw).hexdigest(), "snapshot": json.loads(raw.decode("utf-8"))}

    def _inclusion(self):
        for name in ("all-records", "partial-inventory", "blind", "order-clues"):
            path = str(RESEARCH / name)
            if path not in sys.path:
                sys.path.append(path)
        import inclusion
        return inclusion

    def aside(self):
        if self.data is not None:
            return set(self.data["aside"])
        groups = self._inclusion().GROUPS
        return {groups[pin]["main"] for pin in ASIDE}

    def records(self, part):
        """Yield (catalogue number, work, language, [(paragraph, text)]) for one part of the texts.

        part is 'counted' (everything but the five families), 'aside' (the five families alone),
        or 'third' (the records of ‘Abdu’l-Bahá, each its own work).
        """
        if part not in ("counted", "aside", "third"):
            raise ValueError(part)
        if self.data is not None:
            rows = self.data["third"] if part == "third" else self.data["records"]
            aside = self.aside()
            for row in rows:
                if part == "third" or (row["work"] in aside) == (part == "aside"):
                    yield row["pin"], row["work"], label(row["language"]), list(enumerate(row["text"], 1))
            return
        inclusion = self._inclusion()
        if part == "third":
            import commentary
            rows, seen = commentary.ab_catalog(self.folder), set()
            for archive in commentary.SNAPSHOT["sha256"]:
                if archive.startswith("original-"):
                    for name, raw in commentary.contents(self.folder, archive):
                        pin = name.removesuffix(".txt")
                        if pin in rows:
                            if pin in seen:
                                raise Stop("Two original files for " + pin)
                            seen.add(pin)
                            yield (pin, pin, label(rows[pin].get("Language", "").strip()),
                                   list(enumerate(commentary.paragraphs(raw), 1)))
            return
        with (RESEARCH / "partial-inventory" / "coverage.csv").open(encoding="utf8", newline="") as f:
            languages = {r["pin"]: r["catalogue_language"].strip() for r in csv.DictReader(f)}
        aside = self.aside()
        for pin, work, paragraphs in inclusion.readings(self.folder):
            if (work in aside) == (part == "aside"):
                yield pin, work, label(languages[pin]), paragraphs


class Texts:
    def __init__(self, records):
        ids, kept = {}, []
        for pin, work, language, paragraphs in records:
            words, starts, numbers = array("I"), [], []
            for number, text in paragraphs:
                found = W.forms(text)
                if found:
                    starts.append(len(words))
                    numbers.append(number)
                    for word in found:
                        if word not in ids:
                            ids[word] = len(ids)
                    words.extend([ids[word] for word in found])
            kept.append((pin, work, language, words, starts, numbers))
        kept.sort(key=lambda r: r[0])
        self.pins = [r[0] for r in kept]
        if len(set(self.pins)) != len(self.pins):
            raise Stop("The same catalogue number was loaded twice.")
        self.works = sorted({r[1] for r in kept})
        number = {w: i for i, w in enumerate(self.works)}
        self.work = [number[r[1]] for r in kept]
        self.language = [r[2] for r in kept]
        self.author = [r[0][:2] for r in kept]
        self.names = list(ids)
        self.form, self.start = array("I"), array("I", [0])
        self.pstart, self.pnumber = array("I"), array("I")
        for _, _, _, words, starts, numbers in kept:
            base = len(self.form)
            self.pstart.extend(base + s for s in starts)
            self.pnumber.extend(numbers)
            self.form.extend(words)
            self.start.append(len(self.form))
        self.records = len(kept)

    def record(self, place):
        return bisect_right(self.start, place) - 1

    def where(self, place):
        """(catalogue number, word in the record, paragraph, word in the paragraph), counted from 1."""
        r = self.record(place)
        p = bisect_right(self.pstart, place) - 1
        return self.pins[r], place - self.start[r] + 1, self.pnumber[p], place - self.pstart[p] + 1

    def form_counts(self):
        return {self.names[i]: n for i, n in Counter(self.form).items()}

    def work_author(self):
        """The author of a work. A family under both prefixes belongs to the one with more of its words."""
        words = Counter()
        for r in range(self.records):
            words[self.work[r], self.author[r]] += self.start[r + 1] - self.start[r]
        best = {}
        for (w, author), n in words.items():
            best[w] = min(best.get(w, (1, "")), (-n, author))
        return [best[w][1] for w in range(len(self.works))]


def compared(match):
    """The letters by which runs are compared: the match form without a و at its head. A lone و is nothing."""
    return match[1:] if match[:1] == "و" and len(match) >= 3 else "" if match == "و" else match


class Study:
    """The texts with everything the tests need: cut forms, telling words, explanation words, words of saying."""

    def __init__(self, texts, lexicon=None):
        self.t = t = texts
        self.lexicon = lexicon or W.Lexicon(t.form_counts())
        cut_ids, key_ids = {"": 0}, {"": 0}
        cut_of, key_of, self.joined_form, self.flag_form = [], [], bytearray(), []
        for name in t.names:
            match, cut, joined = self.lexicon.parts(name)
            cut_of.append(cut_ids.setdefault(cut, len(cut_ids)))
            key_of.append(key_ids.setdefault(compared(match), len(key_ids)))
            self.joined_form.append(joined)
            self.flag_form.append(W.flags(name))
        self.cuts, self.keys = list(cut_ids), list(key_ids)
        self.cut = array("I", [cut_of[f] for f in t.form])
        self.key = array("I", [key_of[f] for f in t.form])
        self._telling()
        self._phrases()

    # Telling words: at least two works, and no oftener than once in 4,000 words of the author.

    def _telling(self):
        t = self.t
        total, often = Counter(), {}
        for r in range(t.records):
            total[t.author[r]] += t.start[r + 1] - t.start[r]
        for author in sorted(total):
            count = Counter()
            for r in range(t.records):
                if t.author[r] == author:
                    count.update(self.cut[t.start[r]:t.start[r + 1]])
            often[author] = count
        members = [[] for _ in t.works]
        for r, w in enumerate(t.work):
            members[w].append(r)
        self.members = members
        self.in_works = Counter()
        for rows in members:
            seen = set()
            for r in rows:
                seen.update(self.cut[t.start[r]:t.start[r + 1]])
            self.in_works.update(seen)
        self.words_of = total
        self.rate, self.telling = {}, {}
        for author, count in often.items():
            rare = bytearray(len(self.cuts))
            for c in range(1, len(self.cuts)):
                rare[c] = count.get(c, 0) * RATE <= total[author]
            self.rate[author] = rare
            self.telling[author] = bytearray(1 if rare[c] and self.in_works.get(c, 0) >= 2 else 0
                                             for c in range(len(self.cuts)))

    def _phrases(self):
        t, flag = self.t, self.flag_form
        form = t.form
        self.back, self.ahead, self.said = [], [], []     # (first, last) of phrases, last of words of saying
        self.doubtful = set()                             # first words of those that look back only if a bare ان is آن
        self.near_said = bytearray(len(form))             # 1 if a word of saying is among the eight words before

        def at(i):
            return flag[form[i]]

        for r in range(t.records):
            lo, hi, arabic = t.start[r], t.start[r + 1], t.language[r] == "Ara"
            i = lo
            while i < hi:
                if not flag[form[i]]:
                    i += 1
                    continue
                last = W.saying(at, i, hi)
                if last is not None:
                    self.said.append(last)
                    for j in range(last + 1, min(hi, last + SAY_NEAR + 1)):
                        self.near_said[j] = 1
                found = W.explanation(at, i, hi, arabic)
                if found:
                    (self.back if found[1] == "back" else self.ahead).append((i, found[0]))
                    if found[1] == "back" and W.doubtful(at, i, hi):
                        self.doubtful.add(i)
                    i = found[0] + 1
                else:
                    i += 1
        self.marks = sorted(self.back + self.ahead)
        self.mark_first = [m[0] for m in self.marks]
        self.mark_last = [m[1] for m in self.marks]

    def marks_in(self, lo, hi):
        """Is any word of an explanation phrase among the places lo to hi, both included?"""
        i = bisect_left(self.mark_last, lo)
        return i < len(self.marks) and self.mark_first[i] <= hi

    def mark_starts_in(self, lo, hi):
        i = bisect_left(self.mark_first, lo)
        return i < len(self.marks) and self.mark_first[i] <= hi

    def spots(self, r):
        """cut form -> places in record r, for the telling words of its author."""
        telling, out = self.telling[self.t.author[r]], {}
        lo = self.t.start[r]
        for i, c in enumerate(self.cut[lo:self.t.start[r + 1]], lo):
            if telling[c]:
                if c in out:
                    out[c].append(i)
                else:
                    out[c] = [i]
        return out


def written_words(source, part, pins):
    """The words of some records as typed, with hamzas and marks."""
    out = {}
    for pin, _, _, paragraphs in source.records(part):
        if pin in pins:
            out[pin] = [w for _, text in paragraphs for w in W.written(text)]
    missing = set(pins) - set(out)
    if missing:
        raise Stop("Records not found: " + " ".join(sorted(missing)))
    return out
