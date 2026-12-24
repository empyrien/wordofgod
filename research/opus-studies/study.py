"""Does the Arabic read on across the Persian? The test fixed in plan.md.

From the repository root: python3 -B research/opus-studies/study.py .work/collection
check.py tries the parts on invented and excluded material. verify.py replays the whole run.

Choices the plan left open, fixed here before any run on the test texts:

 1. The families of BH00113, BH00095 and BH00436 give no counts, joins, controls or planted text.
    Their records, and the ten with another language label, can still show that a join is known.
 2. A word loses one opening و. Its length includes that و, and a hamza counts as a letter.
 3. Add-half frequency is (count + 1/2) / (words + kinds/2). Kinds are the different words found in
    the Ara and Per records of that half.
 4. Labels run through a whole record, across paragraphs. A tie means no change of label, and a tie
    at the last word means Persian. Arabic runs under five words belong to the gap around them.
 5. Of joins with the same two words on each side, the first by record and position is kept.
 6. A known join needs another record ID. The second three words start 1 to 12 words after the end of
    the first three. Listed Persian words are barred between them.
 7. Groups hold a host's remaining joins in page order, even where a join between them was set aside.
    Every join has the same weight. A shuffle can return the real order, and ties count against it.
 8. Planting. The share is of hosts with at least one group. Every other host is shuffled once. The
    planted host keeps the gap words of its tested joins. Slices of 5 to 40 words, all lengths equally
    likely, come from an all-Arabic record of the same author and half and of another family. Where no
    such record is long enough the slices go on in another one. The result is labelled from scratch.
    A planting is found when the whole set has p <= .01 by 999 shuffles, counting ties.
 9. Controls. Every place where a group's spacing fits is equally likely, in an all-Arabic record of
    the same author and half and of another family. Sentence and paragraph edges are ignored. Groups
    too long for every such record are left out of both sides of this comparison.
10. The three largest hosts have the most tested joins. Ties go to the lower record ID.
11. Neighboring joins share a piece, and neither was set aside. Runs rank by the sum of their limited
    scores, with ties broken by a digest of their place. A run of more than six joins is cut to six.
12. Wrong orders rearrange the pieces of one run. Ties go to the first in dictionary order of piece
    numbers. An order that reads the same as the real one, or as one already taken, is passed over.
13. Readers see the last 12 words of the first piece, the first 12 of the last, and whole pieces
    between them. A middle piece of more than 40 words shows its first and last 20 and a mark. The
    continuous Arabic has the same lengths and marks.
14. The withheld piece is the next Arabic run of five or more words. Only its place, length and digest
    are saved.
"""

from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import permutations
import json
from math import log
from operator import add
from pathlib import Path
import random
import sys
import time
import unicodedata

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "all-records"))
import inclusion  # noqa: E402
import predict  # noqa: E402

SEED = 20261222
DEBUG = ("BH00113", "BH00095", "BH00436")
LISTED = "كه را از است در چه اگر شده شود باشد بود نمود"
PERSIAN_LETTERS = "پچژگ"
LIMIT, CHANGE = 4.0, 2.0
PIECE, SHORTEST_GAP, LONGEST_GAP, PERSIAN_WORDS = 5, 4, 300, 2
EDGE, TOGETHER, APART = 5, 3, 12
PRIOR, CAP = 5.0, 3.0
GROUP = 5
SHUFFLES, TRIAL_SHUFFLES, CONTROLS = 99_999, 999, 99
SHARES, TRIALS, SLICE = (5, 10, 20), 20, (5, 40)
ALPHA, BEATEN, FOUND, JOINS, FAMILIES = .01, 95, 16, 300, 100
RUNS, RUN_SCORE, RUN_JOINS = 12, 2.0, 6
OUTER, MIDDLE = 12, 40
MARK = "[…]"
ORDERS = {n: list(permutations(range(n))) for n in range(2, GROUP + 2)}


def dice(purpose):
    return random.Random(f"{SEED}/{purpose}")


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def bounded(value, limit):
    return max(-limit, min(limit, value))


# Reading


class Speller(dict):
    """The project's normalize, one character at a time and remembered."""

    def __missing__(self, code):
        char = chr(code).translate(predict.FOLD)
        if unicodedata.category(char).startswith("M") or char in "ـ‌‍":
            value = None
        elif char.isalpha() and "ARABIC" in unicodedata.name(char, ""):
            value = char
        else:
            value = " "
        self[code] = value
        return value


SPELLER = Speller()


def spell(paragraph):
    return unicodedata.normalize("NFKC", paragraph).translate(SPELLER).split()


def written(paragraph):
    """The words of spell(), each as written, with its marks."""
    text = unicodedata.normalize("NFKC", paragraph)
    out, start, stop = [], None, None
    for i, char in enumerate(text):
        value = SPELLER[ord(char)]
        if value == " ":
            if start is not None:
                out.append(text[start:stop])
            start = None
        elif value is not None or start is not None:
            start = i if start is None else start
            stop = i + 1
    if start is not None:
        out.append(text[start:stop])
    return out


def bare(word):
    if word == "و":
        return ""
    return word[1:] if len(word) >= 4 and word[0] == "و" else word


class Text:
    __slots__ = "pin family author half language words paragraph place spans".split()

    def __init__(self, pin, family, language):
        self.pin, self.family, self.language = pin, family, language
        self.author = pin[:2]
        self.half = int(digest("opus-studies/" + family), 16) % 2
        self.words, self.paragraph, self.place = array("i"), array("i"), array("i")
        self.spans = []

    def at(self, i):
        return f"{self.paragraph[i]}.{self.place[i]}"


def load(collection):
    with (HERE.parent / "partial-inventory/coverage.csv").open(encoding="utf-8", newline="") as f:
        language = {row["pin"]: row["catalogue_language"] for row in csv.DictReader(f)}
    numbers, seen, texts = {}, {}, []
    for pin, family, paragraphs in inclusion.readings(Path(collection)):
        text = Text(pin, family, language[pin])
        for number, paragraph in paragraphs:
            start = len(text.words)
            for place, word in enumerate(spell(paragraph), 1):
                if word not in seen:
                    kept = bare(word)
                    seen[word] = numbers.setdefault(kept, len(numbers)) if kept else -1
                if seen[word] >= 0:
                    text.words.append(seen[word])
                    text.paragraph.append(number)
                    text.place.append(place)
            if len(text.words) > start:
                text.spans.append((start, len(text.words)))
        texts.append(text)
    return sorted(texts, key=lambda t: t.pin), list(numbers)


def paragraphs_of(collection, pins):
    return {pin: [p for _, p in ps] for pin, _, ps in inclusion.readings(Path(collection)) if pin in pins}


# Counts from one half of the families


class Counts:
    def __init__(self, texts, names):
        self.size = len(names)
        arabic, persian, self.pairs = [0] * self.size, [0] * self.size, Counter()
        for text in texts:
            if text.language == "Ara":
                for word in text.words:
                    arabic[word] += 1
                for start, end in text.spans:
                    part = text.words[start:end]
                    self.pairs.update([a * self.size + b for a, b in zip(part, part[1:])])
            elif text.language == "Per":
                for word in text.words:
                    persian[word] += 1
        kinds = sum(1 for a, p in zip(arabic, persian) if a or p)
        arabic_words, persian_words = sum(arabic) + kinds / 2, sum(persian) + kinds / 2
        self.count = arabic
        self.frequency = [(a + .5) / arabic_words for a in arabic]
        self.lean = []
        for name, a, p in zip(names, arabic, persian):
            if any(letter in name for letter in PERSIAN_LETTERS):
                self.lean.append(-LIMIT)
            elif a or p:
                ratio = (a + .5) / arabic_words / ((p + .5) / persian_words)
                self.lean.append(bounded(log(ratio), LIMIT))
            else:
                self.lean.append(0.0)

    def together(self, last, first):
        return self.pairs.get(last * self.size + first, 0)

    def score(self, last, first):
        expected = self.frequency[first]
        ratio = (self.together(last, first) + PRIOR * expected) / ((self.count[last] + PRIOR) * expected)
        return bounded(log(ratio), CAP)


# Pieces and joins


def arabic_runs(words, lean):
    """Runs labelled Arabic when their total lean less the cost of every change is greatest."""
    follows_arabic, follows_persian = bytearray(len(words)), bytearray(len(words))
    arabic = persian = 0.0
    for i, word in enumerate(words):
        if i == 0:
            arabic = lean[word]
            continue
        follows_arabic[i] = arabic >= persian - CHANGE
        follows_persian[i] = persian >= arabic - CHANGE
        arabic, persian = (max(arabic, persian - CHANGE) + lean[word], max(persian, arabic - CHANGE))
    runs, i, now_arabic = [], len(words) - 1, arabic > persian
    while i >= 0:
        same = follows_arabic if now_arabic else follows_persian
        start = i
        while start > 0 and same[start]:
            start -= 1
        if now_arabic:
            runs.append((start, i + 1))
        i, now_arabic = start - 1, not now_arabic
    return runs[::-1]


def find_joins(words, lean, listed):
    """Pieces as (start, end), and joins as (piece number, last word, first word) by position."""
    pieces = [(s, e) for s, e in arabic_runs(words, lean) if e - s >= PIECE]
    joins = []
    for k in range(len(pieces) - 1):
        end, start = pieces[k][1], pieces[k + 1][0]
        if SHORTEST_GAP <= start - end <= LONGEST_GAP:
            if len(listed.intersection(words[end:start])) >= PERSIAN_WORDS:
                joins.append((k, end - 1, start))
    return pieces, joins


class Join:
    __slots__ = "host piece last first status group".split()

    def __init__(self, host, piece, last, first):
        self.host, self.piece, self.last, self.first = host, piece, last, first
        self.status, self.group = "", None


def known(texts, joins, listed):
    """For each join found running on elsewhere, the other records and the places there."""
    tails, heads = defaultdict(list), defaultdict(list)
    for j, join in enumerate(joins):
        words = texts[join.host].words
        for shift in range(EDGE - TOGETHER + 1):
            end = join.last + 1 - shift
            tails[tuple(words[end - TOGETHER:end])].append(j)
            heads[tuple(words[join.first + shift:join.first + shift + TOGETHER])].append(j)
    found = defaultdict(dict)
    for t, text in enumerate(texts):
        words, tail_at, head_at = text.words, [], {}
        for i, key in enumerate(zip(words, words[1:], words[2:])):
            if key in tails:
                tail_at.append((i, key))
            if key in heads:
                head_at[i] = key
        if not head_at:
            continue
        for i, key in tail_at:
            for start in range(i + TOGETHER, min(i + TOGETHER + APART, len(words))):
                if start in head_at:
                    for j in set(tails[key]).intersection(heads[head_at[start]]):
                        if joins[j].host != t:
                            found[j].setdefault(t, (i, start))
                if words[start] in listed:
                    break
    return found


def in_fives(items):
    """Groups of five in order. One left over joins the group before it, and one alone is no group."""
    groups = [items[i:i + GROUP] for i in range(0, len(items), GROUP)]
    if len(groups) > 1 and len(groups[-1]) == 1:
        groups[-2:] = [groups[-2] + groups[-1]]
    return [g for g in groups if len(g) > 1]


# The comparison of orders


def table(counts, lasts, firsts):
    return [[counts.score(a, b) for b in firsts] for a in lasts]


def excess(rows):
    """Score of the real order less the mean over all pairings."""
    return sum(rows[i][i] for i in range(len(rows))) - sum(map(sum, rows)) / len(rows)


def order_sums(rows):
    """The same for every order. The real one comes first."""
    mean = sum(map(sum, rows)) / len(rows)
    return [sum([rows[i][j] for i, j in enumerate(order)]) - mean for order in ORDERS[len(rows)]]


def shuffled(groups, times, rng):
    totals = [0.0] * times
    for sums in groups:
        totals = list(map(add, totals, rng.choices(sums, k=times)))
    return totals


def upper_tail(real, totals):
    return (1 + sum(total >= real - 1e-9 for total in totals)) / (len(totals) + 1)


class Pool:
    """All-Arabic records of one author and half."""

    def __init__(self, texts):
        self.texts, self.starts, self.total = texts, [], 0
        for text in texts:
            self.starts.append(self.total)
            self.total += len(text.words)
        self.by_length = sorted(texts, key=lambda t: -len(t.words))

    def longest(self, family):
        return next((len(t.words) for t in self.by_length if t.family != family), 0)

    def place(self, span, family, rng):
        """A place for a stretch of words outside one family, all places equally likely."""
        for _ in range(1000):
            x = rng.randrange(self.total)
            i = bisect_right(self.starts, x) - 1
            text, start = self.texts[i], x - self.starts[i]
            if start + span <= len(text.words) and text.family != family:
                return text, start
        room = [t for t in self.texts if t.family != family and len(t.words) >= span]
        x = rng.randrange(sum(len(t.words) - span + 1 for t in room))
        for text in room:
            if x <= len(text.words) - span:
                return text, x
            x -= len(text.words) - span + 1

    def slices(self, lengths, family, rng):
        """Successive slices of one record, or of as few records as the lengths allow."""
        out, records = [], 0
        while lengths:
            take, longest = len(lengths), self.longest(family)
            while sum(lengths[:take]) > longest:
                take -= 1
            text, start = self.place(sum(lengths[:take]), family, rng)
            for length in lengths[:take]:
                out.append(text.words[start:start + length])
                start += length
            lengths = lengths[take:]
            records += 1
        return out, records


# Output


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def write_rows(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header.split())
        out.writerows(rows)


def analyse(texts, names, paragraphs, out, shuffles=SHUFFLES, trials=TRIALS, controls=CONTROLS, say=print):
    """Steps 3 to 6, the plantings, the test, the controls and the reading pack."""
    clock = time.time()

    def note(message):
        say(f"{time.time() - clock:6.1f} s  {message}")

    number = {name: i for i, name in enumerate(names)}
    listed = {number[w] for w in spell(LISTED) if w in number}
    debug = {t.family for t in texts if t.pin in DEBUG}
    used = [t for t in texts if t.family not in debug]
    # Counts applied to a half come from the other one.
    counts = [Counts([t for t in used if t.half != h], names) for h in (0, 1)]
    pools = {(author, h): Pool([t for t in used if t.language == "Ara" and t.words
                                and t.author == author and t.half == h])
             for author in sorted({t.author for t in used}) for h in (0, 1)}
    note("counts ready")

    # Joins
    pieces, joins, keys = {}, [], set()
    tally = Counter()
    for t, text in enumerate(texts):
        if text.family in debug or text.language not in ("mixed", "Per"):
            continue
        tally["hosts", text.author, text.language] += 1
        pieces[t], found = find_joins(text.words, counts[text.half].lean, listed)
        tally["pieces", text.author] += len(pieces[t])
        for piece, last, first in found:
            join = Join(t, piece, last, first)
            key = tuple(text.words[last - 1:last + 1]) + tuple(text.words[first:first + 2])
            join.status = "repeat" if key in keys else ""
            keys.add(key)
            joins.append(join)
    fresh = [j for j in joins if not j.status]
    elsewhere = {fresh[i]: places for i, places in known(texts, fresh, listed).items()}
    for join in elsewhere:
        join.status = "known"
    by_host = defaultdict(list)
    for join in joins:
        if not join.status:
            by_host[join.host].append(join)
    groups = []
    for t in sorted(by_host):
        made = in_fives(by_host[t])
        if not made:
            by_host[t][0].status = "single"
        for group in made:
            groups.append((t, group))
            for join in group:
                join.status, join.group = "tested", len(groups)
    tested = [j for j in joins if j.status == "tested"]
    hosts = sorted({t for t, _ in groups})
    families = {texts[t].family for t in hosts}
    for join in joins:
        tally[join.status, texts[join.host].author] += 1

    def pool_of(t):
        return pools[texts[t].author, texts[t].half]

    def span(group):
        return group[-1].first - group[0].last + 1

    placeable = [span(g) <= pool_of(t).longest(texts[t].family) for t, g in groups]
    summary = {
        "records": len(texts), "words_kept": sum(len(t.words) for t in texts), "different_words": len(names),
        "records_in_debug_families": sum(t.family in debug for t in texts),
        "hosts": {f"{a} {k}": n for (kind, a, k), n in sorted(
            (key, n) for key, n in tally.items() if len(key) == 3)},
        "pieces": {a: tally["pieces", a] for a in ("BB", "BH")},
        "joins": {status: {a: tally[status, a] for a in ("BB", "BH")}
                  for status in ("repeat", "known", "single", "tested")},
        "groups": len(groups), "group_sizes": dict(sorted(Counter(str(len(g)) for _, g in groups).items())),
        "hosts_tested": len(hosts), "host_families_tested": len(families),
        "groups_with_room_for_controls": sum(placeable),
    }
    write_json(out / "counts.json", summary)
    note(f"{len(joins)} joins, {len(tested)} tested in {len(groups)} groups, "
         f"{len(hosts)} hosts and {len(families)} families")

    def rows_of(t, group):
        words = texts[t].words
        return table(counts[texts[t].half], [words[j.last] for j in group], [words[j.first] for j in group])

    rows = [rows_of(t, g) for t, g in groups]
    sums = [order_sums(r) for r in rows]
    host_groups = defaultdict(list)
    for g, (t, _) in enumerate(groups):
        host_groups[t].append(g)

    # Plantings, with every real order shuffled away
    planted_rows, found_by_share = [], Counter()
    for share in SHARES:
        for trial in range(1, trials + 1):
            rng = dice(f"plant/{share}/{trial}")
            chosen = set(rng.sample(hosts, max(1, round(len(hosts) * share / 100))))
            real, kept, made, tried, exact, extra = 0.0, [], 0, 0, 0, 0
            for g, (t, group) in enumerate(groups):
                if t not in chosen:
                    kept.append(sums[g])
                    made += len(group)
                    real += rng.choice(sums[g])
            for t in sorted(chosen):
                text, model = texts[t], counts[texts[t].half]
                gaps = [text.words[j.last + 1:j.first] for g in host_groups[t] for j in groups[g][1]]
                lengths = [rng.randint(*SLICE) for _ in range(len(gaps) + 1)]
                parts, records = pool_of(t).slices(lengths, text.family, rng)
                extra += records - 1
                tried += len(gaps)
                words, truth = array("i", parts[0]), set()
                for gap, part in zip(gaps, parts[1:]):
                    last = len(words) - 1
                    words.extend(gap)
                    truth.add((last, len(words)))
                    words.extend(part)
                seen, usable = set(), []
                for _, last, first in find_joins(words, model.lean, listed)[1]:
                    key = tuple(words[last - 1:last + 1]) + tuple(words[first:first + 2])
                    if key not in seen:
                        usable.append((last, first))
                    seen.add(key)
                exact += len(truth.intersection(usable))
                for group in in_fives(usable):
                    kept.append(order_sums(table(model, [words[a] for a, _ in group],
                                                 [words[b] for _, b in group])))
                    real += kept[-1][0]
                    made += len(group)
            p = upper_tail(real, shuffled(kept, TRIAL_SHUFFLES, rng))
            found_by_share[share] += p <= ALPHA
            planted_rows.append((share, trial, len(chosen), tried, exact, extra, made,
                                 f"{real / made:.6f}", f"{p:.3f}", int(p <= ALPHA)))
        note(f"planted in {share}% of hosts, found {found_by_share[share]} of {trials}")
    write_rows(out / "plantings.csv", "share_percent trial hosts joins_planted joins_exact extra_records "
               "joins_in_test D p found", planted_rows)

    # The real order
    total = sum(s[0] for s in sums)
    d = total / len(tested)
    p = upper_tail(total, shuffled(sums, shuffles, dice("shuffle")))
    note(f"D = {d:.6f}, p = {p:.5f}")

    fit = [g for g, ok in enumerate(placeable) if ok]
    fit_joins = sum(len(groups[g][1]) for g in fit)
    d_fit = sum(sums[g][0] for g in fit) / fit_joins
    control_d = []
    for c in range(1, controls + 1):
        rng, value = dice(f"control/{c}"), 0.0
        for g in fit:
            t, group = groups[g]
            text, start = pool_of(t).place(span(group), texts[t].family, rng)
            shift = start - group[0].last
            value += excess(table(counts[texts[t].half], [text.words[j.last + shift] for j in group],
                                  [text.words[j.first + shift] for j in group]))
        control_d.append(value / fit_joins)
    write_rows(out / "controls.csv", "control D", [(i, f"{v:.6f}") for i, v in enumerate(control_d, 1)])
    beaten = sum(d_fit > v for v in control_d)
    note(f"above {beaten} of {controls} controls")

    size = Counter(j.host for j in tested)
    largest = sorted(size, key=lambda t: (-size[t], texts[t].pin))[:3]

    def d_over(chosen):
        n = sum(len(groups[g][1]) for g in chosen)
        return {"joins": n, "D": round(sum(sums[g][0] for g in chosen) / n, 6) if n else None}

    def pair_shares(chosen):
        """How often the two words stand side by side in the counts, really and over all pairings."""
        n = real_pairs = 0
        mean_pairs = 0.0
        for g in chosen:
            t, group = groups[g]
            words, model = texts[t].words, counts[texts[t].half]
            hit = [[model.together(words[i.last], words[j.first]) > 0 for j in group] for i in group]
            n += len(group)
            real_pairs += sum(hit[i][i] for i in range(len(group)))
            mean_pairs += sum(map(sum, hit)) / len(group)
        return {"joins": n, "side_by_side_in_counts": real_pairs, "expected_over_pairings": round(mean_pairs, 2)}

    everything = range(len(groups))
    without = d_over([g for g in everything if groups[g][0] not in largest])
    conditions = {"p_at_most_.01": p <= ALPHA, "above_95_controls": beaten >= BEATEN,
                  "positive_without_three_largest": without["D"] is not None and without["D"] > 0}
    enough = {"joins_300": len(tested) >= JOINS, "families_100": len(families) >= FAMILIES,
              "found_16_of_20": found_by_share[20] >= FOUND}
    verdict = ("inconclusive" if not all(enough.values())
               else "support" if all(conditions.values()) else "no support for this rule")
    write_json(out / "result.json", {
        "D": round(d, 6), "p": round(p, 6), "shuffles": shuffles, "joins": len(tested),
        "controls": {"joins_with_room": fit_joins, "D": round(d_fit, 6), "above": beaten, "of": controls,
                     "lowest": round(min(control_d), 6), "mean": round(sum(control_d) / controls, 6),
                     "highest": round(max(control_d), 6)},
        "without_three_largest": dict(without, left_out=[[texts[t].pin, size[t]] for t in largest]),
        "plantings_found": {f"{s}%": found_by_share[s] for s in SHARES},
        "conditions": conditions, "enough_to_judge": enough, "verdict": verdict,
        "description_only": {
            "by_author": {a: dict(d_over([g for g in everything if texts[groups[g][0]].author == a]))
                          for a in ("BB", "BH")},
            "pairs": pair_shares(everything)}})
    note(verdict)

    table_rows, score_of = [], {}
    group_mean = {}
    for g, (t, group) in enumerate(groups):
        for i, join in enumerate(group):
            group_mean[join] = sum(rows[g][i]) / len(group)
    for join in joins:
        text, model = texts[join.host], counts[texts[join.host].half]
        a, b = text.words[join.last], text.words[join.first]
        score_of[join] = model.score(a, b)
        table_rows.append((text.pin, join.status, join.group or "", join.piece + 1, text.at(join.last),
                           text.at(join.first), join.first - join.last - 1, names[a], names[b],
                           model.together(a, b), f"{score_of[join]:.4f}",
                           f"{group_mean[join]:.4f}" if join in group_mean else ""))
    write_rows(out / "joins.csv", "record status group piece last_at first_at gap last first "
               "side_by_side score mean_in_group", table_rows)
    known_rows = []
    for join in joins:
        if join in elsewhere:
            text, places = texts[join.host], elsewhere[join]
            other = min(places)
            tail, head = places[other]
            known_rows.append((text.pin, text.at(join.last), text.at(join.first), join.first - join.last - 1,
                               texts[other].pin, texts[other].at(tail), texts[other].at(head), len(places)))
    write_rows(out / "known.csv", "record last_at first_at gap other_record other_last_at other_first_at "
               "other_records", known_rows)

    # Runs for blinded readers
    runs = []
    for t in hosts:
        chain = []
        for join in [j for j in by_host[t] if j.status == "tested"] + [None]:
            good = join is not None and score_of[join] >= RUN_SCORE
            if chain and not (good and join.piece == chain[-1].piece + 1):
                if len(chain) > 1:
                    runs.append(chain)
                chain = []
            if good:
                chain.append(join)
    runs = [r[:RUN_JOINS] for r in runs]
    runs.sort(key=lambda r: (-round(sum(score_of[j] for j in r), 9),
                             digest(f"opus-studies/run/{texts[r[0].host].pin}/{r[0].piece}")))
    note(f"{len(runs)} runs of two or more neighboring joins scoring at least {RUN_SCORE:g}")
    key = out / "key"
    key.mkdir(exist_ok=True)
    chosen_runs = runs[:RUNS]
    label = {id(r): chr(65 + i) for i, r in enumerate(chosen_runs)}
    write_rows(key / "runs.csv", "set record joins score first_piece_at last_piece_at", [
        (label.get(id(r), ""), texts[r[0].host].pin, len(r), f"{sum(score_of[j] for j in r):.4f}",
         *(texts[r[0].host].at(pieces[r[0].host][k][0]) for k in (r[0].piece, r[-1].piece + 1))) for r in runs])
    withheld, items = [], []
    for r in chosen_runs:
        t, model, rng = r[0].host, counts[texts[r[0].host].half], dice(f"pack/{label[id(r)]}")
        text, all_pieces = texts[t], pieces[t]
        mine = all_pieces[r[0].piece:r[-1].piece + 2]
        after = r[-1].piece + 2
        if after < len(all_pieces):
            s, e = all_pieces[after]
            withheld.append((label[id(r)], text.pin, text.at(s), text.at(e - 1), e - s, s - mine[-1][1],
                             digest(" ".join(names[w] for w in text.words[s:e]))))
        else:
            withheld.append((label[id(r)], text.pin, "", "", 0, "", ""))

        def score_order(order):
            return sum(model.score(text.words[mine[a][1] - 1], text.words[mine[b][0]])
                       for a, b in zip(order, order[1:]))

        def shown(order):
            """Stretches of the host to show, and None for a mark with the number of words left out."""
            out_parts = []
            for i, k in enumerate(order):
                s, e = mine[k]
                if i == 0:
                    out_parts.append((max(s, e - OUTER), e, 0))
                elif i == len(order) - 1:
                    out_parts.append((s, min(e, s + OUTER), 0))
                elif e - s <= MIDDLE:
                    out_parts.append((s, e, 0))
                else:
                    half = MIDDLE // 2
                    out_parts += [(s, s + half, e - s - MIDDLE), (e - half, e, 0)]
            return out_parts

        real_order, wrong = tuple(range(len(mine))), []
        readings = {tuple(tuple(text.words[s:e]) for s, e in mine)}
        for o in sorted(permutations(real_order), key=lambda o: (-round(score_order(o), 9), o)):
            reading = tuple(tuple(text.words[mine[k][0]:mine[k][1]]) for k in o)
            if len(wrong) < 2 and reading not in readings:
                wrong.append(o)
                readings.add(reading)
        for version, order in [("real", real_order)] + list(zip(("wrong 1", "wrong 2"), wrong)):
            items.append((label[id(r)], version, " ".join(str(k + 1) for k in order),
                          f"{score_order(order):.4f}", text, shown(order)))
        lengths = [(e - s, left) for s, e, left in shown(real_order)]
        donor, start = pool_of(t).place(sum(n + left for n, left in lengths), text.family, rng)
        parts = []
        for n, left in lengths:
            parts.append((start, start + n, left))
            start += n + left
        items.append((label[id(r)], "continuous", "", "", donor, parts))
    write_rows(key / "withheld.csv", "set record from_at to_at words gap digest", withheld)
    dice("pack/order").shuffle(items)
    raw = paragraphs({item[4].pin for item in items}) if items else {}

    def source_words(text, start, end):
        """Written words from one kept word to another, with any separate و between them."""
        first, last, out_words = (text.paragraph[start], text.place[start]), \
            (text.paragraph[end - 1], text.place[end - 1]), []
        for n in range(first[0], last[0] + 1):
            forms = written(raw[text.pin][n - 1])
            out_words += forms[first[1] - 1 if n == first[0] else 0:last[1] if n == last[0] else None]
        return out_words

    pack_rows, key_rows = [], []
    for i, (set_name, version, order, score, text, parts) in enumerate(items, 1):
        shown_words = []
        for s, e, left in parts:
            shown_words += source_words(text, s, e) + ([MARK] if left else [])
        pack_rows.append((i, " ".join(shown_words)))
        key_rows.append((i, set_name, version, order, score, text.pin,
                         " ".join(f"{text.at(s)}-{text.at(e - 1)}" for s, e, _ in parts)))
    if items:
        pack = out / "pack"
        pack.mkdir(exist_ok=True)
        write_rows(pack / "items.csv", "item text", pack_rows)
        write_rows(key / "items.csv", "item set version order score record places", key_rows)
    note(f"{len(items)} items in the reading pack")
    return {"D": d, "p": p, "verdict": verdict, "found": dict(found_by_share), "beaten": beaten,
            "tested": len(tested), "runs": len(runs)}


def run(collection, out):
    """Log the digests first, then load and analyse."""
    here = {name: sha256((HERE / name).read_bytes()).hexdigest() for name in ("study.py", "plan.md")}
    borrowed = {name: sha256((HERE.parent / name).read_bytes()).hexdigest() for name in (
        "all-records/inclusion.py", "partial-inventory/inventory.py", "partial-inventory/snapshot.json",
        "partial-inventory/coverage.csv", "text-families/components.csv", "blind/predict.py")}
    write_json(out / "frozen.json", {"seed": SEED, "sha256": here, "borrowed_sha256": borrowed})
    print("study.py", here["study.py"], flush=True)
    texts, names = load(collection)
    return analyse(texts, names, lambda pins: paragraphs_of(collection, pins), out)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Give the folder of the pinned collection, for example .work/collection")
    run(sys.argv[1], HERE)
