#!/usr/bin/env python3
"""Do look-alike letters change three of the earlier studies? See audit.md.

    python3 -B probe.py RAW OUT

Shares no code with the earlier programs and does not alter their results. The
source is ASCII: Arabic letters appear as code points or as the one-letter codes
in LETTERS. Outputs hold counts, code points and catalogue numbers, never words.
"""
import csv
import hashlib
import json
import re
import sys
import unicodedata
from array import array
from collections import Counter, defaultdict, namedtuple
from functools import lru_cache
from pathlib import Path

PANELS = ("BB", "BH", "AB")
Text = namedtuple("Text", "lang ids")

# ---------------------------------------------------------------- letters

LETTERS = {chr(point): code for point, code in {
    0x0627: "A", 0x0671: "A", 0x0628: "b", 0x067E: "P", 0x062A: "t", 0x062B: "v",
    0x062C: "j", 0x0686: "C", 0x062D: "H", 0x062E: "x", 0x062F: "d", 0x0630: "X",
    0x0631: "r", 0x0632: "z", 0x0698: "J", 0x0633: "s", 0x0634: "c", 0x0635: "S",
    0x0636: "D", 0x0637: "T", 0x0638: "Z", 0x0639: "E", 0x063A: "g", 0x0641: "f",
    0x0642: "q", 0x0643: "k", 0x06A9: "k", 0x06AA: "k", 0x06AF: "G", 0x0644: "l",
    0x0645: "m", 0x0646: "n", 0x0648: "w", 0x0647: "h", 0x06C1: "h", 0x06BE: "h",
    0x06D5: "h", 0x0629: "p", 0x06C3: "p", 0x064A: "y", 0x06CC: "y", 0x0649: "y",
    0x06D0: "y", 0x06D2: "y", 0x0621: "'", 0x0640: "", 0x06E5: "", 0x06E6: "",
}.items()}

# The single code point written-numbers.py leaves in its own list for each code.
LITERAL = {code: letter for letter, code in LETTERS.items() if code}
LITERAL.update({"A": chr(0x0627), "k": chr(0x06A9), "y": chr(0x06CC),
                "h": chr(0x0647), "p": chr(0x0629)})

ALEF, LAM, WAW, TEH, THAL, NOON = map(chr, (0x0627, 0x0644, 0x0648, 0x062A, 0x0630, 0x0646))
ARABIC_YEH, PERSIAN_YEH, MAQSURA = map(chr, (0x064A, 0x06CC, 0x0649))
MADDA, HAMZA_ABOVE, HAMZA_BELOW = map(chr, (0x0653, 0x0654, 0x0655))
ARABIC_KAF, PERSIAN_KAF, SWASH_KAF = map(chr, (0x0643, 0x06A9, 0x06AA))
YEH_E, YEH_BARREE, TA_GOAL = map(chr, (0x06D0, 0x06D2, 0x06C3))

WATCH = "".join(map(chr, (
    0x0643, 0x06A9, 0x06AA, 0x064A, 0x06CC, 0x0649, 0x06D0, 0x06D2, 0x0626, 0x0629, 0x06C3,
    0x0647, 0x06C0, 0x06C1, 0x06BE, 0x06D5, 0x0621)))

# Look-alikes that a study's own table does not fold.
UNFOLDED = {
    SWASH_KAF: ("shared-speech", "paired-leaves"),
    YEH_E: ("shared-speech", "paired-leaves", "open-petition"),
    YEH_BARREE: ("shared-speech", "doublet-gaps", "open-petition"),
    TA_GOAL: ("doublet-gaps", "open-petition"),
}


@lru_cache(maxsize=1 << 19)
def skeleton(word):
    """One code per letter. Marks go; kaf, yeh, heh and alif variants are joined."""
    out = []
    for ch in unicodedata.normalize("NFKD", word):
        code = LETTERS.get(ch)
        if code is not None:
            if code:
                out.append(code)
        elif ch == HAMZA_ABOVE:
            if out and out[-1] not in "Awyh'":     # hamza over a letter that is no seat
                out.append("'")
        elif ch.isalnum():
            out.append("#%04X" % ord(ch))
    return "".join(out)


def spell(codes):
    return "".join(LITERAL[code] for code in codes)


# ---------------------------------------------------------------- 1. written-numbers.py

LEXICON = """
1 wAHd AHd wAHdp AHdy yk
2 AvnAn Avnyn AvntAn Avntyn vntAn vntyn dw
3 vlAv vlAvp sh
4 ArbE ArbEp ChAr CAr
5 xms xmsp Pnj
6 st stp cc cyc
7 sbE sbEp hft
8 vmAn vmAny vmAnyp hct
9 tsE tsEp nh
10 Ecr Ecrp dh
11 yAzdh
12 dwAzdh
13 syzdh
14 ChArdh
15 PAnzdh
16 cAnzdh
17 hfdh
18 hjdh
19 nwzdh
20 Ecrwn Ecryn byst
30 vlAvwn vlAvyn sy
40 ArbEwn ArbEyn Chl
50 xmswn xmsyn PnjAh
60 stwn styn cSt
70 sbEwn sbEyn hftAd
80 vmAnwn vmAnyn hctAd
90 tsEwn tsEyn nwd
100 mAyp myp mA'p Sd
200 mAytAn mAytyn mytAn mytyn
300 vlAvmAyp sySd
400 ArbEmAyp
500 xmsmAyp
600 stmAyp
700 sbEmAyp
800 vmAnmAyp
900 tsEmAyp
1000 Alf AlAf hzAr
"""
NUMBERS = {}
for _row in LEXICON.strip().splitlines():
    _value, *_forms = _row.split()
    NUMBERS.update((form, int(_value)) for form in _forms)
FROZEN = {spell(form): value for form, value in NUMBERS.items()}
WIDE = {form.replace("p", "h"): value for form, value in NUMBERS.items()}
# Once letters are joined these also spell an ordinary word.
AMBIGUOUS = {"AHdy", "mAyh", "myh", "mytAn", "mytyn"}

THRESHOLDS = ((8, 6), (6, 3))
ENOUGH, MOST = 5, 7
STAGES = ("frozen", "letters", "letters and ta", "without ambiguous")


def number(word, table, waw="w", article="Al"):
    """Whole word, then without waw, without the article, without both."""
    plain = word[1:] if len(word) > 1 and word[0] == waw else word
    for form in (word, plain, uncover(word, article), uncover(plain, article)):
        if form in table:
            return form, table[form]
    return None


def uncover(word, article):
    return word[2:] if len(word) > 2 and word[:2] == article else word


@lru_cache(maxsize=1 << 18)
def wide_number(flat):
    got = number(flat, WIDE)
    return got[1] if got else 0


def number_tables(words):
    tables, clashes = {stage: {} for stage in STAGES}, 0
    for i, word in words.items():
        flat = skeleton(word)
        old = number(word, FROZEN, WAW, ALEF + LAM)
        joined = number(flat, NUMBERS)
        wide = number(flat.replace("p", "h"), WIDE)
        if old:
            tables["frozen"][i] = tables["without ambiguous"][i] = old[1]
            clashes += not wide or wide[1] != old[1]
        if joined:
            tables["letters"][i] = joined[1]
        if wide:
            tables["letters and ta"][i] = wide[1]
            if not old and wide[0] not in AMBIGUOUS:
                tables["without ambiguous"][i] = wide[1]
    return tables, clashes


def field(found, offset, tape):
    """Which works that study would have used, given the numbers found in each."""
    counts, chosen = {}, None
    for opening, later in THRESHOLDS:
        need = opening + later
        pins = [pin for pin, sites in found.items() if len(sites) >= need
                and offset[pin] + sum(value for _, value in sites[:need]) <= tape]
        counts["%d+%d" % (opening, later)] = len(pins)
        if chosen is None and len(pins) >= ENOUGH:
            chosen = need, pins
    enough = chosen is not None
    need, pins = chosen if enough else (need, pins)
    pins.sort(key=lambda pin: (-len(found[pin]), -sum(value for _, value in found[pin]),
                               hashlib.sha256(pin.encode("utf-8")).hexdigest()))
    return {"candidates": counts, "enough": enough, "numbers per work": need,
            "works": pins[:MOST]}


def replay_numbers(texts, tables):
    pins = sorted(pin for pin, text in texts.items() if text.lang in ("ar", "fa"))
    offset, tape = {}, 0
    for pin in pins:
        offset[pin] = tape
        tape += len(texts[pin].ids)
    found, report, by_value = {}, {}, {}
    for stage in STAGES:
        table = tables[stage]
        found[stage] = {pin: [(at, table[i]) for at, i in enumerate(texts[pin].ids) if i in table]
                        for pin in pins}
        by_value[stage] = Counter(value for sites in found[stage].values() for _, value in sites)
        by_lang = Counter()
        for pin, sites in found[stage].items():
            by_lang[texts[pin].lang] += len(sites)
        report[stage] = {"numbers found": sum(by_value[stage].values()),
                         "by language": dict(by_lang),
                         "works with a number": sum(map(bool, found[stage].values()))}
        report[stage].update(field(found[stage], offset, tape))
    base = report["frozen"]
    need = base["numbers per work"]
    for stage in STAGES[1:]:
        kept = set(base["works"]) & set(report[stage]["works"])
        same = sum(found[stage][pin][:need] == found["frozen"][pin][:need] for pin in base["works"])
        report[stage]["frozen works still chosen"] = len(kept)
        report[stage]["frozen works with the same path"] = same
    last = report[STAGES[-1]]
    changed = (any(last[key] != base[key] for key in ("enough", "numbers per work", "works"))
               or last["frozen works with the same path"] < len(base["works"]))
    return {"works read": len(pins), "words read": tape, "stages": report,
            "selection or path changes": changed}, by_value


# ---------------------------------------------------------------- 2. open-petition.py

SET_ASIDE = frozenset("BB00005 BB00032 BB00038 BB00063 BH00018 BH00132".split())
ASK = re.compile("[wf]?l?[An]s[Ay']{1,2}lk")
THAT, THAT_NOT = {"An", "wAn", "bAn", "wbAn"}, {"AlA", "wAlA", "bAlA"}
NOT_VERB = {"tlk", "tHt", "tlqA'"}
ADDRESS = {"Allhm", "sbHAnk", "sbHnk", "wsbHAnk", "fsbHAnk"}
CALL = {"yA", "wyA", "fyA", "Ay"}
CALLED = {"Alhy", "rb", "rby", "rbnA", "AlhnA", "sydy", "mwlAy", "mHbwby", "mqSwdy"}
REACH, NEAR, JOIN = 128, 8, 64


def alif_marks(token):
    """Marks written on the first plain alif of a token."""
    text, marks = unicodedata.normalize("NFKD", token), ""
    for ch in text[text.find(ALEF) + 1:]:
        if not unicodedata.combining(ch):
            break
        marks += ch
    return marks


def last_letter(token):
    return [ch for ch in unicodedata.normalize("NFKD", token) if LETTERS.get(ch)][-1]


def asks_that(tokens, flat, i):
    """'an or bi-'an, or its negative, followed by a verb in t-."""
    if flat[i] in THAT:
        marks = alif_marks(tokens[i])
        if HAMZA_BELOW in marks or MADDA in marks:
            return False
        verb = i + 2 if i + 1 < len(flat) and flat[i + 1] == "lA" else i + 1
    elif flat[i] in THAT_NOT and HAMZA_ABOVE in alif_marks(tokens[i]):
        verb = i + 1
    else:
        return False
    return (verb < len(flat) and flat[verb][:1] == "t" and len(flat[verb]) >= 3
            and flat[verb] not in NOT_VERB)


def petition(tokens, tally):
    """Count requests that follow 'ala, by the yeh with which 'ala is written."""
    flat = [skeleton(token) for token in tokens]
    asks = [i for i, word in enumerate(flat) if ASK.fullmatch(word)]
    called = any(word in ADDRESS for word in flat) or any(
        a in CALL and b in CALLED for a, b in zip(flat, flat[1:]))
    if not asks and not called:
        return
    kind = "asking: " if asks else "call only: "
    tally[kind + "paragraphs"] += 1
    names = {MAQSURA: "alif maqsura", PERSIAN_YEH: "Persian yeh", ARABIC_YEH: "Arabic yeh"}
    through = []
    for i, word in enumerate(flat):
        if word == "Ely":
            tally[kind + "'ala with " + names.get(last_letter(tokens[i]), "another yeh")] += 1
        if not asks_that(tokens, flat, i):
            continue
        tally[kind + "requests by form"] += 1
        before = i - 2 if i > 1 and flat[i - 1] == "w" else i - 1
        if before >= 0 and flat[before] == "Ely":
            if last_letter(tokens[before]) == MAQSURA:
                tally[kind + "after 'ala, set aside as planned"] += 1
            else:
                tally[kind + "after 'ala, let through"] += 1
                through.append(i)
    if asks:
        tally["asking: verbs"] += len(asks)
        tally["asking: verbs within reach"] += sum(
            any(verb < i <= verb + REACH for i in through) for verb in asks)
        tally["asking: verbs with one very near"] += sum(
            any(verb < i <= verb + NEAR for i in through) for verb in asks)
    elif through:
        joins = [i for i, word in enumerate(flat) if (word[:2] == "wb" and len(word) > 3)
                 or (word[:1] == "b" and i and flat[i - 1] in ("w", "vm"))]
        tally["call only: joins within reach"] += sum(
            any(abs(i - at) <= JOIN + 1 for i in through) for at in joins)


# ---------------------------------------------------------------- 3. alternating-voices.py

SEEN = """
BB00005 BB00019 BB00023 BB00029 BB00149 BB00207 BB00231 BB00381 BB00678
BH00145 BH00273 BH00338 BH00382 BH00435 BH00603 BH00843 BH01112 BH02831
BH03676 BH04088 BH06534 BH08342 BH08663 BH09751 BH10977
""".split()
LIGHT = {WAW, PERSIAN_YEH + ALEF, ARABIC_YEH + ALEF}
LISTED = {ALEF + LAM + rest for rest in (
    PERSIAN_YEH, MAQSURA, ALEF,
    THAL + PERSIAN_YEH, THAL + ARABIC_YEH, THAL + MAQSURA,
    TEH + PERSIAN_YEH, TEH + ARABIC_YEH, TEH + MAQSURA,
    THAL + PERSIAN_YEH + NOON, THAL + ARABIC_YEH + NOON)}
LISTED_FLAT = {skeleton(word) for word in LISTED}
TWINS = str.maketrans({PERSIAN_YEH: ARABIC_YEH, YEH_E: ARABIC_YEH, YEH_BARREE: ARABIC_YEH,
                       PERSIAN_KAF: ARABIC_KAF, SWASH_KAF: ARABIC_KAF})
ROUNDS, SHORT, LONG = 8, 7, 40


def singles(x, a, b, pair):
    """Position of each word that occurs once in x[a:b], leaving out the pair."""
    at, again = {}, set()
    for i in range(a, b):
        if x[i] in at:
            again.add(x[i])
        else:
            at[x[i]] = i
    return {w: i for w, i in at.items() if w not in again and w not in pair}


def turn_taking(x):
    """Marker lists (position, width) where one pair and one word alternate."""
    where = defaultdict(list)
    for i in range(len(x) - 1):
        where[x[i], x[i + 1]].append(i)
    for pair, spots in where.items():
        if len(spots) < ROUNDS:
            continue
        chains = [[0]]
        for n in range(1, len(spots)):
            if SHORT <= spots[n] - spots[n - 1] <= LONG:
                chains[-1].append(n)
            else:
                chains.append([n])
        for chain in chains:
            if len(chain) < ROUNDS:
                continue
            low = chain[0]
            turns = [singles(x, spots[n] + 2, spots[n + 1], pair) for n in chain[:-1]]
            for k, turn in enumerate(turns):
                for w in turn:
                    if k and w in turns[k - 1]:
                        continue
                    end = k
                    while end < len(turns) and w in turns[end]:
                        end += 1
                    if end - k >= ROUNDS - 1:
                        yield markers(x, spots, low + k, low + end, w,
                                      [turns[n][w] for n in range(k, end)])


def markers(x, spots, first, last, w, places):
    marks = []
    for n, place in zip(range(first, last), places):
        marks += [(spots[n], 2), (place, 1)]
    marks.append((spots[last], 2))
    floor = max(0, spots[first] - LONG, spots[first - 1] + 2 if first else 0)
    for i in range(spots[first] - 1, floor - 1, -1):
        if x[i] == w:
            marks.insert(0, (i, 1))
            break
    ceiling = min(len(x), spots[last] + LONG,
                  spots[last + 1] if last + 1 < len(spots) else len(x))
    for i in range(spots[last] + 2, ceiling):
        if x[i] == w:
            marks.append((i, 1))
            break
    return marks


def accept(x, marks, common, light, titles):
    """Grow the two frames, then apply that study's conditions to the sixteen pieces."""
    left, right = [p + n for p, n in marks[:-1]], [p for p, _ in marks[1:]]
    for side in (0, 1):
        mine = range(side, len(left), 2)
        while all(left[k] < right[k] for k in mine) and len({x[left[k]] for k in mine}) == 1:
            for k in mine:
                left[k] += 1
        while all(left[k] < right[k] for k in mine) and len({x[right[k] - 1] for k in mine}) == 1:
            for k in mine:
                right[k] -= 1
    lead, answer = left[2] - right[1], left[1] - right[0]
    if (lead == 1 and x[right[1]] in common) or (answer == 1 and x[right[0]] in common):
        return None
    pieces = [tuple(x[a:b]) for a, b in zip(left, right)]
    if any(len(p) > 10 or sum(w not in light for w in p) < 2 for p in pieces):
        return None
    for side in (0, 1):
        voice = pieces[side::2]
        if len(set(voice)) < len(voice):
            return None
        for block in (voice[:4], voice[4:]):
            if len({w for p in block for w in p if w not in light}) < 8:
                return None
            if sum(all(w in titles or w in light for w in p) for p in block) > 1:
                return None
    need = sum(b - a for a, b in zip(left[0::2], right[0::2]))
    if right[-1] + lead + need > len(x) and left[0] - lead - need < 0:
        return None
    return -lead - answer, tuple(zip(left, right))


def best_stretch(x, common, light, titles):
    best, size = None, 2 * ROUNDS + 1
    if len(x) < ROUNDS * SHORT:
        return None
    for marks in turn_taking(x):
        for s in range(len(marks) - size + 1):
            part = marks[s:s + size]
            if any(q - p - n < 2 for (p, n), (q, _) in zip(part, part[1:])):
                continue
            got = accept(x, part, common, light, titles)
            if got:
                best = got if best is None else min(best, got)
                break
    return best


def survey(texts, info, words, seen, twins):
    """That study's search, with its own spelling or with twin letters joined."""
    first, same = {}, {}
    for i, word in words.items():
        same[i] = first.setdefault(word.translate(TWINS) if twins else word, i)
    titles, light = set(), set()
    for i, word in words.items():
        if word in LIGHT:
            light.add(same[i])
        if word.startswith((ALEF + LAM, WAW + ALEF + LAM)) and not (
                skeleton(word) in LISTED_FLAT if twins else word in LISTED):
            titles.add(same[i])
    runs, tallies = {}, defaultdict(Counter)
    for pin, text in texts.items():
        row = info.get(pin)
        if row is None or row["panel"] not in PANELS or row["split"] == "4":
            continue
        runs[pin] = [same[i] for i in text.ids]
        tallies[row["lang"]].update(runs[pin])
    common = {lang: {w for w, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:20]}
              for lang, c in tallies.items()}
    return {pin: best_stretch(x, common[info[pin]["lang"]], light, titles)
            for pin, x in runs.items() if pin not in seen}


def replay_titles(texts, info, families, words):
    seen = {families.get(pin, pin) for pin in SEEN}
    scope = [pin for pin in texts if pin in info and pin not in seen
             and info[pin]["panel"] in PANELS and info[pin]["split"] != "4"]
    missed = {i for i, word in words.items()
              if word.startswith(ALEF + LAM) and word not in LISTED and skeleton(word) in LISTED_FLAT}
    groups = defaultdict(set)
    for word in set(words.values()):
        groups[word.translate(TWINS)].add(word)
    shared = {i for i, word in words.items() if len(groups[word.translate(TWINS)]) > 1}
    uses, works, two_ways = 0, 0, 0
    for pin in scope:
        ids = texts[pin].ids
        n = sum(i in missed for i in ids)
        uses, works = uses + n, works + bool(n)
        if shared:
            kinds = defaultdict(set)
            for i in set(ids):
                if i in shared:
                    kinds[words[i].translate(TWINS)].add(words[i])
            two_ways += any(len(kind) > 1 for kind in kinds.values())
    result = {"works searched": len(scope), "particle spellings missing from the list": len(missed),
              "their uses": uses, "works using them": works,
              "index words that differ only in kaf or yeh": len(shared),
              "works with one word under two such spellings": two_ways}
    if not uses and not shared:
        result["replay"] = "not needed: no listed particle is missed and no spelling is split"
        return result
    old, new = (survey(texts, info, words, seen, twins) for twins in (False, True))

    def by_panel(pins):
        return dict(Counter(info[pin]["panel"] for pin in pins))

    moved = [pin for pin in old if old[pin] and new[pin] and old[pin][1] != new[pin][1]]
    result["replay"] = {
        "frozen, compare with families_with_a_stretch": by_panel(p for p in old if old[p]),
        "reconciled": by_panel(p for p in new if new[p]),
        "works gained": sorted(p for p in new if new[p] and not old[p]),
        "works lost": sorted(p for p in old if old[p] and not new[p]),
        "works whose stretch moves": sorted(moved)}
    return result


# ---------------------------------------------------------------- input

def load(raw):
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    info = {row["pin"]: row for row in rows if row["pin"] == row["family"]}
    families = {row["pin"]: row["family"] for row in rows}
    words, texts = {}, {}
    with open(raw / "forms-index.tsv", encoding="utf-8-sig") as handle:
        for line in handle:
            cells = line.rstrip("\r\n").split("\t", 2)
            if len(cells) == 3:
                words[int(cells[0])] = cells[2]
    with open(raw / "records.tsv", encoding="utf-8-sig") as handle:
        for line in handle:
            cells = line.split()
            if not cells or cells[0] != cells[1]:
                continue
            count = int(cells[4])
            total = int(cells[4 + count]) if count else 0
            rest = cells[5 + count:]
            if len(rest) == total + 1:       # the total stands before the ids
                rest = rest[1:]
            if len(rest) != total:
                raise SystemExit("records.tsv: cannot parse " + cells[0])
            texts[cells[0]] = Text(cells[2], array("i", map(int, rest)))
    return info, families, words, texts


def read_forms(raw, info, words, texts, table):
    """One pass over the written text: letters, petitions, and numbers against the index."""
    letters, petitions, rows = defaultdict(Counter), defaultdict(Counter), {}
    flat = {i: skeleton(word).replace("p", "h") for i, word in words.items()}
    with open(raw / "forms.tsv", encoding="utf-8-sig", newline="\n") as handle:
        for line in handle:
            pin, _, rest = line.rstrip("\r\n").partition("\t")
            row = info.get(pin)
            tokens = rest.partition("\t")[2].split("\t")
            full = [token for token in tokens if token.strip()]
            if row is None or not full:
                continue
            panel, split = row["panel"], row["split"].strip()
            if panel in PANELS and split in "0123":
                for ch in WATCH:
                    letters[panel][ch] += line.count(ch)
            if panel in PANELS and split in "012" and pin not in SET_ASIDE:
                petition(tokens, petitions[panel])
            text = texts.get(pin)
            if text is None or text.lang not in ("ar", "fa"):
                continue
            tally = rows.setdefault(pin, Counter())
            at = tally["at"]
            for token, i in zip(full, text.ids[at:at + len(full)]):
                shape = skeleton(token).replace("p", "h")
                written, indexed = wide_number(shape), table.get(i, 0)
                tally["words with the same letters"] += shape == flat.get(i)
                if written or indexed:
                    tally["number in both" if written == indexed else "number in the index only"
                          if not written else "number in the text only" if not indexed
                          else "different numbers"] += 1
            tally["at"] = at + len(full)
    agreement = Counter()
    for pin, tally in rows.items():
        if tally["at"] != len(texts[pin].ids):
            agreement["works that do not line up"] += 1
            continue
        agreement["works that line up"] += 1
        agreement["words compared"] += tally.pop("at")
        agreement.update(tally)
    return letters, petitions, agreement


def digest(path):
    value = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


# ---------------------------------------------------------------- constructed examples

def self_check():
    """Invented examples, read before RAW is opened."""
    failed = []

    def expect(name, got, wanted):
        if got != wanted:
            failed.append("%s: %r, expected %r" % (name, got, wanted))

    ask = spell("As") + chr(0x0623) + LAM
    expect("kaf", {skeleton(ask + kaf) for kaf in (ARABIC_KAF, PERSIAN_KAF)}, {"AsAlk"})
    thirty = spell("vlAv") + "%s" + NOON
    expect("thirty, frozen", [bool(number(thirty % yeh, FROZEN, WAW, ALEF + LAM))
                              for yeh in (PERSIAN_YEH, ARABIC_YEH)], [True, False])
    expect("thirty, joined", [wide_number(skeleton(thirty % yeh))
                              for yeh in (PERSIAN_YEH, ARABIC_YEH)], [30, 30])
    expect("prefixes", number("wAlsbE", NUMBERS), ("sbE", 7))
    passed = []
    for yeh in (MAQSURA, PERSIAN_YEH, ARABIC_YEH):
        tally = Counter()
        petition([spell("AsAlk"), spell("brHmtk"), spell("El") + yeh, spell("An"),
                  spell("tgfr"), spell("ly")], tally)
        passed.append((tally["asking: after 'ala, let through"], tally["asking: verbs within reach"]))
    expect("'ala", passed, [(0, 0), (1, 1), (1, 1)])
    x = []
    for r in range(10):
        own = range(100 + 6 * r, 106 + 6 * r)
        x += [1, 2, *own[:3], 3, *own[3:]]
    x += range(1000, 1040)
    lists = {100, 101, 102, 106, 107, 108}
    starts = []
    for titles in (set(), lists):
        got = best_stretch(x, set(), set(), titles)
        starts.append(got and (got[0], got[1][0]))
    expect("alternation", starts, [(-3, (2, 5)), (-3, (6, 9))])
    if failed:
        raise SystemExit("constructed examples misread:\n" + "\n".join(failed))


# ---------------------------------------------------------------- output

def write_table(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        for row in [header] + rows:
            handle.write("\t".join(map(str, row)) + "\n")


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -B probe.py RAW OUT")
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    if out.exists() and any(out.iterdir()):
        raise SystemExit("OUT must be new or empty")
    self_check()
    out.mkdir(parents=True, exist_ok=True)

    info, families, words, texts = load(raw)
    tables, clashes = number_tables(words)
    numbers, by_value = replay_numbers(texts, tables)
    titles = replay_titles(texts, info, families, words)
    letters, petitions, agreement = read_forms(raw, info, words, texts, tables["letters and ta"])

    uses = Counter()
    for text in texts.values():
        if text.lang in ("ar", "fa"):
            uses.update(text.ids)
    index_types, index_uses = Counter(), Counter()
    for i, word in words.items():
        for ch in set(word) & set(WATCH):
            index_types[ch] += 1
            index_uses[ch] += uses[i]

    numbers["list"] = {
        "spellings": len(NUMBERS),
        "with yeh": sum("y" in form for form in NUMBERS),
        "with ta marbuta": sum("p" in form for form in NUMBERS),
        "with either": sum("y" in form or "p" in form for form in NUMBERS)}
    numbers["index words given another value once joined"] = clashes
    numbers["written text against index"] = dict(agreement)

    write_table(out / "letters.tsv",
                ("code_point", "name", "index_words", "index_uses") + tuple(
                    "text_" + panel for panel in PANELS),
                [("U+%04X" % ord(ch), unicodedata.name(ch), index_types[ch], index_uses[ch])
                 + tuple(letters[panel][ch] for panel in PANELS) for ch in WATCH])
    write_table(out / "numerals.tsv", ("value",) + tuple(s.replace(" ", "_") for s in STAGES),
                [(value,) + tuple(by_value[stage][value] for stage in STAGES)
                 for value in sorted(set(NUMBERS.values()))])
    summary = {
        "written-numbers": numbers,
        "open-petition, splits 0-2": {panel: dict(sorted(petitions[panel].items()))
                                      for panel in PANELS},
        "alternating-voices, splits 0-3": titles,
        "letters some tables leave unfolded, splits 0-3": {
            "U+%04X" % ord(ch): {"studies": studies,
                                 "in the text": sum(letters[panel][ch] for panel in PANELS)}
            for ch, studies in UNFOLDED.items()},
        "sha256": {path.name: digest(path) for path in (
            raw / "records.csv", raw / "records.tsv", raw / "forms-index.tsv",
            raw / "forms.tsv", Path(__file__))},
    }
    with open(out / "summary.json", "w", encoding="utf-8", newline="\n") as handle:
        json.dump(summary, handle, indent=1)
        handle.write("\n")


if __name__ == "__main__":
    main()
