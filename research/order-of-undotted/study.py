#!/usr/bin/env python3
"""Do undotted words hold together across the gaps? plan.md gives the design.

    python3 -B study.py RAW OUT

RAW must hold records.csv and forms.tsv. records.tsv and reserved.txt are used if present.
The other files decide how far the run goes:
    no plants.tsv        write OUT/preparation for the writer of the planted passages
    plants.tsv           verify every passage and write the blind packet
    answers.tsv          score the packet
    plants-repeat.tsv    after a pass, write the packet for the repeat
    answers-repeat.tsv   score the repeat
OUT must be new or empty. summary.json is written even when the run stops.
"""
import csv
import hashlib
import json
import random
import sys
import traceback
import unicodedata
from collections import Counter, defaultdict, namedtuple
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

SEED = 1357556
PANELS = ("BB", "BH", "AB")
EXCLUDED = ("BB00432", "BB00266", "BH00234", "BH00002", "BH00012", "BH00031")
SPECIMEN, FIRST, LAST = "BB00432", 5, 324
PER_PANEL = 10   # families from each panel in a round
PLANTS = 10      # planted passages in a round
READERS = 3
FLIPS = 10000
DRAWS = 1000     # comparison streams tried before a paragraph is given up
LISTED = 4000    # word forms supplied to the writer

NOTE = ("The p-value assumes that, without an effect, each family's score is as likely to be "
        "negative as positive. The design does not randomize which words have dots, so this is "
        "an assumption. The p-value describes the scores and does not prove intention. A "
        "preferred order need not mean anything.")

READER = """\
Each card gives the same words in two orders, A and B. Choose the order that reads better.
You must choose one on every card. Then write what it says, or "nothing".

Please work alone. In your answer sheet, put A or B under choice and your own words under
reading. The card numbers are already filled in."""

WRITER = """\
Short passages to write

Please write one short passage for each row of requests.tsv, using only letters that have no
dots. Do not look anything up in the source collection, and do not take part in the reading
test that follows.

The columns of requests.tsv:
  id        copy this into your file
  language  ar is Arabic, fa is Persian, and either leaves the choice to you
  words     the exact number of words
  groups    how the program will later cut the passage, as numbers of neighbouring words

For each row:
1. Write a new, connected passage that makes sense when read straight through. Do not quote.
2. Take the words from vocabulary.tsv. You may repeat words and add vowel marks. The number
   beside each word is its count in the collection.
3. Use no dotted letter. ی is allowed only at the end of a word or before a half-space.
   ة is not allowed. Use no punctuation.
4. Write naturally, without shaping the passage around the groups. If several groups have
   the same wording, there may be no other order for them. The program will say so.

Save the passages as plants.tsv, in UTF-8 and without a header. Each passage is one line, with
a tab after the id and a tab before its meaning in English. This line only shows the format:

P00\tرسم الولد الماهر دارا وسماء\tThe skilful boy drew a house and a sky.

Return plants.tsv to whoever sent you this. It goes in RAW for the next run of study.py, which
needs a new OUT. Every passage is checked. If one fails, the report names the passage and the
problem, and no packet is made.
"""

Card = namedtuple("Card", "source kind runs order half side")


class Stop(Exception):
    """Ends the run. Its argument is the list of problems to report."""


@dataclass
class Source:
    """A paragraph, its undotted runs and what was drawn from it."""
    panel: str
    lang: str
    family: str
    pin: str
    n: int
    words: list
    runs: list            # (start, length) of each undotted run
    name: str = ""
    placed: list = None   # the same lengths placed at random, for the comparison
    orders: dict = None   # kind of stream -> altered order of its runs


# ------------------------------------------------------------------ letters

def chars(codes):
    return "".join(chr(int(c, 16)) for c in codes.split())


# ء آ أ ؤ إ ئ ا ٱ ح د ر س ص ط ع ك ک گ ل م ه ۀ و ى
UNDOTTED = frozenset(chars("0621 0622 0623 0624 0625 0626 0627 0671 062D 062F 0631 0633 "
                           "0635 0637 0639 0643 06A9 06AF 0644 0645 0647 06C0 0648 0649"))
# ب پ ت ة ث ج چ خ ذ ز ژ ش ض ظ غ ف ق ن
DOTTED = frozenset(chars("0628 067E 062A 0629 062B 062C 0686 062E 0630 0632 0698 0634 "
                         "0636 0638 063A 0641 0642 0646"))
YA = frozenset(chars("064A 06CC"))   # ي ی: undotted when final, dotted elsewhere
HAMZA, HAMZA_ABOVE, YA_HAMZA, MAKSURA, TATWEEL, ZWNJ = chars("0621 0654 0626 0649 0640 200C")
CHOOSABLE = {"undotted", "dotted", "mixed"}

# Wording is compared without hamza, ZWNJ or typing differences between forms of a letter.
FOLD = dict(zip(map(ord, chars("0622 0623 0625 0671 0624 0626 064A 0649 0643 0629 06C0")),
                chars("0627 0627 0627 0627 0648 06CC 06CC 06CC 06A9 0647 0647")))
FOLD[ord(ZWNJ)] = None

# Number in checks.txt, code points, required class. Letters mark variants stated there.
CHECKS = (
    ("1", "0627 06AF 0631", "undotted"),
    ("2", "06AF 0641 062A", "mixed"),
    ("3", "0639 0644 06CC", "undotted"),
    ("3a", "0639 0644 0649", "undotted"),
    ("3b", "0639 0644 064A", "undotted"),
    ("4", "0627 06CC", "undotted"),
    ("5", "0645 0627 062D 064A", "undotted"),
    ("6", "0641 064A", "mixed"),
    ("7", "0639 0644 064A 0647", "mixed"),
    ("8", "0645 06CC 200C 0631 0648 062F", "undotted"),
    ("8a", "0645 06CC 0631 0648 062F", "mixed"),
    ("9", "0623 0648 0644 0626 0643", "undotted"),
    ("9a", "0623 0648 0644 064A 0654 0643", "undotted"),
    ("9b", "0623 0648 0644 06CC 0654 0643", "undotted"),
    ("10", "0631 062D 0645 0629", "mixed"),
    ("11", "0647 0645 06C0", "undotted"),
    ("11a", "0647 0645 0647 0654", "undotted"),
    ("12", "064A 0642 064A 0646", "dotted"),
)


def plain(token):
    """NFKC, ya with a separate hamza mark read as its hamza form, no marks or tatweel."""
    out, base = [], None
    for c in unicodedata.normalize("NFKC", token):
        if unicodedata.category(c) == "Mn":
            if c == HAMZA_ABOVE and (base in YA or base == MAKSURA):
                out[-1] = YA_HAMZA
        else:
            base = c
            if c != TATWEEL:
                out.append(c)
    return "".join(out)


def letter(s, i):
    """Class of character i in a plain form. None for ZWNJ, which only shapes its neighbours."""
    c = s[i]
    if c == ZWNJ:
        return None
    if c in YA:
        return "undotted" if i + 1 == len(s) or s[i + 1] in (ZWNJ, HAMZA) else "dotted"
    if c in UNDOTTED:
        return "undotted"
    return "dotted" if c in DOTTED else "unlisted"


@lru_cache(None)
def classify(token):
    """undotted, dotted or mixed. Any other answer means the token is never chosen."""
    s = plain(token)
    seen = {letter(s, i) for i in range(len(s))} - {None}
    if not seen:
        return "without letters"
    if "unlisted" in seen:
        return "unlisted"
    return "mixed" if len(seen) == 2 else seen.pop()


@lru_cache(None)
def fold(token):
    """One key for one wording, whatever its marks and typing."""
    return plain(token).translate(FOLD)


def inner_maksura(token):
    """Is there a U+0649 before another letter? There it may be a typist's form of dotted ya."""
    s = plain(token)
    return any(c == MAKSURA and s[i + 1:i + 2] not in ("", ZWNJ, HAMZA) for i, c in enumerate(s))


def describe(c):
    return f"U+{ord(c):04X} {unicodedata.name(c, 'unnamed')}"


def blockers(token):
    """The characters that keep a token from being undotted."""
    s = plain(token)
    found = [describe(s[i]) for i in range(len(s)) if letter(s, i) in ("dotted", "unlisted")]
    return ", ".join(found) or "it has no letters"


def check_spelling():
    rows = []
    for number, codes, required in CHECKS:
        word = chars(codes)
        got = classify(word)
        rows.append({"check": number, "word": word, "code_points": codes,
                     "required": required, "got": got, "passes": got == required})
    return rows


def check_specimen(path):
    """Words 5-324 of BB00432 must all be undotted."""
    rows = sorted((n, words) for _, n, words in paragraphs(path, SPECIMEN))
    words = [w for _, ws in rows for w in ws]
    kinds = [classify(w) for w in words]
    body = range(FIRST - 1, min(LAST, len(words)))
    failures = [f"{SPECIMEN} word {i + 1} ({words[i]}) is {kinds[i]}: {blockers(words[i])}."
                for i in body if kinds[i] != "undotted"]
    if len(words) < LAST:
        failures.append(f"{SPECIMEN} has {len(words)} words in forms.tsv, but word {LAST} is needed.")
    runs = stretches(k == "undotted" for k in kinds)
    return {"pin": SPECIMEN, "words": f"{FIRST}-{LAST}", "words_in_record": len(words),
            "undotted": sum(kinds[i] == "undotted" for i in body),
            "required": LAST - FIRST + 1, "passes": not failures, "failures": failures,
            "longest_undotted_run": spans([max(runs, key=lambda r: r[1])]) if runs else ""}


# ------------------------------------------------------------------ files

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def table(header, rows):
    return "".join("\t".join(map(str, r)) + "\n" for r in [header, *rows])


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2, default=str) + "\n"


def rows_of(path):
    """Line number and stripped cells of each non-blank line of a small tab-separated file."""
    for n, line in enumerate(path.read_text(encoding="utf-8-sig").split("\n"), 1):
        row = [c.strip() for c in line.split("\t")]
        if any(row):
            yield n, row


def paragraphs(path, only=None, skipped=None):
    """Pin, paragraph number and words of each row of forms.tsv."""
    with path.open(encoding="utf-8-sig", newline="\n") as f:
        for line in f:
            if only and not line.startswith(only + "\t"):
                continue
            row = line.rstrip("\r\n").split("\t")
            words = [w for w in row[2:] if w.strip()]
            if words and row[1].strip().isdigit():
                yield row[0].strip(), int(row[1]), words
            elif skipped is not None:
                skipped["rows without a paragraph number" if words else "rows without words"] += 1


def read_records(path):
    """Pin -> family, panel, language."""
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        lacking = {"pin", "family", "panel", "lang"} - set(rows.fieldnames or ())
        if lacking:
            raise Stop([f"records.csv has no column named {', '.join(sorted(lacking))}."])
        out = {}
        for r in rows:
            pin, family, panel, lang = ((r[k] or "").strip()
                                        for k in ("pin", "family", "panel", "lang"))
            out[pin] = (family or pin, panel, lang or "-")
        return out


def barred_families(raw, meta):
    """Family -> why it is left out, and the listed IDs that records.csv does not contain."""
    listed = dict.fromkeys(EXCLUDED, "named in the plan")
    if (raw / "reserved.txt").is_file():
        for _, row in rows_of(raw / "reserved.txt"):
            listed.setdefault(" ".join(row).split()[0], "reserved by the prior trial")
    panels = defaultdict(set)
    for family, panel, _ in meta.values():
        panels[family].add(panel)
    out = {}
    for i, why in listed.items():
        out[i] = why
        if i in meta:
            out[meta[i][0]] = why
    for family, found in panels.items():
        if len(found) > 1:
            out.setdefault(family, "in more than one panel")
    return out, [i for i in listed if i not in meta and i not in panels]


def scan(path, meta, barred):
    """Read every paragraph once: the eligible ones, word counts, lengths and the census."""
    forms = {p: Counter() for p in PANELS}
    fate = {p: Counter() for p in PANELS}
    eligible = {p: defaultdict(list) for p in PANELS}
    lengths, skipped = defaultdict(dict), Counter()
    for pin, n, words in paragraphs(path, skipped=skipped):
        family, panel, lang = meta.get(pin, ("", "", ""))
        if panel not in PANELS:
            skipped["paragraphs with no panel in records.csv"] += 1
            continue
        if n in lengths[pin]:
            skipped["repeated paragraph numbers"] += 1
            continue
        lengths[pin][n] = len(words)
        forms[panel].update(words)
        flags = [classify(w) == "undotted" for w in words]
        k = sum(flags)
        if family in barred:
            why = "family left out"
        elif k < 8:
            why = "fewer than 8 undotted words"
        elif k > 16:
            why = "more than 16 undotted words"
        elif 2 * k > len(words):
            why = "more than half undotted"
        elif len(stretches(flags)) < 4:
            why = "fewer than four runs"
        else:
            why = "eligible"
            eligible[panel][family].append(Source(
                panel, lang, family, pin, n, [sys.intern(w) for w in words], stretches(flags)))
        fate[panel][why] += 1

    classes, strange, inner = {p: Counter() for p in PANELS}, Counter(), Counter()
    for p in PANELS:
        for token, count in forms[p].items():
            kind = classify(token)
            classes[p][kind] += count
            if kind == "undotted" and inner_maksura(token):
                inner[p] += count
            elif kind == "unlisted":
                s = plain(token)
                for i in range(len(s)):
                    if letter(s, i) == "unlisted":
                        strange[describe(s[i])] += count
    census = {
        "records": len(lengths),
        "paragraphs": sum(map(len, lengths.values())),
        "words": sum(sum(c.values()) for c in forms.values()),
        "skipped": skipped,
        "words_by_class": classes,
        "undotted_words_with_U+0649_inside": inner,
        "characters_outside_the_letter_table": dict(strange.most_common(40)),
        "paragraphs_by_first_unmet_condition": fate,
        "families_with_an_eligible_paragraph": {p: len(eligible[p]) for p in PANELS},
    }
    return eligible, forms, lengths, census


def compare_lengths(path, lengths):
    """Do records.tsv and forms.tsv agree on the length of every paragraph?"""
    if not path.is_file():
        return "records.tsv is absent"
    compared, differ = 0, []
    try:
        with path.open(encoding="utf-8-sig") as f:
            for line in f:
                head = line.split(None, 5)
                if not head:
                    continue
                n = int(head[4])
                ends = [0] + [int(x) for x in head[5].split(None, n + 1)[:n]]
                there = {i: b - a for i, (a, b) in enumerate(zip(ends, ends[1:]), 1) if b > a}
                compared += 1
                if there != lengths.get(head[0], {}):
                    differ.append(head[0])
    except (ValueError, IndexError) as error:
        return f"records.tsv does not have the expected layout after {compared} records: {error}"
    return {"records_compared": compared, "records_that_differ": len(differ),
            "examples": differ[:20]}


def vocabulary(forms):
    """All undotted wordings, and a list of (commonest written form, count), commonest first."""
    total, written = Counter(), defaultdict(Counter)
    for counts in forms.values():
        for token, count in counts.items():
            if classify(token) == "undotted":
                total[fold(token)] += count
                written[fold(token)][plain(token).strip(ZWNJ)] += count
    ranked = sorted(total, key=lambda k: (-total[k], k))
    return set(total), [(min(written[k], key=lambda w: (-written[k][w], w)), total[k])
                        for k in ranked]


# ------------------------------------------------------------------ streams

def stretches(flags):
    """(start, length) of each unbroken stretch of true flags."""
    out, start = [], None
    for i, flag in enumerate([*flags, False]):
        if flag and start is None:
            start = i
        elif not flag and start is not None:
            out.append((start, i - start))
            start = None
    return out


def spans(runs):
    """Word positions, counted from 1."""
    return " ".join(str(a + 1) if k == 1 else f"{a + 1}-{a + k}" for a, k in runs)


def cut(words, runs):
    return [words[a:a + k] for a, k in runs]


def rank(text):
    return hashlib.sha256(f"{SEED}:{text}".encode()).hexdigest()


def place(length, runs, rng):
    """The same run lengths in order, uniformly at random, at least one word apart."""
    free = length - sum(k for _, k in runs)
    out, used = [], 0
    for before, (_, k) in zip(sorted(rng.sample(range(free + 1), len(runs))), runs):
        out.append((before + used, k))
        used += k
    return out


def arrange(runs, rng):
    """A random altered order and the number of allowed ones. The order is None if none exists.

    The first run stays first, and no two runs follow each other whose wordings did so in the
    original. ways() counts the allowed completions, so all allowed orders are equally likely.
    """
    wording = [tuple(map(fold, r)) for r in runs]
    kinds = sorted(set(wording))
    seq = [kinds.index(w) for w in wording]
    joins = set(zip(seq, seq[1:]))
    start = tuple(seq[1:].count(i) for i in range(len(kinds)))

    def options(last, left):
        return [(i, left[:i] + (left[i] - 1,) + left[i + 1:])
                for i in range(len(left)) if left[i] and (last, i) not in joins]

    @lru_cache(None)
    def ways(last, left):
        return sum(ways(*o) for o in options(last, left)) if any(left) else 1

    total = ways(seq[0], start)
    original = [w for r in wording for w in r]
    for _ in range(100 if total else 0):   # again if other cuts happen to give the same text
        last, left, order, pool = seq[0], start, [0], defaultdict(list)
        for i in rng.sample(range(1, len(seq)), len(seq) - 1):
            pool[seq[i]].append(i)
        while any(left):
            pick = rng.randrange(ways(last, left))
            for i, rest in options(last, left):
                if pick < ways(i, rest):
                    break
                pick -= ways(i, rest)
            last, left = i, rest
            order.append(pool[i].pop())
        if [w for i in order for w in wording[i]] != original:
            return order, total
    return None, total


def prepare(s):
    """Fix the comparison stream and both altered orders. False if the paragraph allows none."""
    where = f"{s.pin}:{s.n}"
    order, _ = arrange(cut(s.words, s.runs), random.Random(f"{SEED}:undotted:{where}"))
    if order is None:
        return False
    rng = random.Random(f"{SEED}:comparison:{where}")
    for _ in range(DRAWS):
        placed = place(len(s.words), s.runs, rng)
        runs = cut(s.words, placed)
        if placed == s.runs or not all(classify(w) in CHOOSABLE for r in runs for w in r):
            continue
        other, _ = arrange(runs, rng)
        if other is not None:
            s.placed, s.orders = placed, {"undotted": order, "comparison": other}
            return True
    return False


def select(eligible):
    """Two disjoint rounds, each with test paragraphs and then spares for planted passages."""
    queue = {p: iter(sorted(eligible[p], key=rank)) for p in PANELS}
    rounds, passed_over = [], []

    def ranked(panel, family):
        return sorted(eligible[panel][family], key=lambda s: rank(f"{s.pin}:{s.n}"))

    for done in (0, 1):
        items, spares = [], []
        for p in PANELS:
            chosen = []
            while len(chosen) < PER_PANEL:
                family = next(queue[p], None)
                if family is None:
                    break
                source = next(filter(prepare, ranked(p, family)), None)
                if source is None:
                    passed_over.append(family)
                    continue
                chosen.append(source)
                source.name = f"{p}-{PER_PANEL * done + len(chosen):02d}"
            items += chosen
        turn = list(PANELS)
        while turn and len(spares) < PLANTS:
            p = turn.pop(0)
            family = next(queue[p], None)
            if family is not None:
                turn.append(p)
                spares.append(ranked(p, family)[0])
                spares[-1].name = f"P{PLANTS * done + len(spares):02d}"
        rounds.append((items, spares))
    return rounds, passed_over


# ------------------------------------------------------------------ planted passages

def requests(spares):
    return table(["id", "language", "words", "groups"],
                 [[s.name, s.lang if s.lang in ("ar", "fa") else "either",
                   sum(k for _, k in s.runs), " ".join(str(k) for _, k in s.runs)]
                  for s in spares])


def read_plants(path):
    """ID, words and meaning of each passage."""
    out = []
    for _, row in rows_of(path):
        row += [""] * (3 - len(row))
        if row[0].lower() != "id":
            out.append((row[0], row[1].split(), row[2]))
    return out


def longest_shared(path, passages):
    """Length of each passage's longest stretch that stands as consecutive words in the corpus."""
    grams = defaultdict(set)
    for i, words in passages.items():
        keys = [fold(w) for w in words]
        for a in range(len(keys)):
            for b in range(a + 2, len(keys) + 1):
                grams[tuple(keys[a:b])].add(i)
    best = dict.fromkeys(passages, 1)
    for _, _, words in paragraphs(path):
        for a, k in stretches(classify(w) == "undotted" for w in words):
            keys = [fold(w) for w in words[a:a + k]]
            for s in range(k - 1):
                n = 2
                while s + n <= k and tuple(keys[s:s + n]) in grams:
                    for i in grams[tuple(keys[s:s + n])]:
                        best[i] = max(best[i], n)
                    n += 1
    return best


def verify(rows, spares, attested, listed, path, used):
    """Check every planted passage. Returns the passages by ID, a report and the problems."""
    spare = {s.name: s for s in spares}
    given = Counter(i for i, _, _ in rows)
    problems = [f"{i}: no passage was given." for i in spare if i not in given]
    for i, count in given.items():
        if i not in spare:
            problems.append(f"{i or '(blank)'}: this ID was not requested.")
        elif count > 1:
            problems.append(f"{i}: given {count} times.")
    rows = [r for r in rows if r[0] in spare]
    shared = longest_shared(path, {i: words for i, words, _ in rows})
    plants, report = {}, []
    for i, words, meaning in rows:
        source, bad, count = spare[i], [], 0
        need = sum(k for _, k in source.runs)
        if len(words) != need:
            bad.append(f"it has {len(words)} words, but {need} were requested.")
        for n, w in enumerate(words, 1):
            if classify(w) != "undotted":
                bad.append(f"word {n} ({w}) is {classify(w)}: {blockers(w)}.")
            elif fold(w) not in attested:
                bad.append(f"word {n} ({w}) is undotted but does not occur in the corpus.")
        if used.setdefault(tuple(map(fold, words)), i) != i:
            bad.append(f"it has the same wording as {used[tuple(map(fold, words))]}.")
        if len(words) > 1 and shared[i] == len(words):
            bad.append("the whole passage already stands in the corpus, so it is not new.")
        if not bad:
            # Put it in the spare paragraph and extract it like any other undotted stream.
            filled = list(source.words)
            for at, w in zip((j for a, k in source.runs for j in range(a, a + k)), words):
                filled[at] = w
            found = stretches(classify(w) == "undotted" for w in filled)
            runs = cut(filled, found)
            if found != source.runs or [w for r in runs for w in r] != words:
                bad.append("the extraction does not return it unchanged from its paragraph.")
            else:
                order, count = arrange(runs, random.Random(f"{SEED}:planted:{i}"))
                if order is None:
                    bad.append("its groups repeat so much that no altered order is allowed.")
                plants[i] = (source, runs, order)
        report.append({
            "id": i, "passes": not bad, "words": len(words), "words_requested": need,
            "undotted_words": sum(classify(w) == "undotted" for w in words),
            "words_found_in_corpus": sum(classify(w) == "undotted" and fold(w) in attested
                                         for w in words),
            "words_not_in_the_supplied_list": sum(fold(w) not in listed for w in words),
            "longest_stretch_shared_with_the_corpus": shared[i],
            "allowed_altered_orders": count, "meaning_given": bool(meaning)})
        problems += [f"{i}: {b}" for b in bad]
    return plants, report, problems


# ------------------------------------------------------------------ packet

def balanced(n, rng):
    """Zeros and ones in equal numbers, in random order."""
    bits = [i % 2 for i in range(n)]
    rng.shuffle(bits)
    return bits


def deal(number, items, plants):
    """All cards in reading order. Both cards from one paragraph never share a half."""
    rng = random.Random(f"{SEED}:cards:{number}")
    cards = []
    for p in PANELS:
        group = [s for s in items if s.panel == p]
        halves = balanced(len(group), rng)
        for kind in ("undotted", "comparison"):
            for s, half, side in zip(group, halves, balanced(len(group), rng)):
                runs = cut(s.words, s.runs if kind == "undotted" else s.placed)
                cards.append(Card(s, kind, runs, s.orders[kind],
                                  half if kind == "undotted" else 1 - half, side))
    halves, sides = balanced(len(plants), rng), balanced(len(plants), rng)
    for (s, runs, order), half, side in zip(plants, halves, sides):
        cards.append(Card(s, "planted", runs, order, half, side))
    first, second = ([c for c in cards if c.half == h] for h in (0, 1))
    rng.shuffle(first)
    rng.shuffle(second)
    return first + second


def two_orders(runs, order):
    """A stream in its original order and in its altered order."""
    return [" ".join(w for i in o for w in runs[i]) for o in (range(len(runs)), order)]


def shown(card):
    """The text under A and under B. The original is A when side is 0."""
    original, altered = two_orders(card.runs, card.order)
    return (altered, original) if card.side else (original, altered)


def audit(cards):
    """Recheck every finished card against the design. Returns the problems."""
    problems, halves = [], defaultdict(set)
    for n, c in enumerate(cards, 1):
        s = c.source
        at = s.placed if c.kind == "comparison" else s.runs
        before = [tuple(map(fold, r)) for r in c.runs]
        after = [before[i] for i in c.order]
        kinds = {classify(w) for r in c.runs for w in r}
        if c.kind == "comparison":
            right_words = kinds <= CHOOSABLE and kinds != {"undotted"}
        else:
            right_words = kinds == {"undotted"}
        a, b = shown(c)
        holds = {
            "first run first": c.order[0] == 0,
            "every run used once": sorted(c.order) == list(range(len(c.runs))),
            "no original join left": not set(zip(before, before[1:])) & set(zip(after, after[1:])),
            "same words in two orders": a != b and sorted(a.split()) == sorted(b.split()),
            "run lengths of the undotted stream": [len(r) for r in c.runs] == [k for _, k in s.runs],
            "a gap between runs": all(x + k < y for (x, k), (y, _) in zip(at, at[1:])),
            "the right kind of words": right_words,
        }
        problems += [f"Card {n} fails the check: {what}." for what, ok in holds.items() if not ok]
        if c.kind != "planted":
            halves[s.name].add(c.half)
    problems += [f"{name}: both cards are in one half." for name, h in halves.items() if len(h) < 2]
    return problems


def packet(cards):
    """The cards as text, and a code that ties answers to them."""
    lines = ["# Reading cards", "", READER, ""]
    for n, card in enumerate(cards, 1):
        a, b = shown(card)
        lines += [f"## {n}", "", "**A**", "", a, "", "**B**", "", b, ""]
    text = "\n".join(lines)
    return text, hashlib.sha256(text.encode()).hexdigest()[:12]


def answer_sheet(code, reader, count):
    return table(["packet", "reader", "card", "choice", "reading"],
                 [[code, reader, n, "", ""] for n in range(1, count + 1)])


def private_key(cards):
    return table(["card", "item", "kind", "original_order", "runs_in_altered_order"],
                 [[n, c.source.name, c.kind, "AB"[c.side], " ".join(str(i + 1) for i in c.order)]
                  for n, c in enumerate(cards, 1)])


def coordinates(items, spares):
    """Where each stream lies, as word positions in its paragraph. No text."""
    return table(["item", "panel", "language", "family", "pin", "paragraph",
                  "words_in_paragraph", "undotted", "comparison"],
                 [[s.name, s.panel, s.lang, s.family, s.pin, s.n, len(s.words),
                   spans(s.runs), spans(s.placed or [])] for s in [*items, *spares]])


def pairs(items):
    """The test pairs of the repeat, for the withheld folder."""
    return table(["item", "kind", "original_order", "altered_order"],
                 [[s.name, kind, *two_orders(cut(s.words, runs), s.orders[kind])]
                  for s in items
                  for kind, runs in (("undotted", s.runs), ("comparison", s.placed))])


def profile(items):
    """Counts that describe the chosen paragraphs without showing them."""
    streams = [[w for r in cut(s.words, s.runs) for w in r] for s in items]
    return {
        "languages": Counter(f"{s.panel} {s.lang}" for s in items),
        "undotted_streams_that_change_if_final_ya_is_dotted":
            sum(any(YA & set(plain(w)) for w in stream) for stream in streams),
        "undotted_streams_with_U+0649_inside_a_word":
            sum(any(map(inner_maksura, stream)) for stream in streams),
        "undotted_streams_worded_like_another":
            len(streams) - len({tuple(map(fold, stream)) for stream in streams}),
        "undotted_streams_that_reach_the_paragraph_end":
            sum(sum(s.runs[-1]) == len(s.words) for s in items),
        "comparison_streams_that_reach_the_paragraph_end":
            sum(sum(s.placed[-1]) == len(s.words) for s in items),
    }


# ------------------------------------------------------------------ answers

def read_answers(path, code, count):
    """Reader -> card -> (choice, reading), and whatever prevents scoring."""
    readers, problems = defaultdict(dict), []
    for n, row in rows_of(path):
        if row[0] == "packet":
            continue
        given, reader, card, choice, *reading = row + [""] * (5 - len(row))
        choice = choice.upper()
        if given != code:
            problems.append(f"Line {n}: packet code {given or '(blank)'} should be {code}.")
        elif not reader or not card.isdigit() or not 1 <= int(card) <= count:
            problems.append(f"Line {n}: a reader and a card from 1 to {count} are needed.")
        elif choice not in ("A", "B"):
            problems.append(f"Line {n}: reader {reader} must choose A or B on card {card}.")
        elif int(card) in readers[reader]:
            problems.append(f"Line {n}: reader {reader} has already answered card {card}.")
        else:
            readers[reader][int(card)] = (choice, " ".join(reading).strip())
    if len(readers) != READERS:
        problems.append(f"{READERS} readers are needed, and {len(readers)} were found.")
    for reader, answers in sorted(readers.items()):
        missing = [n for n in range(1, count + 1) if n not in answers]
        if missing:
            problems.append(f"Reader {reader} has no usable answer on cards {missing}.")
    return readers, problems


def decide(number, cards, readers):
    """Apply the decision rule in plan.md."""
    scores, right, asked = defaultdict(int), Counter(), Counter()
    for n, c in enumerate(cards, 1):
        k = sum(answers[n][0] == "AB"[c.side] for answers in readers.values())
        group = c.kind if c.kind == "planted" else f"{c.kind} {c.source.panel}"
        right[group] += k
        asked[group] += len(readers)
        if c.kind != "planted":
            scores[c.source.name] += k if c.kind == "undotted" else -k
    test = [s for name, s in scores.items() if name[:2] != "AB"]
    control = [s for name, s in scores.items() if name[:2] == "AB"]
    mean_test = sum(test) / len(test) if test else None
    mean_control = sum(control) / len(control) if control else None
    rng = random.Random(f"{SEED}:signs:{number}")
    high = sum(sum(rng.choice((s, -s)) for s in test) >= sum(test) for _ in range(FLIPS))
    p = (high + 1) / (FLIPS + 1)
    if not asked["planted"] or 5 * right["planted"] < 4 * asked["planted"]:
        outcome = "void"
    elif test and control and mean_test > max(0, mean_control) and p <= 0.05:
        outcome = "pass"
    else:
        outcome = "not supported"
    result = {
        "outcome": outcome,
        "planted_judgments_right": f"{right['planted']} of {asked['planted']}",
        "mean_score_BB_and_BH": mean_test, "families_BB_and_BH": len(test),
        "mean_score_AB": mean_control, "families_AB": len(control),
        "one_sided_p_from_sign_flips": p,
        "original_order_chosen": {g: f"{right[g]} of {asked[g]}" for g in sorted(asked)},
        "family_scores": dict(sorted(scores.items())),
        "note": NOTE,
    }
    if number == 1 and outcome == "pass":
        result["next"] = "Support is claimed only if the repeat also passes."
    return result


def published(cards, readers):
    """Every pair and every answer, with its source."""
    names = sorted(readers)
    header = ["card", "item", "kind", "family", "pin", "paragraph", "original_order", "A", "B"]
    header += [f"{what} {name}" for name in names for what in ("choice", "reading")]
    rows = []
    for n, c in enumerate(cards, 1):
        s = c.source
        rows.append([n, s.name, c.kind, s.family, s.pin, s.n, "AB"[c.side], *shown(c),
                     *(x for name in names for x in readers[name][n])])
    return table(header, rows)


# ------------------------------------------------------------------ run

def run(raw, summary):
    """Go as far as the files in RAW allow and return the files to write."""
    for name in ("records.csv", "forms.tsv"):
        if not (raw / name).is_file():
            raise Stop([f"{raw / name} is missing."])
    names = ("records.csv", "forms.tsv", "records.tsv", "reserved.txt", "plants.tsv",
             "answers.tsv", "plants-repeat.tsv", "answers-repeat.tsv")
    summary["sha256"] = {n: digest(raw / n) for n in names if (raw / n).is_file()}
    summary["sha256"]["study.py"] = digest(Path(__file__))

    checks, specimen = check_spelling(), check_specimen(raw / "forms.tsv")
    summary["spelling_checks"], summary["specimen"] = checks, specimen
    failed = [f"Check {c['check']} ({c['word']}) must be {c['required']} but is {c['got']}."
              for c in checks if not c["passes"]] + specimen["failures"]
    if failed:
        raise Stop(["The letter rules failed, so nothing was extracted. "
                    f"{sum(c['passes'] for c in checks)} of {len(checks)} spellings passed, and "
                    f"{specimen['undotted']} of {specimen['required']} specimen words are undotted.",
                    *failed])

    meta = read_records(raw / "records.csv")
    barred, unknown = barred_families(raw, meta)
    eligible, forms, lengths, census = scan(raw / "forms.tsv", meta, barred)
    rounds, passed_over = select(eligible)
    attested, words = vocabulary(forms)
    agreement = compare_lengths(raw / "records.tsv", lengths)
    families = {family for family, _, _ in meta.values()}
    census["families_left_out"] = Counter(why for f, why in barred.items() if f in families)
    census["families_passed_over_because_no_order_was_allowed"] = len(passed_over)
    census["undotted_word_forms"] = len(words)
    census["paragraph_lengths_against_records_tsv"] = agreement

    summary["notices"] = notices = []
    if not (raw / "reserved.txt").is_file():
        notices.append("reserved.txt is absent, so the sample may overlap the prior trial.")
    if unknown:
        notices.append(f"Listed for exclusion but not in records.csv: {', '.join(unknown)}.")
    if isinstance(agreement, str) or agreement["records_that_differ"]:
        notices.append("records.tsv does not confirm every paragraph length. See the census.")
    for number, (items, spares) in enumerate(rounds, 1):
        have = Counter(s.panel for s in items)
        notices += [f"Round {number}: only {have[p]} of {PER_PANEL} families in {p}."
                    for p in PANELS if have[p] < PER_PANEL]
        if len(spares) < PLANTS:
            notices.append(f"Round {number}: only {len(spares)} of {PLANTS} spare paragraphs.")
    # Unchanged while the corpus and exclusions are, so planted passages cannot alter the sample.
    chosen = "".join(coordinates(*r) for r in rounds)
    summary["selection_sha256"] = hashlib.sha256(chosen.encode()).hexdigest()
    summary["census"] = census

    if not (raw / "plants.tsv").is_file():
        summary["status"] = "preparation written, no packet"
        return {"preparation/README.txt": WRITER,
                "preparation/requests.tsv": requests(rounds[0][1]),
                "preparation/vocabulary.tsv": table(["word", "count"], words[:LISTED]),
                "preparation/census.json": dump(census)}

    items, spares = rounds[1]
    files = {"withheld/pairs.tsv": pairs(items),
             "withheld/coordinates.tsv": coordinates(items, spares),
             "withheld/requests.tsv": requests(spares)}
    listed = {fold(w) for w, _ in words[:LISTED]}
    used, outcome = {}, None
    for number, (items, spares) in enumerate(rounds, 1):
        suffix, folder = ("", "") if number == 1 else ("-repeat", "repeat/")
        source, answers = raw / f"plants{suffix}.tsv", raw / f"answers{suffix}.tsv"
        if not source.is_file():
            break
        if number == 2 and outcome != "pass":
            notices.append(f"{source.name} was not used, because round 1 has not passed.")
            break
        plants, report, problems = verify(read_plants(source), spares, attested, listed,
                                          raw / "forms.tsv", used)
        summary["planted" + suffix] = report
        if problems:
            raise Stop([f"{source.name} failed its checks, so no packet was made.", *problems])
        cards = deal(number, items, [plants[s.name] for s in spares])
        problems = audit(cards)
        if problems:
            raise Stop(["The finished cards do not meet the design, so none were written.",
                        *problems])
        text, code = packet(cards)
        files[folder + "packet/cards.md"] = text
        for reader in range(1, READERS + 1):
            files[f"{folder}packet/answers-{reader}.tsv"] = answer_sheet(code, reader, len(cards))
        files[folder + "private-key.tsv"] = private_key(cards)
        files[folder + "coordinates.tsv"] = coordinates(items, spares)
        summary["packet" + suffix] = {
            "code": code, "cards": Counter(c.kind for c in cards), **profile(items),
            "handling": "Give readers the packet folder only."}
        summary["status"] = f"round {number}: packet written"
        if not answers.is_file():
            break
        readers, problems = read_answers(answers, code, len(cards))
        if problems:
            raise Stop([f"{answers.name} could not be scored.", *problems])
        result = decide(number, cards, readers)
        outcome = result["outcome"]
        summary["result" + suffix] = result
        files[folder + "results.tsv"] = published(cards, readers)
        summary["status"] = f"round {number}: {outcome}"
    return files


def main(args):
    if len(args) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    raw, out = map(Path, args)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        print(f"{out} is not an empty directory. Nothing was written.", file=sys.stderr)
        return 2
    summary, files, problems = {"status": ""}, {}, []
    try:
        files = run(raw, summary)
    except Stop as stop:
        problems = stop.args[0]
    except Exception:
        problems = ["Unexpected error.", *traceback.format_exc().splitlines()]
    if problems:
        summary["status"], summary["problems"] = "stopped", problems
    files["summary.json"] = dump(summary)
    for name, text in files.items():
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    print(summary["status"])
    for line in problems:
        print(line, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
