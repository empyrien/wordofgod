#!/usr/bin/env python3
"""After the first "and" of an open petition, how many words pass before the request?

The question, the comparison and its limits are in protocol.md.

    python3 -B run.py RAW OUT

RAW holds the records.csv and forms.tsv that study.py reads. OUT must be new or empty.
"""

import hashlib
import os
import random
import sys
from collections import Counter, defaultdict, namedtuple

import study

HORIZON = 32      # the wait is followed for this many words
MARGIN = 3        # words: the length of one more short by-phrase, such as "و بنور وجهك"
STAGES = (4, 8, 16, 32)
PAIRS = 6         # example pairs for each author
COMMON = 15       # commonest words listed for each side
SEED = "first and"

PARTS = {"initial": study.OPEN, "reserved": study.RESERVED}

# Asking verbs in the two earlier runs: "order after the asking verb" in each summary.json, summed.
EARLIER = {"initial": {"BB": 459, "BH": 3118, "AB": 72},
           "reserved": {"BB": 509, "BH": 2233, "AB": 42}}

REQUEST, VERB, END, OPEN = "request", "asking verb", "end of paragraph", "still open"
CLEAR = ("thy", "the", "who")     # kinds of noun that can be told from the word alone
KINDS = CLEAR + ("other",)

ANY_OPEN = "any open petition, same distance"
ANY_DISTANCE = "'and' + another word, any distance"
SAME_DISTANCE = "'and' + another word, same distance"
MAIN = "'and' + another word, same distance, kind and clause"

RELATIVE = study.RELATIVE - study.words("من ما")
# Words that look like "the ..." or "Thy ..." once hamza seats are removed, but are not such nouns.
NOT_NOUN = study.CALLED | study.ADDRESS | study.NOT_THY | study.words("""
    إليه إليها إليهم إليهما إلينا إليكم إلهك إلهه إلههم
    معك عندك دونك قبلك حولك فوقك وحدك إياك لولاك""")

# at: position of the asking verb in its paragraph, from 0.
# ground, request, verb, end, added, link: words after the asking verb, or None.
Ask = namedtuple("Ask", "pin panel part language paragraph at ground request verb end added "
                        "status link joiner arm kind relative word")


# ---------------------------------------------------------------- reading

def by_word(word):
    """A word that carries the preposition bi-, judged from that word alone."""
    return (word[:1] == study.BEH and len(word) > 2
            and word not in study.ROOT_B and word not in study.NOT_GROUND)


def joined_by(word):
    """'And by ...' written as one word."""
    return word[:1] == study.WAW and by_word(word[1:])


def kind_of(noun):
    """The visible form of a word, with any bi- already removed."""
    if noun in RELATIVE:
        return "who"
    if noun in NOT_NOUN:
        return "other"
    if noun.startswith(study.ALEF + study.LAM) and len(noun) > 3:
        return "the"
    if noun.endswith(study.KAF) and len(noun) > 2:
        return "thy"
    return "other"


def following(positions, point):
    return next((at for at in positions if at > point), None)


def first_event(request, verb, end):
    return min((at, name) for at, name in ((request, REQUEST), (verb, VERB), (end, END))
               if at is not None)


def read_ask(bare, at, request, verb):
    """Follow one asking verb to the first 'and' after its own by-phrase, and the word after that."""
    end = len(bare)
    stop, event = first_event(request, verb, end)
    ground = study.first_ground(bare, at, stop)[0]
    added = link = None
    joiner = arm = kind = word = ""
    relative = False
    if ground is None:
        status = "no by-phrase of its own"
    else:
        added = next((i for i in range(ground + 1, stop) if joined_by(bare[i])
                      or (by_word(bare[i]) and bare[i - 1] in study.LINKS)), None)
        link = next((i for i in range(ground + 1, min(stop, at + study.FAR + 1))
                     if bare[i] in study.LINKS or joined_by(bare[i])), None)
        if link is None:
            status = (event + " before any 'and'" if stop <= at + study.FAR
                      else "no 'and' within reach")
        elif joined_by(bare[link]):
            status = "'and by' written as one word"
        elif link + 1 == stop:
            status = event + " right after 'and'"
        else:
            joiner, word = bare[link], bare[link + 1]
            relative = any(w in RELATIVE or w[1:] in RELATIVE for w in bare[at + 1:link])
            if by_word(word):
                arm, word, status = "by", word[1:], "compared: 'and by'"
            elif word[:1] == study.BEH:
                status = "unclear by-word after 'and'"
            else:
                arm, status = "other", "compared: 'and' + another word"
            if arm:
                kind = kind_of(word)

    def after(position):
        return None if position is None else position - at

    return (at, after(ground), after(request), after(verb), after(end), after(added),
            status, after(link), joiner, arm, kind, relative, word)


def read_paragraph(tokens, where=("",) * 5):
    """Folded words, and one record for each asking verb."""
    pairs = [study.folded(token) for token in tokens]
    seated, bare = [pair[0] for pair in pairs], [pair[1] for pair in pairs]
    if not any(map(study.ASK.fullmatch, bare)):
        return bare, []
    marks = study.find_marks(seated, bare)
    verbs = [at for at, kind, _ in marks if kind == "V"]
    requests = [at for at, kind, _ in marks if kind == "Q"]
    return bare, [Ask(*where, *read_ask(bare, at, following(requests, at), following(verbs, at)))
                  for at in verbs]


def read_collection(raw):
    """Every asking verb of both earlier parts, passages with the same opening counted once."""
    works, text = {}, {}
    for part, splits in PARTS.items():
        chosen, text[part] = study.load_records(raw, splits)
        for pin, (panel, language) in chosen.items():
            works[pin] = (panel, part, language)
    asks, seen, found = [], defaultdict(set), Counter()
    with open(os.path.join(raw, "forms.tsv"), encoding="utf-8-sig", newline="\n") as handle:
        for line in handle:
            pin, _, rest = line.partition("\t")
            if pin not in works:
                continue
            panel, part, language = works[pin]
            paragraph, _, body = rest.partition("\t")
            body = body.rstrip("\r\n")
            tokens = body.split("\t") if body else []
            count = text[part][panel]
            count["paragraphs"] += 1
            count["words"] += len(tokens)
            bare, here = read_paragraph(tokens, (pin, panel, part, language, paragraph))
            if not here:
                continue
            start = here[0].at
            sign = panel + " " + " ".join(bare[start:start + study.SAME_WORDS])
            if part in seen[sign]:
                count["repeated passages left out"] += 1
                continue
            found[part, panel] += len(here)
            elsewhere = bool(seen[sign])
            seen[sign].add(part)
            if elsewhere:
                count["passages left out as already met in the other part"] += 1
                continue
            asks.extend(here)
    return asks, text, found


# ---------------------------------------------------------------- measuring

def wait(ask, link=None, horizon=HORIZON, through=False, end_stops=False):
    """Words from the word after 'and' to the request, and what ended the wait.

    The full horizon is given when no request comes within it. through: a returning asking verb
    does not end the wait. end_stops: a paragraph's end stops the count instead of filling it.
    """
    word = (ask.link if link is None else link) + 1
    at, event = first_event(ask.request, None if through else ask.verb, ask.end)
    if at - word > horizon:
        return horizon, OPEN
    if event == REQUEST:
        return at - word, event
    if event == END and end_stops:
        return at - word - 1, event
    return horizon, event


def cell(ask):
    """What must be identical in the main comparison. Nothing here lies after the word compared."""
    return ask.link, ask.joiner, ask.kind, ask.relative


def compare(rows, overlap=False):
    """Average over cases of the case minus the mean of its own cell's comparators.

    rows: (cell, arm, value). overlap: use the cell weights of study.matched instead.
    """
    cells = {}
    for key, arm, value in rows:
        side = cells.setdefault(key, {"by": [0, 0.0], "other": [0, 0.0]})[arm]
        side[0] += 1
        side[1] += value
    weight = after_by = after_other = 0.0
    cases = comparators = 0
    for sides in cells.values():
        (n, by_sum), (m, other_sum) = sides["by"], sides["other"]
        if n and m:
            w = n * m / (n + m) if overlap else n
            weight += w
            after_by += w * by_sum / n
            after_other += w * other_sum / m
            cases += n
            comparators += m
    if not weight:
        return None
    return {"and by": after_by / weight, "comparison": after_other / weight,
            "difference": (after_by - after_other) / weight,
            "cases": cases, "comparators": comparators}


def rows(asks, key=cell, **how):
    return [(key(ask), ask.arm, wait(ask, **how)[0]) for ask in asks]


def shares(asks, test):
    return compare([(cell(ask), ask.arm, float(test(ask))) for ask in asks])


def pair_up(asks):
    """Looks in cells that hold both sides, and 'and by' cases left without a comparator."""
    clear = [ask for ask in asks if ask.arm and ask.kind in CLEAR]
    shared = ({cell(ask) for ask in clear if ask.arm == "by"}
              & {cell(ask) for ask in clear if ask.arm == "other"})
    matched = [ask for ask in clear if cell(ask) in shared]
    alone = [ask for ask in clear if ask.arm == "by" and cell(ask) not in shared]
    return matched, alone


def still_waiting(ask, link):
    """Up to the word after this distance: own by-phrase given, no request, no returning verb,
    no added by-phrase. What happens later is not consulted."""
    return (ask.ground is not None and ask.ground < link
            and all(at is None or at > link + 1
                    for at in (ask.request, ask.verb, ask.end, ask.added)))


def ladder(asks):
    """The same cases set against four comparison groups, from the loosest to the closest."""
    matched, _ = pair_up(asks)
    cases = [ask for ask in matched if ask.arm == "by"]
    others = [ask for ask in asks if ask.arm == "other"]
    distances = sorted({ask.link for ask in cases})
    waiting = [(link, ask) for link in distances for ask in asks if still_waiting(ask, link)]
    any_open = compare(rows(cases, key=lambda ask: ask.link)
                       + [(link, "other", wait(ask, link)[0]) for link, ask in waiting])
    if any_open:
        any_open["different verbs among comparators"] = len(
            {(ask.pin, ask.paragraph, ask.at) for _, ask in waiting})
    return {
        ANY_OPEN: any_open,
        ANY_DISTANCE: compare(rows(cases + others, key=lambda ask: 0)),
        SAME_DISTANCE: compare(rows(cases + others, key=lambda ask: ask.link)),
        MAIN: compare(rows(matched)),
    }


def resample(asks, rng):
    """The main difference again, after drawing whole works with replacement."""
    by_work = defaultdict(list)
    for ask, row in zip(asks, rows(asks)):
        by_work[ask.pin].append(row)
    works, draws = sorted(by_work), []
    for _ in range(study.RESAMPLES if works else 0):
        drawn = [row for pin in rng.choices(works, k=len(works)) for row in by_work[pin]]
        result = compare(drawn)
        if result:
            draws.append(result["difference"])
    return draws


def without_one(matched, name):
    """The lowest and highest main difference when one work, or one word, is taken out."""
    labelled = [(getattr(ask, name), row) for ask, row in zip(matched, rows(matched))]
    found = []
    for item in sorted({label for label, _ in labelled}):
        result = compare([row for label, row in labelled if label != item])
        if result:
            found.append((result["difference"], item))
    if not found:
        return None
    return {side: {"left out": item, "difference": value}
            for side, (value, item) in (("lowest", min(found)), ("highest", max(found)))}


def read_result(limits, matched):
    """The reading rule fixed in protocol.md."""
    for arm in ("by", "other"):
        side = [ask for ask in matched if ask.arm == arm]
        if len(side) < study.MIN_JOINS or len({ask.pin for ask in side}) < study.MIN_WORKS:
            return "too few to say"
    if limits["difference"] >= MARGIN and limits["low"] > 0:
        return "longer wait after 'and by'"
    if limits["difference"] <= -MARGIN and limits["high"] < 0:
        return "shorter wait after 'and by'"
    if limits["low"] > -MARGIN and limits["high"] < MARGIN:
        return "no difference as large as %d words" % MARGIN
    return "unclear"


def measure(asks, label):
    """All results for one author and one part of the collection."""
    looks = [ask for ask in asks if ask.arm]
    matched, alone = pair_up(asks)
    main = compare(rows(matched))
    draws = resample([ask for ask in looks if ask.kind in CLEAR],
                     random.Random(SEED + " " + label))
    limits = study.spread(main["difference"] if main else None, draws)
    if main:
        main.update({"low": limits["low"], "high": limits["high"], "resamples used": len(draws)})
        for arm, side in (("by", "works among cases"), ("other", "works among comparators")):
            main[side] = len({ask.pin for ask in matched if ask.arm == arm})
    vocabulary = {arm: Counter(ask.word for ask in matched if ask.arm == arm)
                  for arm in ("by", "other")}
    return {
        "main comparison, in words": main,
        "reading": read_result(limits, matched),
        "asking verbs": len(asks),
        "where each asking verb went": Counter(ask.status for ask in asks),
        "word after 'and'": Counter("%s, %s" % (ask.arm, ask.kind) for ask in looks),
        "same cases, four comparison groups": ladder(asks),
        "request begun within": {
            "%d words" % n: shares(matched, lambda ask, n=n: wait(ask, horizon=n)[1] == REQUEST)
            for n in STAGES},
        "how the wait ended": {
            event: shares(matched, lambda ask, event=event: wait(ask)[1] == event)
            for event in (REQUEST, VERB, END, OPEN)},
        "cases without a comparator": {
            "cases": len(alone), "mean wait": study.mean(wait(ask)[0] for ask in alone)},
        "one choice changed": {
            "next 16 words": compare(rows(matched, horizon=16)),
            "next 64 words": compare(rows(matched, horizon=64)),
            "a returning verb does not end the wait": compare(rows(matched, through=True)),
            "a paragraph's end stops the count": compare(rows(matched, end_stops=True)),
            "cell weights of study.py": compare(rows(matched), overlap=True),
            "every kind of word, same distance only": compare(
                rows(looks, key=lambda ask: ask.link)),
        },
        "each kind of word": {
            kind: compare(rows([ask for ask in looks if ask.kind == kind])) for kind in KINDS},
        "one work left out": without_one(matched, "pin"),
        "one word left out": without_one(matched, "word"),
        "words compared": {
            "different words after 'and by'": len(vocabulary["by"]),
            "different words in the comparison": len(vocabulary["other"]),
            "words found on both sides": len(set(vocabulary["by"]) & set(vocabulary["other"])),
            "commonest after 'and by'": dict(vocabulary["by"].most_common(COMMON)),
            "commonest in the comparison": dict(vocabulary["other"].most_common(COMMON)),
        },
    }


# ---------------------------------------------------------------- invented text with known answers

# Constructed sentences, not quotations. For each asking verb: the reason it is not compared, or
# (side, kind of word, relative clause before, words to 'and', wait, what ended the wait).
SENTENCES = (
    ("أَسْأَلُكَ بِرَحْمَتِكَ وَ بِجُودِكَ أَنْ تَغْفِرَ لِي",
     [("by", "thy", False, 2, 1, REQUEST)]),
    ("اسئلک برحمتک و جودک ان تغفر لی",
     [("other", "thy", False, 2, 1, REQUEST)]),
    ("أسألك باسمك الذي خلقت و بالنور أن ترزقني",
     [("by", "the", True, 4, 1, REQUEST)]),
    ("أسألك برحمتك و بجودك يا إلهي",
     [("by", "thy", False, 2, HORIZON, END)]),
    ("أسألك برحمتك و بجودك و أسألك بعزك أن تغفر لي",
     [("by", "thy", False, 2, HORIZON, VERB), "request before any 'and'"]),
    ("أسألك برحمتك و أسألك بجودك أن تغفر لي",
     ["asking verb right after 'and'", "request before any 'and'"]),
    ("أسألك برحمتك أن تغفر لي و أسألك بجودك أن ترزقني",
     ["request before any 'and'", "request before any 'and'"]),
    ("أسألك برحمتك وبجودك أن تغفر لي", ["'and by' written as one word"]),
    ("أسألك باسمك الذي به خلقت و به رزقت أن تغفر لي", ["unclear by-word after 'and'"]),
    ("أسألك أن تغفر لي برحمتك و بجودك", ["no by-phrase of its own"]),
)


def petition(gap, word, tail):
    """'I ask Thee by Thy mercy', filler, 'and' with a word, filler, 'that Thou forgive me'."""
    link = "و " + word + " " if word else ""
    return ("اسئلك برحمتك " + "نور " * gap + link + "نور " * tail + "ان تغفر لي").split()


def invented(effect):
    """Texts in which 'and by' adds exactly `effect` words to the wait.

    'And by' is also made to come earlier in the petition, and to prefer "the" to "Thy". Both of
    those lengthen the wait by themselves: 8 words for an early 'and', 4 words for "the".
    """
    texts = []
    for gap in range(8):
        for noun in ("جودك", "النور"):
            for base in range(5):
                early, the = gap < 4, noun == "النور"
                tail = base + (8 if early else 0) + (4 if the else 0)
                cases = (3 if early else 1) * (3 if the else 1)
                others = (1 if early else 3) * (1 if the else 3)
                texts += [petition(gap, "ب" + noun, tail + effect)] * cases
                texts += [petition(gap, noun, tail)] * others
    return texts


# Six petitions small enough to work through by hand; see protocol.md.
SMALL = (petition(0, "بجودك", 2), petition(0, "جودك", 1), petition(2, "بجودك", 0),
         petition(4, "", 0), petition(8, "", 0), petition(0, "", 0))

# The differences were worked out from the recipe, not taken from a run.
WORLDS = (
    ("six petitions by hand", SMALL,
     {ANY_OPEN: -0.75, ANY_DISTANCE: 1, SAME_DISTANCE: 1, MAIN: 1}),
    ("'and by' adds nothing", invented(0), {ANY_DISTANCE: 6, SAME_DISTANCE: 2, MAIN: 0}),
    ("'and by' adds five words", invented(5), {ANY_DISTANCE: 11, SAME_DISTANCE: 7, MAIN: 5}),
)


def brief(ask):
    if not ask.arm:
        return ask.status
    return (ask.arm, ask.kind, ask.relative, ask.link) + wait(ask)


def run_checks():
    """Expected and found values for invented text. The collection is not opened here."""
    misread = study.self_test()
    checks = [{"check": "sentences of study.py", "expected": [], "found": misread,
               "agrees": not misread}]
    for text, expected in SENTENCES:
        found = [brief(ask) for ask in read_paragraph(text.split())[1]]
        checks.append({"check": text, "expected": expected, "found": found,
                       "agrees": found == expected})
    for name, texts, expected in WORLDS:
        steps = ladder([ask for tokens in texts for ask in read_paragraph(tokens)[1]])
        for step, value in expected.items():
            found = steps[step]["difference"] if steps[step] else None
            checks.append({"check": name + ": " + step, "expected": value, "found": found,
                           "agrees": found is not None and abs(found - value) < 1e-9})
    return checks


# ---------------------------------------------------------------- files

FIELDS = ("pin", "author", "part", "language", "paragraph", "asking_word", "own_by_word",
          "and_word", "side", "kind", "relative_before", "words_to_and", "wait", "ended_by",
          "request_word", "next_asking_word", "first_added_by_word", "words_in_paragraph",
          "status", "in_main_comparison")


def record(ask, matched):
    """One asking verb by its coordinates. Words are numbered from 1 within the paragraph."""
    def place(offset):
        return "" if offset is None else ask.at + offset + 1

    length, ended = wait(ask) if ask.arm else ("", "")
    return (ask.pin, ask.panel, ask.part, ask.language, ask.paragraph, ask.at + 1,
            place(ask.ground), place(ask.link), ask.arm, ask.kind,
            int(ask.relative) if ask.arm else "", ask.link if ask.arm else "", length, ended,
            place(ask.request), place(ask.verb), place(ask.added), ask.at + ask.end,
            ask.status, int(ask in matched))


def example_pairs(matched):
    """Pairs from the main comparison in hash order, every one from a different work."""
    lines = []
    for panel in study.PANELS:
        order = sorted((ask for ask in matched if ask.panel == panel),
                       key=lambda ask: study.rank("pair", ask.pin, ask.paragraph, ask.at))
        used, made = set(), 0
        for case in order:
            if made == PAIRS:
                break
            if case.arm != "by" or case.pin in used:
                continue
            other = next((ask for ask in order if ask.arm == "other" and cell(ask) == cell(case)
                          and ask.pin != case.pin and ask.pin not in used), None)
            if other is None:
                continue
            used |= {case.pin, other.pin}
            made += 1
            lines += [(made,) + record(ask, matched) for ask in (case, other)]
    return lines


def neat(value):
    """The same results with fractions rounded to three places."""
    if isinstance(value, dict):
        return {key: neat(item) for key, item in value.items()}
    return round(value, 3) if isinstance(value, float) else value


def fingerprint(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def sentence(panel, result):
    main = result["main comparison, in words"]
    if main is None:
        return "%s: nothing to compare" % panel
    return ("%s: %.1f words to the request after 'and by', %.1f after 'and' + another word; "
            "difference %+.1f (%s to %s); %d cases, %d comparators; %s" % (
                panel, main["and by"], main["comparison"], main["difference"],
                main["low"], main["high"], main["cases"], main["comparators"],
                result["reading"]))


def main(argv):
    if len(argv) != 3:
        sys.exit("usage: python3 -B run.py RAW OUT")
    raw, out = argv[1:]
    if os.path.isdir(out) and os.listdir(out):
        sys.exit("OUT must be a new or empty folder: " + out)
    os.makedirs(out, exist_ok=True)

    checks = run_checks()
    study.save_json(out, "checks.json", checks)
    if not all(check["agrees"] for check in checks):
        sys.exit("stopped before reading the collection: see checks.json")

    asks, text, found = read_collection(raw)
    authors, matched = {}, set()
    for panel in study.PANELS:
        mine = [ask for ask in asks if ask.panel == panel]
        matched.update(pair_up(mine)[0])
        authors[panel] = {"both": measure(mine, panel + " both")}
        for part in PARTS:
            authors[panel][part] = measure(
                [ask for ask in mine if ask.part == part], panel + " " + part)
            del authors[panel][part]["reading"]     # the rule is applied once, to both parts

    now = {part: {panel: found[part, panel] for panel in study.PANELS} for part in PARTS}
    study.save_json(out, "summary.json", neat({
        "status": "known material: both parts were examined before this question was framed",
        "settings": {
            "own by-phrase within": study.GROUND, "'and' within": study.FAR,
            "wait followed for": HORIZON, "margin in words": MARGIN,
            "fewest on each side": study.MIN_JOINS, "fewest works on each side": study.MIN_WORKS,
            "resamples": study.RESAMPLES, "seed": SEED},
        "source files": {name: fingerprint(os.path.join(raw, name))
                         for name in ("records.csv", "forms.tsv")},
        "text": text,
        "asking verbs found": {"now": now, "earlier runs": EARLIER, "same": now == EARLIER},
        "authors": authors,
    }))
    study.save_csv(out, "verbs.csv", FIELDS, [record(ask, matched) for ask in asks])
    study.save_csv(out, "examples.csv", ("pair",) + FIELDS, example_pairs(matched))
    for panel in study.PANELS:
        print(sentence(panel, authors[panel]["both"]))
    if now != EARLIER:
        print("note: the number of asking verbs differs from the earlier runs")


if __name__ == "__main__":
    main(sys.argv)
