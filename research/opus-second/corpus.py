"""Read the pinned texts once and keep what the later stages need in compact files.

A record of the reserve is recognized by its family label and skipped before its text is decoded.
Nothing from it reaches the vocabulary, the counts, the typed forms or the postings.
"""
from array import array
from bisect import bisect_right
from collections import Counter
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for folder in ("partial-inventory", "order-clues", "all-records"):
    sys.path.append(str(ROOT / folder))
import inventory  # noqa: E402
from predict import FOLD, normalize  # noqa: E402

from rule import KNOWN, MASK  # noqa: E402

WAW = "و"
SILENT = "ـ‌‍"
LEAST = 8                                     # words in a paragraph that is used
UNDOTTED = set("احدرسصطعكگلمهوءئؤ")           # as in research/prayer-witness/constraint.py


# ---------------------------------------------------------------- files

def write(path, data):
    """Replace a file in one move, so that an interrupted stage leaves no half-written file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".part")
    temporary.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
    os.replace(temporary, path)


def write_json(path, value):
    """One line for each entry at the first level. Long lists of numbers stay on their own line."""
    def flat(v):
        return json.dumps(v, ensure_ascii=False, sort_keys=True)
    if isinstance(value, dict) and value:
        text = "{\n" + ",\n".join(f"{json.dumps(str(k), ensure_ascii=False)}: {flat(value[k])}"
                                  for k in sorted(value, key=str)) + "\n}"
    elif isinstance(value, list) and value:
        text = "[\n" + ",\n".join(map(flat, value)) + "\n]"
    else:
        text = flat(value)
    write(path, text + "\n")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_array(path, code, values):
    write(path, (values if isinstance(values, array) else array(code, values)).tobytes())


def read_array(path, code):
    out = array(code)
    out.frombytes(path.read_bytes())
    return out


def write_lines(path, values):
    write(path, "".join(v + "\n" for v in values))


def read_lines(path):
    return path.read_text(encoding="utf-8").split("\n")[:-1]


def digest(*names):
    return sha256("/".join(map(str, ("opus-second",) + names)).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- which records

class Source:
    """The collection with its manifest, family labels and catalogue languages."""

    def __init__(self, collection, manifest=None, families=None, languages=None, prayer="BB00432"):
        self.collection = Path(collection)
        self.manifest = Path(manifest or ROOT / "partial-inventory/snapshot.json")
        self.families = Path(families or ROOT / "text-families/components.csv")
        self.languages = Path(languages or ROOT / "partial-inventory/coverage.csv")
        inventory.SNAPSHOT = json.loads(self.manifest.read_text(encoding="utf-8"))
        with self.families.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.label = {r["pin"]: r["main"] for r in rows}
        self.size = {r["pin"]: int(r["words"]) for r in rows}
        with self.languages.open(encoding="utf-8", newline="") as f:
            self.language = {r["pin"]: r["catalogue_language"] for r in csv.DictReader(f)}
        self.always = self.label[prayer]

    def part(self, label):
        third = int(sha256(("opus-second/" + label).encode("utf-8")).hexdigest(), 16) % 3
        return "searched" if third < 2 or label == self.always else "reserve"

    def records(self, wanted):
        """(catalogue ID, family label, paragraphs) as in inclusion.readings, for one part only."""
        for pin, _, raw in inventory.records(self.collection):
            label = self.label[pin]
            if self.part(label) == wanted:
                yield pin, label, inventory.paragraphs(raw)

    def comparison(self):
        """(catalogue ID, paragraph number, normalized words) of ‘Abdu’l-Bahá."""
        import commentary
        commentary.SNAPSHOT = inventory.SNAPSHOT
        return commentary.make(self.collection)


def speech(name):
    return name if name in ("Ara", "Per", "mixed") else "other"


# ---------------------------------------------------------------- words

def letters(text):
    """The project's normalize for a few characters, before it joins and trims the spaces."""
    out = []
    for c in unicodedata.normalize("NFKC", text).translate(FOLD):
        if unicodedata.category(c).startswith("M") or c in SILENT:
            continue
        out.append(c if c.isalpha() and "ARABIC" in unicodedata.name(c, "") else " ")
    return "".join(out)


def pieces(token):
    """(normalized word, the word as typed) for every word in a run without spaces."""
    clusters = []
    for c in token:
        if clusters and (unicodedata.category(c).startswith("M") or c in SILENT):
            clusters[-1] += c
        else:
            clusters.append(c)
    found, word, typed = [], "", ""
    for cluster in clusters:
        taken = False
        for c in letters(cluster):
            if c == " ":
                if word:
                    found.append((word, typed))
                word, typed, taken = "", "", False
            else:
                word += c
                if not taken:
                    typed, taken = typed + cluster, True
    if word:
        found.append((word, typed))
    plain = normalize(token).split()
    if [w for w, _ in found] != plain:
        found = [(w, w) for w in plain]
    return [(w, t.replace("ـ", "")) for w, t in found]


def without_waw(typed):
    """Take the conjunction, with its marks, off the front of a typed word."""
    i = 1
    while i < len(typed) and (unicodedata.category(typed[i]).startswith("M") or typed[i] in SILENT):
        i += 1
    return typed[i:]


class Words:
    """A growing vocabulary of normalized words and one of typed forms."""

    def __init__(self, names=(), typed=()):
        self.names, self.typed = list(names), list(typed)
        self.number = {w: i for i, w in enumerate(self.names)}
        self.form = {w: i for i, w in enumerate(self.typed)}
        self.cache = {}

    def word(self, w):
        i = self.number.setdefault(w, len(self.names))
        if i == len(self.names):
            self.names.append(w)
        return i

    def split(self, token):
        got = self.cache.get(token)
        if got is None:
            if len(self.cache) >= 200_000:       # only to save time, so it may be emptied
                self.cache.clear()
            got = []
            for w, t in pieces(token):
                f = self.form.setdefault(t, len(self.typed))
                if f == len(self.typed):
                    self.typed.append(t)
                got.append((self.word(w.replace("ة", "ه")), f))
            got = self.cache[token] = tuple(got)
        return got


class Record:
    """One record after step 1. `old` counts every normalized word from 1, conjunctions included."""

    def __init__(self, pin, label, author, language):
        self.pin, self.label, self.author, self.language = pin, label, author, language
        self.words, self.old, self.form = array("i"), array("i"), array("i")
        self.flag = array("B")                # 1 if a joined و was detached, + 2 per separate و before
        self.paragraphs, self.total, self.short = [], 0, 0

    def add(self, number, tokens, waw):
        """`tokens` are (word, typed form) numbers of a whole paragraph, conjunctions included."""
        first, rows, waiting = self.total + 1, [], 0
        for w, f in tokens:
            self.total += 1
            if w == waw:
                waiting = min(waiting + 1, 100)
            else:
                rows.append((w, self.total, f, 2 * waiting))
                waiting = 0
        if len(rows) < LEAST:
            self.short += 1
            return
        start = len(self.words)
        for w, o, f, b in rows:
            self.words.append(w)
            self.old.append(o)
            self.form.append(f)
            self.flag.append(b)
        self.paragraphs.append((start, len(self.words), number, first))


def read_records(source, wanted, words, log, notes=None):
    """Tokenize one part of the collection. Checks every paragraph against the project's normalize."""
    waw = words.word(WAW)
    out = []
    for pin, label, paragraphs in source.records(wanted):
        r = Record(pin, label, pin[:2], speech(source.language.get(pin, "")))
        whole = []
        for number, text in enumerate(paragraphs, 1):
            tokens = [pair for token in text.split() for pair in words.split(token)]
            plain = normalize(text).split()
            if [w.replace("ة", "ه") for w in plain] != [words.names[w] for w, _ in tokens]:
                raise ValueError(f"{pin} paragraph {number} is not split as in the project's normalize")
            r.add(number, tokens, waw)
            whole += plain if notes is not None and pin in notes else []
        if notes is not None and pin in notes:
            notes[pin] = whole
        out.append(r)
        if len(out) % 2000 == 0:
            log(f"read {len(out)} records of the {wanted} part")
    return out


def detach(records, words, families, own):
    """Split a joined و from words of five or more letters if the rest is established.

    `families` counts families per word before any و is detached. `own` says whether these records
    are part of that count. If so, a family does not help to establish its own words.
    """
    rest = {}
    for i, w in enumerate(words.names):
        if len(w) >= 5 and w[0] == WAW:
            r = words.number.get(w[1:])
            if r is not None and r < len(families) and families[r] >= KNOWN:
                rest[i] = r
    barely = {r for r in rest.values() if families[r] == KNOWN}
    for group in by_family(records):
        held = barely.intersection(w for r in group for w in r.words) if own else ()
        for r in group:
            for k, w in enumerate(r.words):
                if w in rest and rest[w] not in held:
                    r.words[k] = rest[w]
                    r.flag[k] |= 1


def save_panel(folder, records, size):
    """Lay the records end to end, families together, and index every word."""
    columns = dict(words=array("i"), old=array("i"), form=array("i"), flag=array("B"))
    paragraphs, table = array("i"), []
    for n, r in enumerate(records):
        base, first = len(columns["words"]), len(paragraphs) // 5
        for a, b, number, old in r.paragraphs:
            paragraphs.extend((base + a, base + b, n, number, old))
        for name, column in columns.items():
            column.extend(getattr(r, name))
        table.append([r.pin, r.label, r.author, r.language, first, len(paragraphs) // 5, r.total, r.short])
    for name, column in columns.items():
        write_array(folder / f"{name}.bin", column.typecode, column)
    write_array(folder / "paragraphs.bin", "i", paragraphs)
    write_json(folder / "records.json", table)
    counts = [0] * (size + 1)
    for w in columns["words"]:
        counts[w + 1] += 1
    for w in range(size):
        counts[w + 1] += counts[w]
    write_array(folder / "offsets.bin", "i", counts)
    where, free = array("i", bytes(4 * len(columns["words"]))), counts[:-1]
    for i, w in enumerate(columns["words"]):
        where[free[w]] = i
        free[w] += 1
    write_array(folder / "postings.bin", "i", where)


def by_family(records):
    groups = {}
    for r in records:
        groups.setdefault(r.label, []).append(r)
    return [groups[label] for label in sorted(groups)]


def prepare(source, out, log, prayer):
    """Step 1 and step 2 of the plan. Returns the counts that are printed before any scoring."""
    folder = out / "text"
    words = Words()
    notes = {prayer["pin"]: None}
    records = read_records(source, "searched", words, log, notes)
    words.cache.clear()
    records.sort(key=lambda r: (r.label, r.pin))
    groups = by_family(records)

    # Families per word before any و is detached, then the final words.
    early = [0] * len(words.names)
    for group in groups:
        for w in {w for r in group for w in r.words}:
            early[w] += 1
    detach(records, words, early, own=True)
    size = len(words.names)
    if size > MASK:
        raise ValueError("The vocabulary is too large for the pair code")
    log(f"{len(records)} records, {len(groups)} families, {size} normalized forms")

    # Different words and different neighbouring pairs of every family.
    pairs = Counter()
    family_words, family_pairs = array("i"), array("q")
    word_offsets, pair_offsets = array("i", [0]), array("i", [0])
    for group in groups:
        inside, keys = set(), set()
        for r in group:
            inside.update(r.words)
            for a, b, _, _ in r.paragraphs:
                row = r.words[a:b]
                keys.update(x << 20 | y for x, y in zip(row, row[1:]))
        family_words.extend(sorted(inside))
        family_pairs.extend(sorted(keys))
        word_offsets.append(len(family_words))
        pair_offsets.append(len(family_pairs))
        pairs.update(keys)
    keys = sorted(pairs)
    write_array(folder / "pair_keys.bin", "q", keys)
    write_array(folder / "pair_counts.bin", "i", [pairs[k] for k in keys])
    write_array(folder / "family_words.bin", "i", family_words)
    write_array(folder / "family_pairs.bin", "q", family_pairs)
    write_array(folder / "family_word_offsets.bin", "i", word_offsets)
    write_array(folder / "family_pair_offsets.bin", "i", pair_offsets)
    write_array(folder / "early.bin", "i", early)
    log(f"{len(keys)} different neighbouring pairs")
    del pairs, keys, family_words, family_pairs, inside

    # The commonest typed form of each word in the searched part, without a detached و.
    seen, owner = array("i", bytes(8 * len(words.typed))), array("i", bytes(8 * len(words.typed)))
    for r in records:
        for f, b, w in zip(r.form, r.flag, r.words):
            code = f << 1 | b & 1
            seen[code] += 1
            owner[code] = w
    display = {}
    for code, n in enumerate(seen):
        if n:
            t = words.typed[code >> 1]
            t = without_waw(t) if code & 1 else t
            shown = display.setdefault(owner[code], {})
            shown[t] = shown.get(t, 0) + n
    del seen, owner
    write_lines(folder / "display.txt", [
        min(display[w], key=lambda t: (-display[w][t], t)) if w in display else words.names[w]
        for w in range(size)
    ])
    write_lines(folder / "names.txt", words.names)
    write_lines(folder / "typed.txt", words.typed)
    save_panel(out / "panels/searched", records, size)

    summary = dict(searched=count(records), reserve=set_aside(source),
                   prayer=boundaries(notes[prayer["pin"]], prayer))
    write_json(out / "prepared.json", summary)
    return summary


def count(records):
    """Records, families, paragraphs and words by author and by catalogue language."""
    table = {}
    for r in records:
        for name in ("all", r.author, r.language):
            row = table.setdefault(name, dict(records=0, families=set(), paragraphs=0,
                                              short_paragraphs=0, normalized_words=0, words=0))
            row["records"] += 1
            row["families"].add(r.label)
            row["paragraphs"] += len(r.paragraphs)
            row["short_paragraphs"] += r.short
            row["normalized_words"] += r.total
            row["words"] += len(r.words)
    for row in table.values():
        row["families"] = len(row["families"])
    return table


def set_aside(source):
    """The size of the reserve from the existing family index. Its text is not needed for this."""
    pins = [p for p, label in source.label.items() if source.part(label) == "reserve"]
    return {name: dict(records=len(some), families=len({source.label[p] for p in some}),
                       normalized_words=sum(source.size[p] for p in some))
            for name, some in (("all", pins), ("BB", [p for p in pins if p[:2] == "BB"]),
                               ("BH", [p for p in pins if p[:2] == "BH"]))}


def boundaries(plain, prayer):
    """Check the prayer in the old coordinates, before any conjunction is dropped."""
    first, last = prayer["first"], prayer["last"]
    if not plain:
        return dict(agrees=False, reason="the record is missing")
    body = plain[first - 1:last]
    dotted = [first + i for i, w in enumerate(body)
              if not set(w[:-1] if w.endswith("ي") else w) <= UNDOTTED]
    agrees = len(plain) == prayer["words"] and len(body) == last - first + 1 and not dotted
    return dict(agrees=agrees, words=len(plain), body=len(body), dotted_positions=dotted,
                separate_conjunctions=sum(w == WAW for w in body))


def prepare_other(source, out, log, name):
    """Tokenize texts that are read but never counted: ‘Abdu’l-Bahá, or the reserve on request.

    The searched part alone establishes words, here as in every other place.
    """
    text = out / "text"
    words = Words(read_lines(text / "names.txt"), read_lines(text / "typed.txt"))
    early = read_array(text / "early.bin", "i")
    base = len(words.names)
    if name == "comparison":
        waw, records, current = words.word(WAW), [], None
        for pin, number, line in source.comparison():
            if current is None or current.pin != pin:
                current = Record(pin, pin, pin[:2], "other")
                records.append(current)
            current.add(number, [(words.word(w.replace("ة", "ه")), -1) for w in line.split()], waw)
        if len({r.pin for r in records}) != len(records):
            raise ValueError("A record of the comparison author is split in two")
    else:
        records = read_records(source, name, words, log)
    records.sort(key=lambda r: (r.label, r.pin))
    detach(records, words, early, own=False)
    if len(words.names) > MASK:
        raise ValueError("The vocabulary is too large for the pair code")
    folder = out / "panels" / name
    write_lines(folder / "extra_names.txt", words.names[base:])
    if name != "comparison":
        write_lines(folder / "extra_typed.txt", words.typed[len(read_lines(text / "typed.txt")):])
    save_panel(folder, records, len(words.names))
    write_json(folder / "counts.json", count(records))
    log(f"{len(records)} records of the {name} panel, {len(words.names) - base} words not seen before")


# ---------------------------------------------------------------- reading the files back

class Panel:
    """Records laid end to end. Paragraph p covers words[start[p]:end[p]]."""

    def __init__(self, folder):
        self.name = folder.name
        self.words = read_array(folder / "words.bin", "i")
        self.old = read_array(folder / "old.bin", "i")
        self.form = read_array(folder / "form.bin", "i")
        self.flag = read_array(folder / "flag.bin", "B")
        flat = read_array(folder / "paragraphs.bin", "i")
        self.start, self.end, self.record = flat[0::5], flat[1::5], flat[2::5]
        self.number, self.first_old = flat[3::5], flat[4::5]
        self.records = read_json(folder / "records.json")
        self.offsets = read_array(folder / "offsets.bin", "i")
        self.postings = read_array(folder / "postings.bin", "i")
        self.labels, self.family, ranges = [], [], []
        for n, r in enumerate(self.records):
            if not self.labels or self.labels[-1] != r[1]:
                self.labels.append(r[1])
                ranges.append([n, n])
            ranges[-1][1] = n + 1
            self.family.append(len(self.labels) - 1)
        self.of_family = [range(a, b) for a, b in ranges]        # records of each family

    def text(self, p):
        return self.words[self.start[p]:self.end[p]].tolist()

    def paragraphs(self, family):
        first = self.records[self.of_family[family][0]][4]
        last = self.records[self.of_family[family][-1]][5]
        return range(first, last)

    def place(self, i):
        """The record, paragraph and both word numbers of a word, all counted from 1."""
        p = bisect_right(self.start, i) - 1
        return dict(pin=self.records[self.record[p]][0], paragraph=self.number[p],
                    word=self.old[i] - self.first_old[p] + 1, record_word=self.old[i])

    def find(self, pattern, mark, members):
        """Every place where the marks of consecutive words in one paragraph equal `pattern`."""
        costs = [sum(self.offsets[w + 1] - self.offsets[w] for w in members(c)
                     if w + 1 < len(self.offsets)) for c in pattern]
        j = costs.index(min(costs))
        size, words = len(pattern), self.words
        for w in members(pattern[j]):
            if w + 1 >= len(self.offsets):
                continue
            for t in range(self.offsets[w], self.offsets[w + 1]):
                i = self.postings[t] - j
                if i < 0 or i + size > len(words):
                    continue
                if all(mark(words[i + k]) == pattern[k] for k in range(size)):
                    p = bisect_right(self.start, i) - 1
                    if i + size <= self.end[p]:
                        yield i, p


class Text:
    """The vocabulary and the counts of the searched part."""

    def __init__(self, out):
        folder = out / "text"
        self.folder = folder
        self.names = read_lines(folder / "names.txt")
        self.size = len(self.names)
        keys = read_array(folder / "pair_keys.bin", "q")
        self.pairs = dict(zip(keys, read_array(folder / "pair_counts.bin", "i")))
        self._words = read_array(folder / "family_words.bin", "i")
        self._pairs = read_array(folder / "family_pairs.bin", "q")
        self._word_offsets = read_array(folder / "family_word_offsets.bin", "i")
        self._pair_offsets = read_array(folder / "family_pair_offsets.bin", "i")
        self.count = len(self._word_offsets) - 1

    def family_words(self, f):
        return self._words[self._word_offsets[f]:self._word_offsets[f + 1]]

    def family_pairs(self, f):
        return self._pairs[self._pair_offsets[f]:self._pair_offsets[f + 1]]
