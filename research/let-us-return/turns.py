#!/usr/bin/env python3
"""python3 -B turns.py RAW OUT

When an author says "let us return to what we were saying", do the words that
follow lead back to a definite earlier place? The rules are explained in terms.md.

Python 3.9, standard library only. Reads RAW, writes only to OUT.
"""
import csv
import hashlib
import json
import math
import random
import sys
import unicodedata
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

# Fixed before any run. A change after seeing results is a new study.
FIRST = 40            # words after the expression, used to choose the earlier place
NEXT = 80             # the words after those, used only to check it
AFTER = FIRST + NEXT
WINDOW = 80           # size of each earlier window
MIN_WINDOWS = 5       # at least 400 words must come before
MAX_WINDOWS = 25      # look back 2,000 words at most
SKIP = 3              # window 3 or farther, so at least 160 words are passed over
NEAR = 1              # the check may land one window to either side
RUN = 5               # wording repeated for five words or more is ignored
COMMON = 0.05         # words in more than 5% of families are ignored
SHORT = 3             # words of fewer than three letters are ignored
PERSIAN = 0.075       # share of common Persian words that marks a stretch as Persian
CONTROLS = 9          # comparison places wanted for each expression
MIN_CONTROLS = 3
CLEAR = 200           # comparison places stay this far from any return expression
OPENING = 3           # "at a paragraph opening" means within its first three words
MIN_FAMILIES = 8
DRAWS = 9999
RESAMPLES = 1999
ALPHA = 0.05
RESERVED = "4"        # this split is counted and never scored
PLANTS = 300
MIN_PLANTS = 30
PLANT_GAIN = 0.20
PLANT_HOST = 8 * WINDOW
PLANT_INSERT = 4 * WINDOW
READING_ITEMS = 60
ELSEWHERE = 400
MAIN = ("BB", "BH")

FILES = ("turns.json", "returns.tsv", "places.tsv", "reserved.tsv",
         "reading-1.tsv", "reading-2.tsv", "reading-key.tsv")

LETTERS = {}
for _sources, _target in (
        # alif with hamza, madda or wasla
        ("أإآٱ", "ا"),
        # final ya, Persian ya, ya with hamza
        ("ىیئ", "ي"),
        # waw with hamza
        ("ؤ", "و"),
        # ta marbuta and Persian forms of ha
        ("ةۀە", "ه"),
        # Persian kaf
        ("ک", "ك")):
    for _letter in _sources:
        LETTERS[_letter] = _target


def fold(token):
    """A spelling used only for comparing words. Output for readers is never folded."""
    kept = []
    for letter in unicodedata.normalize("NFKC", token):
        letter = LETTERS.get(letter, letter)
        if letter != "ء" and unicodedata.category(letter) == "Lo":
            kept.append(letter)
    return "".join(kept)


def bag(text):
    return {fold(word) for word in text.split()}


def digest(*parts):
    return hashlib.sha256("|".join(str(p) for p in parts).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- expressions

_WE = ("", "و", "ف", "ل", "ول", "فل", "س", "وس", "فس")
AR_RETURN = {p + "نرجع" for p in _WE} | {p + "رجعنا" for p in ("", "و", "ف")}
AR_ALSO = {p + verb for p in _WE for verb in ("نعود", "نعد")} | {p + "عدنا" for p in ("", "و", "ف")}
AR_BACK = bag("رجع ورجع فرجع")
AR_TALK = bag("القول الكلام الحديث")
AR_TO = fold("الى")
AR_MERGED = bag("بما لما")
AR_WERE = bag("كنا ذكرنا ذكرناه قلنا قلناه")
AR_ENDING = bag("فيه عليه بصدده")
AR_NAMED = bag("ذكره بيانه شرحه تفسيره")
AR_HEAD = bag("اصل ذكر بيان تفسير شرح")
AR_TOPIC = bag("المطلب القول الكلام الحديث الموضوع")
AR_DOUBTFUL = bag("المقصود المقصد المطلوب المراد")

FA_NOUN = fold("رجوع")
FA_TURN = bag("برگردیم بازگردیم")
FA_TURN_LAST = fold("گردیم")
FA_PARTICLE = bag("باز بر")
FA_GO = bag("رویم برویم میرویم آییم آئیم بیاییم")
FA_WE = bag("کنیم میکنیم نمائیم نماییم بنمائیم مینمائیم نمودیم کردیم شویم")
FA_ON = fold("بر")
FA_HEAD = fold("سر")
FA_LEAD = bag("به باصل اصل بر سر الی")
FA_TOPIC = bag("مطلب المطلب سخن")
FA_TO_TOPIC = bag("بمطلب بسخن")
FA_DOUBTFUL = bag("مقصود المقصود مقصد المقصد")
FA_TO_DOUBTFUL = bag("بمقصود بمقصد")

TRIGGERS = (AR_RETURN | AR_ALSO | AR_BACK | FA_TURN | FA_GO
            | {FA_NOUN, FA_TURN_LAST})
MOVES = bag("فاعلم واعلم القصه")
BARI = fold("باری")
THEN, KNOW = fold("ثم"), fold("اعلم")
PERSIAN_WORDS = bag("که است از را این در شد شده بود چون هر نمود نموده آنچه")


def at(words, i):
    return words[i] if 0 <= i < len(words) else ""


def whole(words, last):
    """Take in the end of "what we were in", so no trace of it reaches a blind reader."""
    if at(words, last + 1) in AR_ENDING:
        last += 1
    elif at(words, last + 1) == fold("في") and at(words, last + 2) in AR_NAMED:
        last += 2
    if at(words, last + 1) == "من" and at(words, last + 2) == "قبل":
        last += 2
    return last


def arabic_return(words, i):
    """(kind, first, last) for a return verb at i, or None."""
    if words[i] in AR_RETURN or words[i] in AR_ALSO:
        after = i + 1
    elif words[i] in AR_BACK and at(words, i + 1) in AR_TALK:
        after = i + 2
    else:
        return None
    if at(words, after) in AR_MERGED and at(words, after + 1) in AR_WERE:
        return "stated", i, whole(words, after + 1)
    for j in range(after, after + 3):
        if at(words, j) == AR_TO:
            break
    else:
        return ("elsewhere", i, i) if words[i] in AR_RETURN else None
    goal = j + 2 if at(words, j + 1) in AR_HEAD else j + 1
    if at(words, goal) == "ما" and at(words, goal + 1) in AR_WERE:
        return "stated", i, whole(words, goal + 1)
    if at(words, goal) in AR_TOPIC:
        return "stated", i, goal
    if at(words, goal) in AR_DOUBTFUL:
        return "unclear", i, goal
    if words[i] in AR_BACK:
        return "unclear", i, j
    return ("elsewhere", i, i) if words[i] in AR_RETURN else None


def persian_goal(words, j):
    """(kind, first position) of a phrase such as "to the matter" ending at j."""
    here, before = at(words, j), at(words, j - 1)
    if here in FA_TO_TOPIC:
        return "stated", j
    if here in FA_TO_DOUBTFUL:
        return "unclear", j
    if before in FA_LEAD and (here in FA_TOPIC or here in FA_DOUBTFUL):
        start = j - 2 if at(words, j - 2) in ("به", FA_ON) else j - 1
        return ("stated" if here in FA_TOPIC else "unclear"), start
    return None


def persian_return(words, i):
    this, first = words[i], i
    if this in FA_GO:
        for j in range(i - 3, i + 5):
            goal = persian_goal(words, j)
            if goal and at(words, j - 1) == FA_HEAD:
                return goal[0], min(i, goal[1]), max(i, j)
        return None
    if this == FA_TURN_LAST:
        if at(words, i - 1) not in FA_PARTICLE:
            return None
        first = i - 1
    elif this not in FA_TURN and this != FA_NOUN:
        return None
    for distance in range(1, 5):
        for j in (i + distance, i - distance):
            goal = persian_goal(words, j)
            if goal is None:
                continue
            low, high = min(first, goal[1]), max(i, j)
            if this == FA_NOUN:
                verbs = [k for k in range(low, high + 4) if at(words, k) in FA_WE]
                if not verbs:
                    continue
                high = max(high, verbs[0])
            return goal[0], low, high
    return "elsewhere", first, i


def recognise(words, i):
    return arabic_return(words, i) or persian_return(words, i)


# ---------------------------------------------------------------------- input

def rows(raw, problems):
    """Yield (pin, paragraph number, written tokens) from forms.tsv."""
    with (raw / "forms.tsv").open(encoding="utf-8-sig", newline="\n") as handle:
        for line in handle:
            parts = line.rstrip("\r\n").split("\t")
            if not "".join(parts).strip():
                continue
            if len(parts) < 2 or not parts[1].strip().isdigit():
                problems["unreadable_rows"] += 1
                continue
            tokens = [token for token in parts[2:] if token.strip()]
            if tokens:
                yield parts[0].strip(), int(parts[1]), tokens


class Corpus:
    def __init__(self, raw):
        self.meta = {}
        with (raw / "records.csv").open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                self.meta[row["pin"].strip()] = {
                    key: (row.get(key) or "").strip()
                    for key in ("family", "panel", "split", "words")}
        self.problems = Counter()
        self.names = [""]
        self.text, self.starts, self.numbers = {}, {}, {}
        codes, cache = {"": 0}, {}
        for pin, number, tokens in rows(raw, self.problems):
            if pin not in self.meta:
                self.problems["rows_without_a_record"] += 1
                continue
            if pin not in self.text:
                self.text[pin] = array("i")
                self.starts[pin], self.numbers[pin] = [], []
            text = self.text[pin]
            if self.numbers[pin] and number <= self.numbers[pin][-1]:
                self.problems["paragraphs_out_of_order"] += 1
            self.starts[pin].append(len(text))
            self.numbers[pin].append(number)
            for token in tokens:
                code = cache.get(token)
                if code is None:
                    name = fold(token)
                    code = codes.get(name)
                    if code is None:
                        code = codes[name] = len(self.names)
                        self.names.append(name)
                    cache[token] = code
                text.append(code)

        families = defaultdict(list)
        for pin in self.text:
            families[self.meta[pin]["family"]].append(pin)
        self.families = families
        seen = [0] * len(self.names)
        for pins in families.values():
            present = set()
            for pin in pins:
                present.update(self.text[pin])
            for code in present:
                seen[code] += 1
        total = len(families)
        self.weight = array("d", (
            0.0 if len(name) < SHORT or not seen[code] or seen[code] > COMMON * total
            else math.log(total / seen[code])
            for code, name in enumerate(self.names)))
        self.persian_codes = {codes[w] for w in PERSIAN_WORDS if w in codes}

    def persian(self, stretch):
        hits = sum(1 for code in stretch if code in self.persian_codes)
        return bool(stretch) and hits >= PERSIAN * len(stretch)

    def paragraph(self, pin, i):
        """(paragraph index, its first position, position after its last)."""
        starts = self.starts[pin]
        k = bisect_right(starts, i) - 1
        end = starts[k + 1] if k + 1 < len(starts) else len(self.text[pin])
        return k, starts[k], end

    def address(self, pin, i):
        k, start, _ = self.paragraph(pin, i)
        return self.numbers[pin][k], i - start + 1

    def main(self, pin):
        info = self.meta[pin]
        return info["panel"] in MAIN and info["split"] != RESERVED


def check_totals(raw, corpus):
    """Compare record lengths in the three files. Counts only."""
    result = {"records_csv_compared": 0, "records_csv_different": 0,
              "records_tsv_compared": 0, "records_tsv_different": 0}
    for pin, text in corpus.text.items():
        words = corpus.meta[pin]["words"]
        if words.isdigit():
            result["records_csv_compared"] += 1
            result["records_csv_different"] += int(words) != len(text)
    path = raw / "records.tsv"
    if path.exists():
        with path.open(encoding="utf-8-sig", newline="\n") as handle:
            for line in handle:
                head = line.split(None, 5)
                try:
                    count = int(head[4])
                    total = int(head[5].split(None, count + 1)[count])
                except (IndexError, ValueError):
                    continue
                if head[0] in corpus.text:
                    result["records_tsv_compared"] += 1
                    result["records_tsv_different"] += total != len(corpus.text[head[0]])
    return result


def file_hash(path):
    if not path.exists():
        return None
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


# --------------------------------------------------------------- finding sites

def scan(corpus):
    """Return expressions and other transitions, by record."""
    wanted = {c for c, name in enumerate(corpus.names) if name in TRIGGERS}
    moves = {c for c, name in enumerate(corpus.names) if name in MOVES}
    special = {name: c for c, name in enumerate(corpus.names) if name in (BARI, THEN, KNOW)}
    bari, then, know = (special.get(name, -1) for name in (BARI, THEN, KNOW))
    returns, transitions = {}, {}
    for pin in sorted(corpus.text):
        text = corpus.text[pin]
        found, moving = [], []
        for i, code in enumerate(text):
            if code in wanted:
                _, low, high = corpus.paragraph(pin, i)
                # Tokens without letters (punctuation) do not break an expression.
                where = [k for k in range(max(low, i - 12), min(high, i + 20)) if text[k]]
                words = [corpus.names[text[k]] for k in where]
                hit = recognise(words, where.index(i))
                if hit:
                    found.append({"pin": pin, "kind": hit[0],
                                  "s": where[hit[1]], "e": where[hit[2]] + 1})
            elif code in moves:
                moving.append((i, i + 1))
            elif code == bari and corpus.persian(text[i:i + FIRST]):
                moving.append((i, i + 1))
            elif code == know and i and text[i - 1] == then:
                moving.append((i - 1, i + 1))
        kept = []
        for kind in ("stated", "unclear", "elsewhere"):
            for site in found:
                if site["kind"] == kind and all(abs(site["s"] - k["s"]) > 20 for k in kept):
                    kept.append(site)
        if kept:
            returns[pin] = sorted(kept, key=lambda site: site["s"])
        if moving:
            transitions[pin] = moving
    return returns, transitions


# --------------------------------------------------------------- the measure

def repeated(before, after):
    """Positions in `after` that repeat five or more words found in `before`."""
    runs = {tuple(before[i:i + RUN]) for i in range(len(before) - RUN + 1)}
    hidden = set()
    for i in range(len(after) - RUN + 1):
        if tuple(after[i:i + RUN]) in runs:
            hidden.update(range(i, i + RUN))
    return hidden


def look_up(words, windows, weight):
    """The window sharing most with `words`. 1 is nearest. Ties go to the nearest."""
    best, where = 0.0, None
    for number, window in enumerate(windows, 1):
        value = math.fsum(weight[code] for code in words & window)
        if value > best + 1e-9:
            best, where = value, number
    return where


def measure(before, after, weight, ignore_repeats=True):
    hidden = repeated(before, after) if ignore_repeats else set()
    usable = [(i, code) for i, code in enumerate(after) if i not in hidden and weight[code] > 0]
    first = {code for i, code in usable if i < FIRST}
    # The check may not reuse a word that helped to choose the place.
    following = {code for i, code in usable if i >= FIRST} - first
    size = len(before)
    windows = [set(before[size - WINDOW * n: size - WINDOW * (n - 1)])
               for n in range(1, size // WINDOW + 1)]
    landing = look_up(first, windows, weight)          # sees only the first 40 words
    check = look_up(following, windows, weight)        # sees only the next 80 words
    agree = (landing is not None and check is not None
             and landing >= SKIP and abs(landing - check) <= NEAR)
    return {"landing": landing, "check": check, "agree": agree}


# ---------------------------------------------------------- comparison places

def features(corpus, pin, s, e):
    text = corpus.text[pin]
    _, start, _ = corpus.paragraph(pin, s)
    return (s - start < OPENING, corpus.persian(text[e:e + FIRST]),
            corpus.persian(text[max(0, s - WINDOW):s]))


def choose(corpus, site, pool, avoid, used, same_opening):
    """Up to nine matched places, in an order fixed by a hash of the location."""
    pin = site["pin"]
    want = features(corpus, pin, site["s"], site["e"])
    chosen = []
    for s, e in sorted(pool, key=lambda place: digest("place", pin, place[0])):
        if any(abs(s - other) < CLEAR for other in avoid):
            continue
        if any(abs(s - other) < AFTER for other in used):
            continue
        have = features(corpus, pin, s, e)
        if have[1:] != want[1:] or (same_opening and have[0] != want[0]):
            continue
        chosen.append((s, e))
        used.append(s)
        if len(chosen) == CONTROLS:
            break
    return chosen


def make_set(corpus, site, count, others, ignore_repeats=True):
    text = corpus.text[site["pin"]]
    places = [(site["s"], site["e"])] + others
    return {"site": site, "family": corpus.meta[site["pin"]]["family"],
            "windows": count, "places": places,
            "results": [measure(text[s - count * WINDOW:s], text[e:e + AFTER],
                                corpus.weight, ignore_repeats) for s, e in places]}


def ordinary_sets(corpus, sites, avoid):
    sets, used = [], defaultdict(list)
    for site in sites:
        pin = site["pin"]
        size = len(corpus.text[pin])
        count = min(MAX_WINDOWS, site["s"] // WINDOW)
        if count < MIN_WINDOWS:
            site["status"] = "too_early"
            continue
        if site["e"] + AFTER > size:
            site["status"] = "too_near_the_end"
            continue
        low, high = count * WINDOW, size - AFTER
        opening = features(corpus, pin, site["s"], site["e"])[0]
        positions = corpus.starts[pin] if opening else range(low, high + 1, 10)
        pool = [(c, c) for c in positions if low <= c <= high]
        others = choose(corpus, site, pool, avoid[pin], used[pin], True)
        if len(others) < MIN_CONTROLS:
            site["status"] = "too_few_comparisons"
            continue
        site["status"] = "scored"
        sets.append(make_set(corpus, site, count, others))
    return sets


def transition_sets(corpus, sets, transitions, avoid):
    result, used = [], defaultdict(list)
    for one in sets:
        site, count = one["site"], one["windows"]
        pin = site["pin"]
        size = len(corpus.text[pin])
        pool = [(s, e) for s, e in transitions.get(pin, ())
                if s >= count * WINDOW and e + AFTER <= size]
        others = choose(corpus, site, pool, avoid[pin], used[pin], False)
        if others:
            result.append(make_set(corpus, site, count, others))
    return result


def one_per_copy(corpus, sets):
    """Expressions whose surroundings share eight words in a row count once."""
    parent = list(range(len(sets)))

    def root(n):
        while parent[n] != n:
            parent[n] = parent[parent[n]]
            n = parent[n]
        return n

    seen = {}
    for n, one in enumerate(sets):
        site = one["site"]
        zone = corpus.text[site["pin"]][max(0, site["s"] - FIRST):site["e"] + AFTER]
        for i in range(len(zone) - 7):
            other = seen.setdefault(tuple(zone[i:i + 8]), n)
            if other != n:
                parent[root(n)] = root(other)
    groups = defaultdict(list)
    for n, one in enumerate(sets):
        groups[root(n)].append(one)
    kept = []
    for group in groups.values():
        group.sort(key=lambda one: digest("copy", one["site"]["pin"], one["site"]["s"]))
        kept.append(group[0])
        for one in group[1:]:
            one["site"]["status"] = "copy"
    return sorted(kept, key=lambda one: (one["site"]["pin"], one["site"]["s"]))


# ------------------------------------------------------------------ comparing

def average(values):
    values = list(values)
    return math.fsum(values) / len(values)


def compare(sets, label):
    """Each family counts once. The expression swaps places with its comparisons."""
    families = defaultdict(list)
    for one in sets:
        values = [1.0 if result["agree"] else 0.0 for result in one["results"]]
        total, others = sum(values), len(values) - 1
        families[one["family"]].append(
            (values[0], (total - values[0]) / others,
             [value - (total - value) / others for value in values]))
    report = {"families": len(families), "expressions": len(sets)}
    if len(families) < MIN_FAMILIES:
        report["status"] = "NO_DATA"
        return report
    groups = [families[name] for name in sorted(families)]
    gaps = [average(item[2][0] for item in group) for group in groups]
    observed = average(gaps)
    draw = random.Random("turns|draw|" + label)
    reached = sum(
        average(average(draw.choice(item[2]) for item in group) for group in groups)
        >= observed - 1e-12 for _ in range(DRAWS))
    again = random.Random("turns|resample|" + label)
    spread = sorted(average(again.choice(gaps) for _ in gaps) for _ in range(RESAMPLES))
    p_value = (1 + reached) / (1 + DRAWS)
    report.update({
        "rate_after_expression": round(average(average(i[0] for i in g) for g in groups), 4),
        "rate_at_comparisons": round(average(average(i[1] for i in g) for g in groups), 4),
        "difference": round(observed, 4),
        "interval_95": [round(spread[int(0.025 * RESAMPLES)], 4),
                        round(spread[int(0.975 * RESAMPLES)], 4)],
        "p_one_sided": round(p_value, 5),
        "status": "PASS" if p_value <= ALPHA and observed > 0 else "NOT_SHOWN"})
    return report


def describe(sets, label):
    """The same summary with no probability, for comparisons that decide nothing."""
    report = compare(sets, label)
    report.pop("p_one_sided", None)
    if report["status"] != "NO_DATA":
        report["status"] = "DESCRIPTION_ONLY"
    return report


def planted(corpus):
    """Move real prose between two adjoining stretches. Is the join found again?"""
    need = PLANT_HOST + PLANT_INSERT
    original, made, recovered = [], [], []
    names = sorted((f for f in corpus.families if any(corpus.main(p) for p in corpus.families[f])),
                   key=lambda name: digest("plant", name))
    for name in names:
        if len(made) == PLANTS:
            break
        pins = sorted((p for p in corpus.families[name] if corpus.main(p)
                       and len(corpus.text[p]) >= need + AFTER + PLANT_INSERT + 2 * WINDOW),
                      key=lambda pin: digest("plant", pin))
        if not pins:
            continue
        pin, text = pins[0], corpus.text[pins[0]]
        places = sorted(range(need, len(text) - AFTER + 1, 10),
                        key=lambda c: digest("plant", pin, c))[:20]
        for c in places:
            kind = corpus.persian(text[c:c + FIRST])
            if corpus.persian(text[c - WINDOW:c]) != kind:
                continue
            sources = sorted((d for d in range(0, len(text) - PLANT_INSERT + 1, 40)
                              if d + PLANT_INSERT <= c - need - WINDOW or d >= c + AFTER + WINDOW),
                             key=lambda d: digest("source", pin, d))[:20]
            sources = [d for d in sources if corpus.persian(text[d:d + PLANT_INSERT]) == kind]
            if not sources:
                continue
            d, after = sources[0], text[c:c + AFTER]
            result = measure(text[c - PLANT_HOST:c] + text[d:d + PLANT_INSERT], after, corpus.weight)
            made.append(result["agree"])
            recovered.append(result["agree"] and 4 <= result["landing"] <= 6)
            original.append(measure(text[c - need:c], after, corpus.weight)["agree"])
            break
    report = {"families": len(made)}
    if len(made) < MIN_PLANTS:
        report["can_detect"] = None
        return report
    gain = average(map(float, made)) - average(map(float, original))
    report.update({"rate_with_inserted_prose": round(average(map(float, made)), 4),
                   "of_which_at_the_true_join": round(average(map(float, recovered)), 4),
                   "rate_in_the_original": round(average(map(float, original)), 4),
                   "gain": round(gain, 4), "can_detect": gain >= PLANT_GAIN})
    return report


# --------------------------------------------------------------------- output

def write_table(path, header, table):
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in [header] + table:
            handle.write("\t".join("" if cell is None else str(cell) for cell in row) + "\n")


def written(raw, pins):
    """The tokens exactly as supplied, for the records a reader will see."""
    text = defaultdict(list)
    for pin, _, tokens in rows(raw, Counter()):
        if pin in pins:
            text[pin].extend(tokens)
    return text


def reading_items(corpus, sets):
    """Chosen by the first 40 words alone, so the next 80 can still disagree."""
    items = []
    for one in sorted(sets, key=lambda s: digest("item", s["site"]["pin"], s["site"]["s"]))[:READING_ITEMS]:
        picks = [("return", 0)] + [("ordinary", n) for n in range(1, len(one["places"]))]
        taken = set()
        for kind, n in picks:
            landing = one["results"][n]["landing"]
            if kind in taken or landing is None or landing < SKIP:
                continue
            taken.add(kind)
            s, e = one["places"][n]
            items.append({"kind": kind, "pin": one["site"]["pin"], "s": s, "e": e,
                          "start": s - landing * WINDOW})
    items.sort(key=lambda item: digest("shuffle", item["pin"], item["s"]))
    return items


def write_readings(out, corpus, items, text):
    one, two, key = [], [], []
    for number, item in enumerate(items, 1):
        name, words = "T{:03d}".format(number), text[item["pin"]]
        s, e, start = item["s"], item["e"], item["start"]
        earlier = " ".join(words[start:start + AFTER])
        nearby = " ".join(words[s - AFTER:s])
        first = int(digest("side", item["pin"], s), 16) % 2 == 0
        pair = (earlier, nearby) if first else (nearby, earlier)
        one.append([name, pair[0], pair[1], " ".join(words[e:e + FIRST]), "", "", "", ""])
        two.append([name, " ".join(words[e + FIRST:e + AFTER]), "", "", "", ""])
        key.append([name, item["kind"], "a" if first else "b", item["pin"],
                    corpus.meta[item["pin"]]["family"],
                    *corpus.address(item["pin"], start), *corpus.address(item["pin"], s),
                    *corpus.address(item["pin"], e)])
    write_table(out / "reading-1.tsv",
                ["item", "stretch_a", "stretch_b", "next_words",
                 "continues_a_b_both_neither", "words_that_join_them",
                 "literal_reading", "recognised_text"], one)
    write_table(out / "reading-2.tsv",
                ["item", "words_after_that", "earlier_choice_still_holds",
                 "what_is_asserted_or_asked", "where_sense_breaks", "recognised_text"], two)
    write_table(out / "reading-key.tsv",
                ["item", "kind", "earlier_stretch", "pin", "family",
                 "earlier_paragraph", "earlier_word", "skip_ends_paragraph", "skip_ends_word",
                 "resumes_paragraph", "resumes_word"], key)


# ----------------------------------------------------------------- self-check

def self_check():
    """Invented sentences and numbers. None is quoted from the corpus."""
    def kind(sentence):
        words = [fold(word) for word in sentence.split()]
        hits = [recognise(words, i) for i in range(len(words)) if words[i] in TRIGGERS]
        hits = [hit for hit in hits if hit]
        return hits[0][0] if hits else None

    weight = [1.0] * 1200
    before = list(range(1, 481))       # window 4 is 161 to 240, window 1 is 401 to 480

    def trial(changes):
        after = list(range(1000, 1000 + AFTER))
        for place, value in changes.items():
            after[place] = value
        result = measure(before, after, weight)
        return result["landing"], result["check"], result["agree"]

    def fake(first, rest):
        return [{"family": str(n), "results": [{"agree": first}] + [{"agree": rest}] * 3}
                for n in range(10)]

    phrase = [fold(word) for word in "ثم نرجع الى ما كنا فى ذكره من قبل فاعلم".split()]
    return {
        "whole_expression_taken": recognise(phrase, 1) == ("stated", 1, 8),
        "marks_and_letters_fold": fold("إِلَىٰ") == AR_TO and fold("نمائیم") == fold("نماییم"),
        "arabic_return": kind("فلنرجع الى ما كنا فيه") == "stated",
        "arabic_return_to_god": kind("نرجع الى الله") == "elsewhere",
        "arabic_goal_unclear": kind("نرجع الى المقصود") == "unclear",
        "arabic_quotation_not_matched": kind("انا لله وانا اليه راجعون") is None,
        "persian_return": kind("باری باصل مطلب رجوع نمائیم") == "stated",
        "persian_go_to_the_matter": kind("بر سر مطلب رویم") == "stated",
        "persian_consult_a_book": kind("در این مطلب بکتاب رجوع نمائیم") == "elsewhere",
        "both_blocks_land_together": trial({0: 170, 5: 190, 50: 175, 60: 200}) == (4, 4, True),
        "second_block_stays_near": trial({0: 170, 5: 190, 50: 410, 60: 420}) == (4, 1, False),
        "same_word_cannot_confirm": trial({0: 170, 50: 170}) == (4, None, False),
        "repeated_wording_ignored": trial({n: 170 + n for n in range(5)})[0] is None,
        "clear_difference_passes": compare(fake(True, False), "check")["status"] == "PASS",
        "no_difference_does_not": compare(fake(True, True), "check")["status"] == "NOT_SHOWN",
    }


# ----------------------------------------------------------------------- main

def decide(usable, ordinary, transition, sensitivity):
    if not usable:
        return "DO_NOT_USE"
    if ordinary["status"] == "NO_DATA":
        return "NO_DATA"
    if ordinary["status"] == "PASS":
        return "RETURN_FOUND_AND_SPECIFIC" if transition["status"] == "PASS" else "RETURN_FOUND"
    return "NOT_SHOWN" if sensitivity["can_detect"] else "TOO_WEAK_TO_SAY"


def main(argv):
    if len(argv) != 3:
        raise SystemExit("usage: python3 -B turns.py RAW OUT")
    raw, out = Path(argv[1]).resolve(), Path(argv[2]).resolve()
    if out == raw or raw in out.parents:
        raise SystemExit("OUT must be outside RAW")
    out.mkdir(parents=True, exist_ok=True)
    if any((out / name).exists() for name in FILES):
        raise SystemExit("OUT already holds results from this script")

    checks = self_check()
    corpus = Corpus(raw)
    returns, transitions = scan(corpus)
    everything = [site for pin in sorted(returns) for site in returns[pin]]
    avoid = defaultdict(list)
    for site in everything:
        if site["kind"] != "elsewhere":
            avoid[site["pin"]].append(site["s"])

    def panel(site):
        return corpus.meta[site["pin"]]["panel"]

    def reserved(site):
        return corpus.meta[site["pin"]]["split"] == RESERVED

    def pick(kind, panels):
        return [s for s in everything
                if s["kind"] == kind and panel(s) in panels and not reserved(s)]

    stated, unclear, later = pick("stated", MAIN), pick("unclear", MAIN), pick("stated", ("AB",))
    main_sets = one_per_copy(corpus, ordinary_sets(corpus, stated, avoid))
    move_sets = transition_sets(corpus, main_sets, transitions, avoid)
    unclear_sets = one_per_copy(corpus, ordinary_sets(corpus, unclear, avoid))
    later_sets = one_per_copy(corpus, ordinary_sets(corpus, later, avoid))

    by_family = defaultdict(list)
    for site in pick("elsewhere", MAIN):
        by_family[corpus.meta[site["pin"]]["family"]].append(site)
    names = sorted(by_family, key=lambda name: digest("elsewhere", name))[:ELSEWHERE]
    other_sites = [min(by_family[name], key=lambda s: digest("elsewhere", s["pin"], s["s"]))
                   for name in names]
    other_sets = one_per_copy(corpus, ordinary_sets(corpus, other_sites, avoid))

    ordinary = compare(main_sets, "ordinary")
    transition = compare(move_sets, "transition")
    transition["decides"] = ordinary["status"] == "PASS"
    sensitivity = planted(corpus)

    def one_language(one):
        site = one["site"]
        _, after, before = features(corpus, site["pin"], site["s"], site["e"])
        return after == before

    described = {
        "goal_unclear": describe(unclear_sets, "unclear"),
        "return_to_something_else": describe(other_sets, "elsewhere"),
        "same_language_on_both_sides": describe([s for s in main_sets if one_language(s)], "language"),
        "repeated_wording_kept": describe(
            [make_set(corpus, s["site"], s["windows"], s["places"][1:], False) for s in main_sets],
            "repeats"),
        "the_bab": describe([s for s in main_sets if panel(s["site"]) == "BB"], "BB"),
        "bahaullah": describe([s for s in main_sets if panel(s["site"]) == "BH"], "BH"),
        "abdulbaha": describe(later_sets, "AB"),
    }

    usable = (all(checks.values()) and bool(corpus.text)
              and not corpus.problems["unreadable_rows"]
              and not corpus.problems["paragraphs_out_of_order"])
    answer = decide(usable, ordinary, transition, sensitivity)
    items = reading_items(corpus, main_sets)

    listed = stated + unclear + later
    text = written(raw, {site["pin"] for site in listed} | {item["pin"] for item in items})
    table = []
    for site in listed:
        words, s, e = text[site["pin"]], site["s"], site["e"]
        table.append([site["kind"], site["status"], site["pin"],
                      corpus.meta[site["pin"]]["family"], panel(site),
                      *corpus.address(site["pin"], s),
                      " ".join(words[max(0, s - 15):s]), " ".join(words[s:e]),
                      " ".join(words[e:e + 15]), "", "", ""])
    write_table(out / "returns.tsv",
                ["kind", "status", "pin", "family", "panel", "paragraph", "word",
                 "words_before", "expression", "words_after",
                 "sense_subject_transition_other_quoted", "published_reading", "note"], table)
    write_readings(out, corpus, items, text)

    table = []
    for group, sets in (("ordinary", main_sets), ("transition", move_sets)):
        for number, one in enumerate(sets, 1):
            for n, ((s, _), result) in enumerate(zip(one["places"], one["results"])):
                pin = one["site"]["pin"]
                table.append([group, number, "comparison" if n else "return", pin, one["family"],
                              corpus.meta[pin]["panel"], *corpus.address(pin, s), one["windows"],
                              result["landing"], result["check"], int(result["agree"])])
    write_table(out / "places.tsv",
                ["compared_with", "set", "role", "pin", "family", "panel", "paragraph", "word",
                 "windows", "landing", "check", "agree"], table)

    kept_back = [s for s in everything
                 if s["kind"] == "stated" and panel(s) in MAIN and reserved(s)]
    write_table(out / "reserved.tsv", ["pin", "family", "panel", "paragraph", "word"],
                [[s["pin"], corpus.meta[s["pin"]]["family"], panel(s),
                  *corpus.address(s["pin"], s["s"])] for s in kept_back])

    results = {
        "answer": answer,
        "usable": usable,
        "against_ordinary_places": ordinary,
        "against_other_transitions": transition,
        "sensitivity": sensitivity,
        "described_only": described,
        "counts": {
            "records": len(corpus.text), "families": len(corpus.families),
            "words": sum(len(t) for t in corpus.text.values()),
            "stated": dict(Counter(s["status"] for s in stated)),
            "unclear": dict(Counter(s["status"] for s in unclear)),
            "abdulbaha_stated": dict(Counter(s["status"] for s in later)),
            "stated_kept_back": len(kept_back),
            "reading_items": dict(Counter(item["kind"] for item in items))},
        "self_check": checks,
        "input_problems": dict(corpus.problems),
        "length_check": check_totals(raw, corpus),
        "settings": {
            "first": FIRST, "next": NEXT, "window": WINDOW, "windows": [MIN_WINDOWS, MAX_WINDOWS],
            "skip": SKIP, "near": NEAR, "run": RUN, "common": COMMON, "short": SHORT,
            "persian": PERSIAN, "controls": [MIN_CONTROLS, CONTROLS], "clear": CLEAR,
            "opening": OPENING, "min_families": MIN_FAMILIES, "draws": DRAWS, "alpha": ALPHA,
            "reserved_split": RESERVED, "plant_gain": PLANT_GAIN},
        "input_sha256": {name: file_hash(raw / name)
                         for name in ("records.csv", "forms.tsv", "records.tsv")},
    }
    (out / "turns.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(answer)


if __name__ == "__main__":
    main(sys.argv)
