"""The reading test of plan.md: masked packets, separate keys, fixed ratings and the conclusion.

Every choice the plan leaves open is listed in specification.md. OUT is the folder of study.py.
READERS holds only what readers may see. KEYS must never reach them. The programs and the seed are
public, so the codes and orders come from a random mask that is kept with the keys.

  python3 -B research/opus-third/packet.py make COLLECTION OUT READERS KEYS
  ---- two readers fill in reader-1.csv and reader-2.csv ----
  python3 -B research/opus-third/packet.py fix KEYS READER1.csv READER2.csv        ratings checked and frozen
  python3 -B research/opus-third/packet.py second KEYS READERS2                    third reader and continuations
  ---- third reader fills in meaning.csv, the first two their next-1.csv and next-2.csv ----
  python3 -B research/opus-third/packet.py finish KEYS MEANING.csv NEXT1.csv NEXT2.csv
  python3 -B research/opus-third/packet.py conclude OUT KEYS                       the table of the plan

Python 3.9 or later, standard library only.
"""
import argparse
import csv
import io
import json
import random
import re
import secrets
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import study  # noqa: E402
from study import K, READ_SIDE, SEED, SHOW, digest, distance, fisher, load_json, save_json, write_new  # noqa: E402

ITEMS, EXTRA, PIECE, ORDERS = 32, 8, 5, 999
GAP, LEVEL, ORDINARY_ON, SHUFFLED_ON = Fraction(3, 10), 0.05, 6, 2
KINDS = ("new", "known", "false", "ordinary", "shuffled")
SOURCE = r"[AB][BH][0-9]{5}|¶"
RIGHT_TO_LEFT = chr(0x200F)   # an invisible mark that keeps a line which begins with a number in Arabic order
HAMZAS = "ٕٔ"
ONE_FORM = str.maketrans({"ک": "ك", "ڪ": "ك", "ی": "ي", "ى": "ي", "ٱ": "ا", "ـ": None, chr(0x200D): None})    # the last is the invisible joiner


def show(form):
    """A written word as readers see it: one kāf, one yāʾ, no vowel marks. Hamzas stay."""
    text = unicodedata.normalize("NFKC", form)
    text = "".join(c for c in text if c in HAMZAS or not unicodedata.category(c).startswith("M"))
    return text.translate(ONE_FORM)


def units(rows):
    """Written words grouped by matching word. The last flag of a word left out says where it belongs, see study.hosts.

    rows are [paragraph, word number, written form, matching form, flags].
    """
    out, waiting = [], []
    for row in rows:
        if row[3]:
            out.append(waiting + [row])
            waiting = []
        elif row[4].endswith("b") and out and not waiting:
            out[-1].append(row)
        elif row[4].endswith("a"):
            waiting.append(row)
        else:
            raise ValueError(f"word {row[1]} of paragraph {row[0]} belongs to no word of this stretch")
    if waiting:
        raise ValueError("a stretch ends with a word that belongs to the next one")
    return out


def key_of(unit):
    return next(row[3] for row in unit if row[3])


def shown(row):
    """(units of the left side, of the overlap, of the right side) as readers see a join."""
    left, right = units(row["left"]["shown"]), units(row["right"]["shown"])
    start = row["left"]["overlap"][0]
    at = next(i for i, unit in enumerate(left) if any(r[:2] == start for r in unit if r[3]))
    if len(left) - at != row["overlap"]:
        raise ValueError(f"the overlap of {row['id']} is not where the record says")
    return left[:at], left[at:], right


# ---- choosing ----

class Used:
    """Keeps a packet free of repeats: no two items from one passage, one pair of texts, or with K words in a row in common.

    The words that follow a join count too, so that no item shows how another one goes on.
    A passage that was made again without a family has another name, so two passages are the
    same if they share K words in a row. words_of maps the name of a passage to its words.
    Without it only names are compared. A false join has no passage.
    """

    def __init__(self, words_of=None):
        self.passages, self.pairs, self.strings, self.families = set(), set(), set(), set()
        self.words_of, self.ground, self.memo = words_of, set(), {None: set()}

    @staticmethod
    def strings_of(keys):
        return {tuple(keys[i:i + K]) for i in range(len(keys) - K + 1)}

    def words(self, row):
        return [key_of(u) for part in shown(row) for u in part] + [r[4] for r in row["further"] if r[4]]

    def passage(self, name):
        """Every K words in a row of a whole passage."""
        if name not in self.memo:
            self.memo[name] = set() if self.words_of is None else self.strings_of(self.words_of[name])
        return self.memo[name]

    def free(self, row):
        pair = frozenset((row["left"]["pin"], row["right"]["pin"]))
        return (row["passage"] is None or row["passage"] not in self.passages) and pair not in self.pairs \
            and self.ground.isdisjoint(self.passage(row["passage"])) and self.strings.isdisjoint(self.strings_of(self.words(row)))

    def add(self, row):
        self.passages.add(row["passage"])
        self.pairs.add(frozenset((row["left"]["pin"], row["right"]["pin"])))
        self.ground |= self.passage(row["passage"])
        self.strings |= self.strings_of(self.words(row))
        self.families |= {row["left"]["family"], row["right"]["family"]}


def eligible(rows, kind):
    """Joins that a packet may use, in SHA-256 order of their words."""
    return sorted((r for r in rows if r["kind"] == kind and not r["exposed"] and min(r["sides"]) >= READ_SIDE),
                  key=lambda r: r["id"])


def choose(rows, most=ITEMS, words_of=None):
    """New joins alternating between the authors of the text read first, each with its own known and false join.

    A control has the same first author and language. Among those, the ones that also agree in
    the author of the second text and in the finer language label come first, then the nearest
    in overlap and families, then the lower SHA-256. No control is used twice.

    Eight known joins, the first in SHA-256 order, are set aside to be shuffled before any
    control is chosen. Otherwise the controls could use up a small supply, and the reading
    would be void with the 30 known joins that the plan calls enough.
    Returns ([(new, known or None, false or None)], [known joins to shuffle], used).
    """
    def far(one, two):
        unlike = (two["authors"][1] != one["authors"][1]) + (two["language_detail"] != one["language_detail"])
        return (unlike, *distance(one, two), two["id"])

    queue = {a: [r for r in eligible(rows, "new") if r["authors"][0] == a] for a in ("BB", "BH")}
    used, new, turn = Used(words_of), [], 0
    while len(new) < most and any(queue.values()):
        mine = queue[("BB", "BH")[turn % 2]]
        turn += 1
        while mine:
            row = mine.pop(0)
            if used.free(row):
                used.add(row)
                new.append(row)
                break
    pools, sets, mixed = {kind: eligible(rows, kind) for kind in ("known", "false")}, [], []
    for row in pools["known"] if new else ():
        if len(mixed) < EXTRA and len(pieces(row)) >= 5 and used.free(row):
            used.add(row)
            mixed.append(row)
    apart = {r["id"] for r in mixed}
    pools["known"] = [r for r in pools["known"] if r["id"] not in apart]
    for one in new:
        found = []
        for kind in ("known", "false"):
            near = [r for r in pools[kind] if r["authors"][0] == one["authors"][0] and r["language"] == one["language"]
                    and used.free(r)]
            two = min(near, default=None, key=lambda r: far(one, r))
            if two is not None:
                used.add(two)
                pools[kind].remove(two)
            found.append(two)
        sets.append((one, *found))
    return sets, mixed, used


def seen_before(keys, seen):
    """Do these matching words share eight in a row with fragments.csv? seen is what study.fragments_seen returns."""
    return any(tuple(keys[i:i + study.EXPOSED]) in seen for i in range(len(keys) - study.EXPOSED + 1))


def ordinary(corpus, new, used, many=EXTRA, seed=SEED, seen=()):
    """Stretches in which no seven words in a row stand in another text, like the first new joins in author, language and length.

    As with joins, none shares eight words in a row with what was seen before.
    """
    ids = corpus.ids
    found = study.hashes(ids, K)
    twice = study.repeated(found, corpus.rec_at)
    order = sorted(range(len(corpus.pins)), key=lambda r: digest("opus-third/ordinary/" + corpus.pins[r]))
    out, taken = [], set(used.families)
    for n in range(many if new else 0):
        like = new[n % len(new)]
        size = sum(map(len, shown(like)))
        for r in order:
            if corpus.author(r) != like["authors"][0] or corpus.labels[r] in taken:
                continue
            starts, run = [], 0
            for p in range(corpus.starts[r], corpus.starts[r + 1]):
                run = run + 1 if found[p] and found[p] not in twice else 0
                if run >= size - K + 1:
                    starts.append(p - (size - K))
            random.Random(f"{seed}/ordinary/{corpus.pins[r]}").shuffle(starts)
            for p in starts[:25]:
                words = corpus.written(p, p + size - 1)
                keys = [corpus.key(i) for i in range(p, p + size)]
                if study.language_detail([w for _, _, w in words]) == like["language_detail"] and not seen_before(keys, seen) \
                        and not used.strings & used.strings_of(keys):
                    out.append({"kind": "ordinary", "pin": corpus.pins[r], "family": corpus.labels[r], "authors": [corpus.author(r)],
                                "language": like["language"], "language_detail": like["language_detail"],
                                "rows": study.plain_rows(words), "like": like["id"]})
                    used.strings |= used.strings_of(keys)
                    taken.add(corpus.labels[r])
                    break
            else:
                continue
            break
    return out


def pieces(row):
    """The shown words of a join in pieces of five, the last one shorter if need be."""
    every = [u for part in shown(row) for u in part]
    return [every[i:i + PIECE] for i in range(0, len(every), PIECE)]


def side_by_side(corpus, wanted):
    """{(first word, second word): {family: places}} for pairs of matching words that stand next to each other."""
    numbers = {(corpus.vocab[a], corpus.vocab[b]): (a, b) for a, b in wanted if a in corpus.vocab and b in corpus.vocab}
    out, before = defaultdict(Counter), 0
    for p, x in enumerate(corpus.ids):
        if (before, x) in numbers:
            out[numbers[before, x]][corpus.labels[corpus.rec_at[p]]] += 1
        before = x
    return out


def shuffled(corpus, chosen, seed=SEED, used=None, seen=()):
    """Known joins that no other item uses, with their inner pieces in another order.

    Of 999 random orders, those in which a piece keeps the piece that followed it are passed
    over. Of the rest the one is taken whose new neighbors stand side by side elsewhere in the
    most cases, then in the most places. The two joined texts' families and the family left
    out do not count as elsewhere. An order that by chance shows seven words in a row of
    another item, or eight seen before, is passed over too.
    """
    used = used or Used()
    wanted = {(key_of(a[-1]), key_of(b[0])) for row in chosen for a in pieces(row) for b in pieces(row) if a is not b}
    beside, out = side_by_side(corpus, wanted), []
    for row in chosen:
        parts, own = pieces(row), {row["left"]["family"], row["right"]["family"], row["without"]}
        first = sum(map(len, shown(row)[:2]))    # so many units are from the first text
        rng, orders = random.Random(f"{seed}/shuffled/{row['id']}"), []
        for _ in range(ORDERS):
            inner = list(range(1, len(parts) - 1))
            rng.shuffle(inner)
            orders.append([0] + inner + [len(parts) - 1])
        backwards = [0] + list(range(len(parts) - 2, 0, -1)) + [len(parts) - 1]   # no piece keeps its follower
        keys = lambda order: [key_of(unit) for x in order for unit in parts[x]]
        orders = [o for o in orders if all(b != a + 1 for a, b in zip(o, o[1:])) and not used.strings & used.strings_of(keys(o))
                  and not seen_before(keys(o), seen)] or [backwards]

        def score(order):
            places = [sum(v for f, v in beside[key_of(parts[a][-1]), key_of(parts[b][0])].items() if f not in own)
                      for a, b in zip(order, order[1:])]
            return sum(v > 0 for v in places), sum(places)

        best = max(orders, key=score)   # the first of equals
        used.strings |= used.strings_of(keys(best))
        out.append({"kind": "shuffled", "join": row, "order": best, "score": list(score(best)),
                    "rows": [r for x in best for unit in parts[x] for r in unit],
                    "from_text": [int(x * PIECE + n >= first) for x in best for n, unit in enumerate(parts[x]) for _ in unit],
                    "authors": row["authors"], "language": row["language"], "language_detail": row["language_detail"]})
    return out


# ---- what readers see ----

READING = """# Reading task

You will see {n} short stretches of Arabic or Persian prose. Work alone. Use no search, no source and no other reader's
answers. Some stretches come from one place in one text. Others were put together from two places. The numbers of the
two kinds are not given, and either may be common or rare.

A stretch may begin or end in the middle of a sentence, and it may run across a paragraph break that is not marked.
Neither is a sign of a join. Vowel marks and punctuation were left out of every stretch, and one form of kāf and yāʾ is
used throughout.

For each stretch fill in one row of the answer sheet.

- **translation**: a literal translation of all the words, in order. Keep open what is open at the edges.
- **unattached_words**: words that you cannot connect with the rest, copied exactly. Leave empty if there are none.
- **places**: `one` if all the words belong to one continuous passage, `two` if they pass at some point to words from another place.
- **second_begins_at**: only for `two`. The number of the first word of the second place, from the numbered list.
- **recognized**: if you know the wording, say from where. Leave empty if you do not.
- **list_or_set_phrase**: `no`, `list` or `set phrase`, for the stretch as a whole.
- **notes**: other possible readings, or anything uncertain.
"""
SHEET = ("item", "translation", "unattached_words", "places", "second_begins_at", "recognized", "list_or_set_phrase", "notes")

MEANING = """# Comparing translations

You will see {n} pairs of translations. The two in each pair were made separately from the same words. Work alone and
use no source.

For each pair fill in one row of the answer sheet.

- **same_statement**: `yes` if both translations make the same statement from the first words to the last, and connect the
  beginning with the end in the same way. Otherwise `no`. Differences of style do not matter.
- **where_they_differ**: if `no`, the point at which they part, in the words of the translations.
- **notes**: anything uncertain.
"""
MEANING_SHEET = ("item", "same_statement", "where_they_differ", "notes")

NEXT = """# What comes next?

You will see {n} stretches that you have read before, each followed by three groups of ten words. One group follows the
stretch in the passage. The other two follow other stretches. Work alone and use no source.

For each stretch fill in one row of the answer sheet.

- **choice**: `1`, `2` or `3`.
- **reason**: how the chosen words continue the sentence.
"""
NEXT_SHEET = ("item", "choice", "reason")


def line(rows):
    return " ".join(show(r[2]) for r in rows)


def page(text, blocks):
    """A task followed by its items. Nothing else may stand in it."""
    return (text.format(n=len(blocks)) + "".join(f"\n## {code}\n\n{body}\n" for code, body in blocks)).encode("utf-8")


def sheet(fields, codes):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(fields)
    writer.writerows([code] + [""] * (len(fields) - 1) for code in codes)
    return out.getvalue().encode("utf-8")


def numbered(rows):
    return line(rows) + "\n\n" + RIGHT_TO_LEFT + " · ".join(f"{n} {show(r[2])}" for n, r in enumerate(rows, 1))


def sources_of(row):
    """The join, its two texts, their families and the family left out."""
    return {"join": row["id"], "texts": [row["left"]["pin"], row["right"]["pin"]],
            "families": [row["left"]["family"], row["right"]["family"]], "without": row["without"]}


def entry(kind, row, rows=None):
    """One item for the key: the written words and, for joins, the numbers of the overlap among them.

    from_text says for each written word if it is from the first text (0) or the second (1).
    With its paragraph and word number, every word can be looked up. split has the last word
    from the first text and the first from the second.
    typed_differently counts the overlap words that the two texts write differently as readers
    would see them. A change of typing habits can betray a join, so its size is on record.
    """
    out = {"kind": kind, "authors": row["authors"], "language": row["language"], "language_detail": row["language_detail"]}
    if rows is None:
        left, over, right = ([r for u in part for r in u] for part in shown(row))
        rows = left + over + right
        out["overlap_at"] = [len(left) + 1, len(left) + len(over)]
        out["from_text"] = [0] * len(left + over) + [1] * len(right)
        out["split"] = [[row["left"]["pin"], *over[-1][:2]], [row["right"]["pin"], *right[0][:2]]]
        out.update(sources_of(row), further=row["further"])
        out["typed_differently"] = sum(line(a) != line(b) for a, b in zip(units(over), units(row["right"]["overlap_written"])))
    else:
        out["from_text"] = row.get("from_text", [0] * len(rows))
    out["rows"] = rows
    return out


def windows(item):
    """Every seven words in a row that an item shows, or that follow it."""
    return Used.strings_of([r[3] for r in item["rows"] if r[3]] + [r[4] for r in item.get("further", ()) if r[4]])


def make(joins, corpus, mask, seed=SEED, seen=(), words_of=None):
    """({reader file: bytes}, key). The key says what every item is and where every word comes from.

    The items follow from the joins, the texts and the public seed alone. Codes and orders
    follow from the mask, which is kept in the key, so the packet can be made again from the
    key but not without it. seen has the strings seen before, which no item may show.
    words_of has the words of every passage, see Used.
    """
    sets, mixed, used = choose(joins, words_of=words_of)
    items, matched, apart = [], [], []
    for one, known, false in sets:
        place = {}
        for kind, row in zip(KINDS, (one, known, false)):
            if row is not None:
                place[kind] = len(items)
                items.append(entry(kind, row))
        matched.append(place)
        apart.append({kind: {"overlap and families": distance(one, row)[0], "same second author": row["authors"] == one["authors"],
                             "same finer language": row["language_detail"] == one["language_detail"]}
                      for kind, row in (("known", known), ("false", false)) if row is not None})
    others = ordinary(corpus, [s[0] for s in sets], used, seed=seed, seen=seen), shuffled(corpus, mixed, seed, used, seen)
    for some in others:
        for row in some:
            items.append(dict(entry(row["kind"], row, row["rows"]),
                              source={k: v for k, v in row.items() if k not in ("rows", "join", "from_text")},
                              **(sources_of(row["join"]) if "join" in row else {"texts": [row["pin"]], "families": [row["family"]]})))
    # The choice above already sees to both of these. They are tested once more on what readers will get.
    if any(seen_before([r[3] for r in item["rows"] if r[3]], seen) for item in items):
        raise ValueError("an item shows eight words in a row that were seen before")
    every = [w for item in items for w in windows(item)]
    if len(set(every)) != len(every):
        raise ValueError("two items share seven words in a row")
    numbers = list(range(1, len(items) + 1))
    random.Random(f"{mask}/codes").shuffle(numbers)
    codes = [f"Q{n:03d}" for n in numbers]
    key = {"seed": seed, "mask": mask, "items": {code: item for code, item in zip(codes, items)},
           "sets": [{kind: codes[at] for kind, at in place.items()} for place in matched], "how alike": apart,
           "eligible": {kind: len(eligible(joins, kind)) for kind in KINDS[:3]},
           "counts": dict(Counter(item["kind"] for item in items)), "orders": {}, "files": {}}
    files = {}
    for reader in (1, 2):
        order = sorted(codes)
        random.Random(f"{mask}/reader/{reader}").shuffle(order)
        key["orders"][f"reader-{reader}"] = order
        files[f"reader-{reader}.md"] = page(READING, [(code, numbered(key["items"][code]["rows"])) for code in order])
        files[f"reader-{reader}.csv"] = sheet(SHEET, order)
    masked(files)
    key["files"] = {name: sha256(data).hexdigest() for name, data in files.items()}
    return files, key


def masked(files, pattern=SOURCE + "|new|known|false|ordinary|shuffled|join|family"):
    """Refuse a reader file whose items name a source or a kind of item. The task text itself is not searched."""
    for name, data in files.items():
        text = data.decode("utf-8")
        body = text[text.find("\n## "):] if name.endswith(".md") else text.split("\n", 1)[1]
        if re.search(pattern, body):
            raise ValueError(f"{name} gives something away")


# ---- ratings ----

def answers(data, fields, codes, allowed):
    """The rows of a filled-in sheet, or an error that names what is wrong with it."""
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
    if tuple(reader.fieldnames or ()) != tuple(fields):
        raise ValueError(f"the sheet needs the columns {', '.join(fields)}")
    rows = {}
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"the row of {row.get('item')} has the wrong number of cells")
        row = {name: value.strip() for name, value in row.items()}
        if row["item"] not in codes or row["item"] in rows:
            raise ValueError(f"unknown or repeated item {row['item']!r}")
        for name, values in allowed.items():
            if row[name].lower() not in values:
                raise ValueError(f"{row['item']}: {name} must be one of {', '.join(values)}")
            row[name] = row[name].lower()
        rows[row["item"]] = row
    if set(rows) != set(codes):
        raise ValueError("no answer for " + ", ".join(sorted(set(codes) - set(rows))))
    return rows


def ratings(key, sheets):
    """Both readers' answers, checked against the items."""
    out = []
    for data in sheets:
        rows = answers(data, SHEET, key["items"], {"places": ("one", "two"), "list_or_set_phrase": ("no", "list", "set phrase")})
        for code, row in rows.items():
            size, at = len(key["items"][code]["rows"]), row["second_begins_at"]
            if not row["translation"]:
                raise ValueError(f"{code}: the translation is missing")
            if (row["places"] == "two") != bool(at) or at and not (at.isdigit() and 2 <= int(at) <= size):
                raise ValueError(f"{code}: second_begins_at goes with `two` and is a word number from 2 to {size}")
        out.append(rows)
    if key["items"] and out[0] == out[1]:
        raise ValueError("the two sheets are the same, so one reader may have been given twice")
    return out


def second_test(key, rated):
    """The counts of Test 2, whether the reading is any good, and its decision under the plan."""
    items = key["items"]
    on = {code: all(r[code]["places"] == "one" for r in rated) for code in items}
    given = lambda text: text.lower() not in ("", "-", "no", "none", "n/a")    # a cell that says something
    named = {code for code in items if any(given(r[code]["recognized"]) for r in rated)}

    def count(codes):
        out = {kind: [0, 0] for kind in KINDS}
        for code in codes:
            out[items[code]["kind"]][0] += on[code]
            out[items[code]["kind"]][1] += 1
        return out

    def judge(c):
        new, known, false, plain, mixed = (c[kind] for kind in KINDS)
        good = min(known[1], false[1]) > 0 and Fraction(*known) - Fraction(*false) >= GAP \
            and plain[1] == mixed[1] == EXTRA and plain[0] >= ORDINARY_ON and mixed[0] <= SHUFFLED_ON
        p = fisher(*new, *false) if new[1] and false[1] else 1.0
        passes = p <= LEVEL and 2 * new[0] >= new[1] > 0
        return {"read on, of all": c, "p": p, "reading is good": good,
                "verdict": "decides nothing: the readers cannot tell the controls apart" if not good
                else "passes" if passes else "fails"}

    seen = []
    for code, item in items.items():
        if "overlap_at" in item:
            low, high = item["overlap_at"][0] - 2, item["overlap_at"][1] + 3
            seen.append([code, item["kind"], [
                r[code]["places"] if r[code]["places"] == "one" else
                "two, at the join" if low <= int(r[code]["second_begins_at"]) <= high else "two, elsewhere" for r in rated]])
    unnamed = count(set(items) - named)

    def share(test):
        """For each kind, the items of which test holds, and all items."""
        return {kind: [sum(bool(test([r[c] for r in rated])) for c in items if items[c]["kind"] == kind),
                       sum(items[c]["kind"] == kind for c in items)] for kind in KINDS}

    columns = ("places", "second_begins_at", "unattached_words", "recognized", "list_or_set_phrase")
    return dict(judge(count(items)), **{
        "without items that a reader recognizes": {
            "read on, of all": unnamed,
            "p": fisher(*unnamed["new"], *unnamed["false"]) if unnamed["new"][1] and unnamed["false"][1] else 1.0},
        "a reader names unattached words, of all": share(lambda some: any(given(r["unattached_words"]) for r in some)),
        "a reader calls it a list or a set phrase, of all": share(lambda some: any(r["list_or_set_phrase"] != "no" for r in some)),
        "both readers say one, or both two, of all": share(lambda some: len({r["places"] for r in some}) == 1),
        "answers": {code: dict({"kind": items[code]["kind"]}, **{name: [r[code][name] for r in rated] for name in columns})
                    for code in sorted(items)},
        "recognized": sorted(named), "reads on": dict(sorted(on.items())), "where joins were marked": sorted(seen),
        "matched sets": [{kind: [code, on[code]] for kind, code in place.items()} for place in key["sets"]]})


# ---- meaning and continuation ----

TOO_SHORT = "no ten further words"
TOO_FEW = "fewer than two other continuations that differ"


def ten(item):
    """The next ten matching words of an item's passage, with everything written between them, or None."""
    after = units([row[1:] for row in item.get("further", ())])
    return [r for unit in after[:SHOW] for r in unit] if len(after) >= SHOW else None


def differ(one, two):
    """Can a reader tell these continuations apart? They must look different and have different matching words."""
    return line(one) != line(two) and [r[3] for r in one if r[3]] != [r[3] for r in two if r[3]]


def second(key, rated):
    """({file: bytes}, key) for the third reader and for the continuations, once the ratings are fixed.

    Both cover every new and known item that reads on. The two other continuations are taken
    from other new and known items in the same language, those with the same finer label and
    then those used least so far first. All three must differ, or the item is not asked. The
    key says why: its passage has no ten further words, or two others cannot be found.

    A catalogue number that a reader wrote into a translation is left out for the third
    reader. Every reader's continuations have item names of their own, so that a sheet cannot
    be scored as the other reader's.
    """
    items, mask, on = key["items"], key["mask"], second_test(key, rated)["reads on"]
    chosen = sorted((code for code in items if items[code]["kind"] in ("new", "known") and on[code]),
                    key=lambda code: (items[code]["join"], code))
    rng = random.Random(f"{mask}/meaning")
    order = chosen[:]
    rng.shuffle(order)
    meaning, blocks, cut = {}, [], []
    for n, code in enumerate(order, 1):
        both = [r[code]["translation"] for r in rated]
        cut += [code] * any(re.search(SOURCE, text) for text in both)
        both = [" ".join(re.sub(SOURCE, "[…]", text).split()) for text in both]
        rng.shuffle(both)
        meaning[f"M{n:03d}"] = code
        blocks.append((f"M{n:03d}", f"A. {both[0]}\n\nB. {both[1]}"))
    files = {"meaning.md": page(MEANING, blocks), "meaning.csv": sheet(MEANING_SHEET, [b[0] for b in blocks])}
    masked(files, SOURCE)
    offers = {code: ten(item) for code, item in items.items() if item["kind"] in ("new", "known")}
    offers = {code: rows for code, rows in offers.items() if rows}
    times, groups, not_asked = Counter(), {}, {}
    for code in chosen:
        if code not in offers:
            not_asked[code] = TOO_SHORT
            continue
        three = [code]
        for c in sorted((c for c in offers if c != code and items[c]["language"] == items[code]["language"]),
                        key=lambda c: (items[c]["language_detail"] != items[code]["language_detail"], times[c],
                                       digest(f"opus-third/next/{items[code]['join']}/{items[c]['join']}"), c)):
            if len(three) < 3 and all(differ(offers[c], offers[other]) for other in three):
                three.append(c)
        if len(three) < 3:
            not_asked[code] = TOO_FEW
            continue
        times.update(three[1:])
        groups[code] = three
    nexts = {}
    for reader in (1, 2):
        rng = random.Random(f"{mask}/next/{reader}")
        order, blocks = sorted(groups), []
        rng.shuffle(order)
        place = nexts[f"next-{reader}"] = {}
        for code in order:
            offered = groups[code][:]
            rng.shuffle(offered)
            place[f"{code}-{reader}"] = {"item": code, "right": str(offered.index(code) + 1), "from": offered}
            blocks.append((f"{code}-{reader}", line(items[code]["rows"]) + "\n\n" + "\n\n".join(
                f"{n}. {line(offers[c])}" for n, c in enumerate(offered, 1))))
        some = {f"next-{reader}.md": page(NEXT, blocks), f"next-{reader}.csv": sheet(NEXT_SHEET, [b[0] for b in blocks])}
        masked(some)
        files.update(some)
    return files, {"meaning": meaning, "next": nexts, "not asked": not_asked,
                   "catalogue numbers left out of a translation": sorted(cut),
                   "files": {name: sha256(data).hexdigest() for name, data in files.items()}}


def finish(key, rated, then, sheets):
    """Which passages are recovered: True, False or `open: ` with the reason.

    sheets are the answers on meaning and on the two continuations. A passage whose
    translations differ is not recovered, whether or not its next words could be asked for.
    """
    same = answers(sheets[0], MEANING_SHEET, then["meaning"], {"same_statement": ("yes", "no")})
    agree, right = {code: same[m]["same_statement"] == "yes" for m, code in then["meaning"].items()}, defaultdict(list)
    for n, data in enumerate(sheets[1:], 1):
        asked = then["next"][f"next-{n}"]
        for name, row in answers(data, NEXT_SHEET, asked, {"choice": ("1", "2", "3")}).items():
            right[asked[name]["item"]].append(row["choice"] == asked[name]["right"])
    out = {}
    for code in sorted(agree):
        step = f"open: {then['not asked'][code]}" if code in then["not asked"] else all(right[code])
        out[code] = {"kind": key["items"][code]["kind"], "join": key["items"][code]["join"], "same statement": agree[code],
                     "both choose its next words": step, "recovered": agree[code] and step}
    counts = {kind: Counter(str(r["recovered"]) for r in out.values() if r["kind"] == kind) for kind in ("new", "known")}
    single = {kind: [sum(sum(right[c]) for c in right if key["items"][c]["kind"] == kind),
                     2 * sum(key["items"][c]["kind"] == kind for c in right)] for kind in ("new", "known")}
    return {"items": out, "recovered": counts, "right continuations, of all choices (chance is one in three)": single}


def conditions(planted, first, second_result, eligible_counts):
    """Everything the plan asks for, each with what was found, whichever of them decides in the end.

    holds is None as long as the readers have not answered. The outcome names one reason only,
    so this list shows all others that apply as well.
    """
    found, wait = first["found of all"], second_result is None
    share = lambda pair: Fraction(*pair) if pair[1] else None
    more = lambda one, two: None not in (share(one), share(two)) and share(one) > share(two)
    read = {kind: [0, 0] for kind in KINDS} if wait else second_result["read on, of all"]
    gap = None not in (share(read["known"]), share(read["false"])) and share(read["known"]) - share(read["false"]) >= GAP
    out = [
        ("the planted check passes", [planted["joins made"], planted["joins allowed"]], planted["passed"]),
        (f"at least {study.KNOWN_NEEDED} known joins have eight words on each side", eligible_counts["known"],
         eligible_counts["known"] >= study.KNOWN_NEEDED),
        (f"at least {study.NEW_NEEDED} new joins have eight words on each side", eligible_counts["new"],
         eligible_counts["new"] >= study.NEW_NEEDED),
        (f"at least {study.FOUND_KNOWN} known joins are found in unseen texts", found["known"], found["known"][0] >= study.FOUND_KNOWN),
        (f"at least {study.FOUND_NEW} new joins are found in unseen texts", found["new"], found["new"][0] >= study.FOUND_NEW),
        ("a larger share of new joins is found than of false ones", {k: found[k] for k in ("new", "false")}, more(found["new"], found["false"])),
        (f"the first p is at most {study.LEVEL}", first["p"], first["p"] <= study.LEVEL)]
    reading = [
        (f"known items read on at least {GAP * 100} points more often than false ones", {k: read[k] for k in ("known", "false")}, gap),
        (f"at least {ORDINARY_ON} of {EXTRA} ordinary items read on", read["ordinary"],
         read["ordinary"][1] == EXTRA and read["ordinary"][0] >= ORDINARY_ON),
        (f"at most {SHUFFLED_ON} of {EXTRA} shuffled items read on", read["shuffled"],
         read["shuffled"][1] == EXTRA and read["shuffled"][0] <= SHUFFLED_ON),
        (f"new items read on more often than false ones, with p at most {LEVEL}", None if wait else second_result["p"],
         not wait and second_result["p"] <= LEVEL),
        ("at least half of the new items read on", read["new"], 2 * read["new"][0] >= read["new"][1] > 0)]
    return [{"condition": name, "found": value, "holds": holds} for name, value, holds in out] + [
        {"condition": name, "found": None if wait else value, "holds": None if wait else holds} for name, value, holds in reading]


def conclude(planted, first, second_result, eligible_counts):
    """What the plan calls inconclusive before any reading comes first, then its table in order.

    The first case that applies gives the outcome. `conditions` lists all of them.
    """
    if not planted["passed"]:
        return "inconclusive: the planted check failed"
    if eligible_counts["known"] < study.KNOWN_NEEDED:
        return "inconclusive: fewer than 30 known joins with eight words on each side"
    if first["verdict"].startswith("decides nothing"):
        return "inconclusive: too few known joins are found in unseen texts"
    if eligible_counts["new"] < study.NEW_NEEDED:
        return "against: the texts stop together, or one of them has the whole"
    if first["verdict"].startswith("fails"):
        return "against: set phrases meet, and no passage stands behind them"
    if first["verdict"].startswith("not reached"):
        return "inconclusive: support in the first test is " + first["verdict"]
    if second_result is None:
        return "open: the first test passes and the readers have not answered"
    if second_result["verdict"].startswith("decides nothing"):
        return "inconclusive: the readers cannot tell known joins from false ones"
    return "supported" if second_result["verdict"] == "passes" else "against, for the passages that no text has"


# ---- stages ----

def write_all(folder, files):
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        write_new(folder / name, data)


def kept_apart(readers, keys, names):
    """Both folders, if neither holds the other and no reader file is there yet."""
    readers, keys = readers.resolve(), keys.resolve()
    if readers == keys or keys in readers.parents or readers in keys.parents:
        raise SystemExit("keep the keys apart from what readers see")
    if any((readers / name).exists() for name in names):
        raise SystemExit("this folder already holds a packet")
    return readers, keys


def made_from(folder, *names):
    """The files that an outcome rests on, each with its SHA-256."""
    return {"made from": {name: sha256((folder / name).read_bytes()).hexdigest() for name in names}}


def unchanged(outcome, folder, *names):
    """Refuse to go on if one of these files is not the one that an earlier outcome was made from."""
    changed = [name for name, value in made_from(folder, *names)["made from"].items() if outcome["made from"].get(name) != value]
    if changed:
        raise SystemExit("not the file that was used before: " + ", ".join(changed))


def run(stage, paths, sources=study.SOURCES, mask=None):
    """One stage. Reader files and keys go to separate folders, the key first, and nothing is overwritten.

    Every outcome names the files it was made from. A later stage refuses them if they have
    changed, and `conclude` refuses keys that were made from another OUT. `make` and
    `conclude` leave a line in the log of OUT, so that a packet made twice is on record.
    """
    began = time.time()
    if stage == "make":
        source, out, readers, keys = paths
        study.guard(out)
        study.note(out, "packet make", "begins", began)
        readers, keys = kept_apart(readers, keys, [f"reader-{n}.{end}" for n in (1, 2) for end in ("md", "csv")])
        folder = out / f"k{K}"
        joins = [{k: v for k, v in row.items() if k not in ("support", "loose", "exact")}
                 for row in study.frozen_rows(folder, "full") if row["kind"] in KINDS]
        wanted = {row["passage"] for row in joins}
        words_of = {p["passage"]: p["words"] for p in study.frozen_rows(folder, "full", "-passages") if p["passage"] in wanted}
        files, key = make(joins, sources.texts(source), mask or secrets.token_hex(16), seen=sources.seen(), words_of=words_of)
        key.update(made_from(folder, "full.json"), programs=study.fingerprints())
        write_all(keys, {})
        result = {"items": key["counts"], "eligible": key["eligible"], "files": key["files"], "key.json": save_json(keys / "key.json", key)}
        write_all(readers, files)
        study.note(out, "packet make", "ends", began, result=result)
        return result
    keys = paths[1] if stage == "conclude" else paths[0]
    key = load_json(keys / "key.json")
    if key["programs"] != study.fingerprints():
        raise SystemExit("the programs or the plan have changed since the packet was made")
    if stage == "conclude":
        stamp, folder, tested = study.guard(paths[0]), paths[0] / f"k{K}", (keys / "test2.json").exists()
        unchanged(key, folder, "full.json")
        read = load_json(keys / "test2.json") if tested else None
        if tested:
            unchanged(read, keys, "key.json", "ratings.json")
        given = load_json(folder / "plant.json"), load_json(folder / "test1.json"), read, key["eligible"]
        result = {"conclusion": conclude(*given), "conditions": conditions(*given), "eligible": key["eligible"], **stamp}
        # What is said before the readers answer has a name of its own, so that it cannot stand in the way of the rest.
        save_json(keys / ("conclusion.json" if tested else "conclusion-before-readers.json"),
                  {**result, **made_from(keys, "key.json", *["test2.json"] * tested)})
        study.note(paths[0], "packet conclude", "ends", began, result=result["conclusion"])
        return result
    if stage == "fix":
        sheets = [p.read_bytes() for p in paths[1:]]
        rated = ratings(key, sheets)
        result = second_test(key, rated)
        save_json(keys / "ratings.json", {"readers": rated, "sheets": [sha256(s).hexdigest() for s in sheets], **made_from(keys, "key.json")})
        save_json(keys / "test2.json", {**result, **made_from(keys, "key.json", "ratings.json")})
        return {name: result[name] for name in ("read on, of all", "p", "reading is good", "verdict")}
    unchanged(load_json(keys / "test2.json"), keys, "key.json", "ratings.json")
    rated = load_json(keys / "ratings.json")["readers"]
    if stage == "second":
        files, then = second(key, rated)
        readers, _ = kept_apart(paths[1], keys, files)
        save_json(keys / "second.json", {**then, **made_from(keys, "key.json", "ratings.json")})
        write_all(readers, files)
        return {"pairs of translations": len(then["meaning"]), "continuations": len(then["next"]["next-1"]),
                "not asked": dict(Counter(then["not asked"].values()))}
    then = load_json(keys / "second.json")
    unchanged(then, keys, "key.json", "ratings.json")
    sheets = [p.read_bytes() for p in paths[1:]]
    result = finish(key, rated, then, sheets)
    save_json(keys / "recovered.json", {**result, "sheets": [sha256(s).hexdigest() for s in sheets],
                                        **made_from(keys, "key.json", "ratings.json", "second.json")})
    return result["recovered"]


PATHS = {"make": "COLLECTION OUT READERS KEYS", "fix": "KEYS READER1.csv READER2.csv", "second": "KEYS READERS2",
         "finish": "KEYS MEANING.csv NEXT1.csv NEXT2.csv", "conclude": "OUT KEYS"}


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("stage", choices=tuple(PATHS))
    cli.add_argument("paths", nargs="+", type=Path)
    a = cli.parse_args()
    if len(a.paths) != len(PATHS[a.stage].split()):
        cli.error(f"{a.stage} takes {PATHS[a.stage]}")
    print(json.dumps(run(a.stage, a.paths), ensure_ascii=False, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
