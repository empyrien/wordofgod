#!/usr/bin/env python3
"""Crossed readings at repeated phrases. The plan is in protocol.md.

Usage: python3 -B test.py RAW OUT
Python 3.9 standard library only. No network, no subprocesses.
"""
import csv
import hashlib
import json
import random
import sys
import unicodedata
from bisect import bisect_right
from collections import Counter, defaultdict, namedtuple
from functools import lru_cache
from itertools import groupby, product
from operator import mul
from pathlib import Path

# ---------------------------------------------------------------- fixed choices

SALT = "crossed-readings-1"
LEAD = 4            # words shown before the marked word
SPAN = 12           # the cut falls at most this many words after the marked word
AFTER = 16          # words read after the cut
LOOKBACK = 64       # how far back a return is checked for a waiting word
PAIR_LETTERS = 6    # letters in the two shared words together
SETS, MIN_SETS = 30, 24
CALIBRATION, TEST = (0, 1), (2, 3)
FLIPS, RESAMPLES = 9999, 2000

GATE = {"works": 15, "original": 0.30, "elsewhere": 0.15, "ratio": 3.0, "ratio_each_split": 2.0}
MAIN = {"works": 40, "difference": 0.10, "p": 0.01}
CONTROL = {"works": 20, "difference": 0.30, "p": 0.001}
CONTROL_OFFSET = 8

ARMS = ("original", "next", "after_next")

# Works named in the notes that were read while designing this study.
SEEN = frozenset("""
BB00005 BB00019 BB00023 BB00029 BB00149 BB00181 BB00207 BB00227 BB00231 BB00381 BB00678
BH00145 BH00247 BH00273 BH00338 BH00361 BH00382 BH00435 BH00603 BH00843 BH01112 BH02831
BH03676 BH04088 BH07721 BH08342
""".split())

# ---------------------------------------------------------------- spelling

SAME = {
    "ي": "ی", "ى": "ی",                      # yeh, alif maqsura
    "ك": "ک",                                          # kaf
    "ة": "ه", "ە": "ه", "ہ": "ه",  # forms of heh
    "ھ": "ه", "ۃ": "ه",
    "ٱ": "ا",                                          # alif wasla
}
DROP = frozenset("ءـٴۥۦ")               # hamza, tatweel, small letters


@lru_cache(maxsize=None)
def norm(word):
    """Bare letters, used only for matching. Combining marks are not alphabetic, so they go."""
    kept = []
    for ch in unicodedata.normalize("NFKD", word):
        if ch.isalpha() and ch not in DROP:
            kept.append(SAME.get(ch, ch))
    return "".join(kept)


def low_hamza(word):
    """True if the written form shows a hamza under alif."""
    return "إ" in unicodedata.normalize("NFC", word)


def words(text):
    return frozenset(norm(w) for w in text.split())


def prefixed(items, letters):
    return frozenset(items) | frozenset(p + w for p in letters for w in items)


# ---------------------------------------------------------------- the six joins
# T is a list of normalized words, R the written words, g the marked word.
# An event is 1 (answer), -1 (mismatch) or 0 (nothing to say).

OPENER = prefixed(words("أن بأن"), "و")
NOT_REQUEST = words("تلك تحت")
LA = norm("لا")
TA = norm("ت")


def ask_event(T, R, g, i):
    if len(T[i]) < 3 or not T[i].startswith(TA) or T[i] in NOT_REQUEST:
        return 0
    j = i - 1
    if j > g and T[j] == LA:
        j -= 1
    return int(j > g and T[j] in OPENER and not low_hamza(R[j]))


FA_WORDS = frozenset(norm("ف") + w for w in words(
    "هو هي هم هما أن أنه أنها أنهم أنك أني أنا إنما قد لا لم لن ما من ليس ليست "
    "سوف كان كانت كل ذلك هذا هذه هؤلاء أولئك اعلم اعلموا اشهد إذا لما"))


def as_for_event(T, R, g, i):
    return int(T[i] in FA_WORDS)


REL_M = prefixed(words("الذي"), "وفبک")
REL_F = prefixed(words("التي"), "وفبک")
BACK_M = prefixed(words("به فيه منه له عنه عليه إليه"), "وف")
BACK_F = prefixed(words("بها فيها منها لها عنها عليها إليها"), "وف")


def relative_event(T, R, g, i):
    if T[i] in BACK_M:
        return 1 if T[g] in REL_M else -1
    if T[i] in BACK_F:
        return 1 if T[g] in REL_F else -1
    return 0


ALTHOUGH_ONE = prefixed(words("اگرچه هرچند"), "و")
CHE, CHAND = norm("چه"), norm("چند")
ALTHOUGH_TWO = frozenset(
    (first, second)
    for one, second in (("اگر", CHE), ("هر", CHAND))
    for first in prefixed(words(one), "و"))
YET = words("ولکن لکن ولیکن لیکن ولی اما")


def although_starts(T, R, i):
    return T[i] in ALTHOUGH_ONE or (i > 0 and (T[i - 1], T[i]) in ALTHOUGH_TWO)


def although_event(T, R, g, i):
    return int(T[i] in YET)


BUT = words("بلکه بل")


def not_but_event(T, R, g, i):
    return int(T[i] in BUT)


MI, NEMI = norm("می"), norm("نمی")
ENDINGS = tuple(norm(x) for x in ("د", "ند", "م", "یم", "ید"))
_present = frozenset(
    s + e for s in words("نمای فرمای کن ده ساز گیر یاب بین شنو گوی خوان رسان گذار شو گرد باش")
    for e in ENDINGS)
_past = frozenset(
    s + e for s in words("نمود فرمود کرد داد ساخت گرفت یافت دید شنید گفت داشت آورد خواند "
                         "رساند گذاشت شد گشت گردید بود آمد رفت")
    for e in ("",) + tuple(norm(x) for x in ("م", "یم", "ید", "ند")))
_subjunctive = prefixed(_present, (norm("ب"), norm("ن")))
_past = prefixed(_past, (norm("ن"), MI, NEMI))
SUBJUNCTIVE = _subjunctive - _past       # forms that could be either are ignored
OTHER_FINITE = (_past - _subjunctive) | frozenset(p + w for p in (MI, NEMI) for w in _present)


def must_event(T, R, g, i):
    if T[i] in SUBJUNCTIVE:
        return -1 if i - 1 > g and T[i - 1] in (MI, NEMI) else 1
    return -1 if T[i] in OTHER_FINITE else 0


def always(T, R, i):
    return True


Kind = namedtuple("Kind", "lang trigger starts event")
KINDS = {
    "ask": Kind("ar", prefixed(words("أسألك أسئلك نسألك نسئلك"), "وف"), always, ask_event),
    "as_for": Kind("ar", prefixed(words("أما"), "وف"),
                   lambda T, R, i: not low_hamza(R[i]), as_for_event),
    "relative": Kind("ar", REL_M | REL_F, always, relative_event),
    "although": Kind("fa", ALTHOUGH_ONE | {CHE, CHAND}, although_starts, although_event),
    "not_but": Kind("fa", words("نه"), always, not_but_event),
    "must": Kind("fa", words("باید نباید میباید"), always, must_event),
}

# The unrelated positive control: neighbouring words, no returns, none of the six joins.
SHORT_INFINITIVE_ENDS = frozenset(norm(x) for x in "دت")
IMPERFECT_STARTS = frozenset(norm(x) for x in "يتنا")
ARTICLE = norm("ال")
CONTROLS = {
    "persian_future": ("fa", words("خواهد خواهند خواهم خواهیم خواهید خواهی"),
                       lambda w: len(w) >= 2 and w[-1] in SHORT_INFINITIVE_ENDS),
    "arabic_lam": ("ar", prefixed(words("لم"), "وف"),
                   lambda w: len(w) >= 3 and w[0] in IMPERFECT_STARTS
                   and not w.startswith(ARTICLE)),
}


def opens(kind, T, R, i):
    return T[i] in kind.trigger and kind.starts(T, R, i)


def closes(kind, T, R, g, i):
    return opens(kind, T, R, i) or kind.event(T, R, g, i) != 0


def waiting(kind, T, R, end):
    """Is a word of this kind already waiting at position end?"""
    for g in range(end, max(-1, end - LOOKBACK - 1), -1):
        if opens(kind, T, R, g):
            return all(kind.event(T, R, g, i) == 0 for i in range(g + 1, end + 1))
    return False


# ---------------------------------------------------------------- reading the files

Para = namedtuple("Para", "no R T P")    # number, written, normalized, original word numbers


def make_para(number, fields):
    R, T, P = [], [], []
    for place, written in enumerate(fields, start=1):
        plain = norm(written)
        if plain:                        # marks standing alone are not words
            R.append(written)
            T.append(plain)
            P.append(place)
    return Para(number, R, T, P)


def works(path, wanted):
    """Yield (pin, paragraphs, written tokens, tokens without letters) for wanted pins."""
    finished = set()
    with open(path, encoding="utf-8-sig", newline="\n") as handle:
        rows = (line.rstrip("\r\n").split("\t") for line in handle if line.strip())
        for pin, group in groupby(rows, key=lambda row: row[0]):
            if pin in finished:
                raise SystemExit(f"forms.tsv: rows of {pin} are not together")
            finished.add(pin)
            if pin not in wanted:
                continue
            paras, written, last = [], 0, None
            for row in group:
                filled = sum(1 for w in row[2:] if w.strip())
                if not filled:
                    continue
                number = int(row[1])
                if last is not None and number <= last:
                    raise SystemExit(f"forms.tsv: paragraphs of {pin} are out of order")
                last = number
                written += filled
                paras.append(make_para(number, row[2:]))
            yield pin, paras, written, written - sum(len(x.T) for x in paras)


def read_records(path):
    rows = {}
    with open(path, encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = {"pin", "family", "panel", "lang", "split"} - set(reader.fieldnames or ())
        if missing:
            raise SystemExit(f"records.csv lacks columns: {sorted(missing)}")
        for row in reader:
            if row["pin"] in rows:
                raise SystemExit(f"records.csv repeats {row['pin']}")
            rows[row["pin"]] = (row["family"], row["panel"], row["lang"], int(row["split"]))
    return rows


def assign_roles(rows):
    roles, left_out = {}, Counter()
    for pin, (family, panel, lang, split) in rows.items():
        if pin != family:
            left_out["not a main record"] += 1
        elif pin in SEEN:
            left_out["named in the design notes"] += 1
        elif panel not in ("BH", "BB", "AB"):
            left_out["other panel"] += 1
        elif lang not in ("ar", "fa"):
            left_out["language not ar or fa"] += 1
        elif panel != "AB" and split in CALIBRATION:
            roles[pin] = "calibration"
        elif split in TEST:
            roles[pin] = "ab" if panel == "AB" else "test"
        else:
            left_out["split not used"] += 1
    return roles, left_out


def compare_lengths(path, rows, counted):
    """Compare word totals with records.tsv. Nothing else depends on that file."""
    tally = Counter()
    with open(path, encoding="utf-8-sig", newline="\n") as handle:
        for line in handle:
            part = line.split()
            if not part:
                continue
            try:
                count = int(part[4])
                total = int(part[5 + count])
            except (IndexError, ValueError):
                tally["unreadable lines"] += 1
                continue
            if len(part) != 6 + count + total:
                tally["lines whose ids do not match their total"] += 1
            if part[0] in counted:
                same = counted[part[0]] == total
                tally["same total as forms.tsv" if same else "different total"] += 1
                family, _, lang, split = rows[part[0]]
                if part[1:4] != [family, lang, str(split)]:
                    tally["labels differ from records.csv"] += 1
    return tally


# ---------------------------------------------------------------- the reading rule

def usable_pair(a, b):
    return len(a) >= 2 and len(b) >= 2 and len(a) + len(b) >= PAIR_LETTERS


def index_pairs(paras):
    places = defaultdict(list)
    for p, para in enumerate(paras):
        T = para.T
        for t in range(len(T) - 1):
            if usable_pair(T[t], T[t + 1]):
                places[T[t], T[t + 1]].append((p, t))
    return places


def returns(paras, places, p, e, limit, reject=None):
    """Later places with the pair that ends at word e of paragraph p, as (paragraph, end)."""
    T = paras[p].T
    spots = places[T[e - 1], T[e]]
    floor = (p, e + AFTER)
    found = []
    for k in range(bisect_right(spots, floor), len(spots)):
        q, t = spots[k]
        if (q, t) <= floor:
            continue
        U, end = paras[q].T, t + 1
        if end + AFTER >= len(U) or U[end + 1] == T[e + 1]:
            continue
        if reject is not None and reject(q, end):
            continue
        found.append((q, end))
        floor = (q, end + AFTER)
        if len(found) == limit:
            break
    return found


def find_cut(kind, paras, places, p, g):
    """Return ((last word before the cut, returns), reason)."""
    R, T = paras[p].R, paras[p].T
    if g + 2 + AFTER >= len(T):
        return None, "paragraph ends too soon"
    if closes(kind, T, R, g, g + 1):
        return None, "closed before a usable phrase"

    def busy(q, end):
        return waiting(kind, paras[q].T, paras[q].R, end)

    for e in range(g + 2, g + SPAN + 1):
        if e + AFTER >= len(T):
            return None, "paragraph ends too soon"
        if closes(kind, T, R, g, e):
            return None, "closed before a usable phrase"
        if not usable_pair(T[e - 1], T[e]):
            continue
        found = returns(paras, places, p, e, 3, busy)
        if len(found) < 2:
            continue
        (q1, end1), (q2, end2) = found[:2]
        if paras[q1].T[end1 + 1] == paras[q2].T[end2 + 1]:
            continue
        return (e, found), "cut found"
    return None, "no phrase with two usable returns"


def answer(kind, paras, p, g, e, q, end):
    """Which word after the cut answers the marked word (1 to AFTER), or 0."""
    head, tail = paras[p], paras[q]
    T = head.T[g:e + 1] + tail.T[end + 1:end + 1 + AFTER]
    R = head.R[g:e + 1] + tail.R[end + 1:end + 1 + AFTER]
    last = e - g
    for i in range(last + 1, len(T)):
        if opens(kind, T, R, i):
            return 0
        event = kind.event(T, R, 0, i)
        if event:
            return i - last if event > 0 else 0
    return 0


def carry_on(paras, places, p, last, jump):
    """Apply the rule again from the word after last. Originals stop at the same kind of place."""
    T = paras[p].T
    for e in range(last + 2, last + SPAN + 1):
        if e + AFTER >= len(T):
            return None
        if not usable_pair(T[e - 1], T[e]):
            continue
        found = returns(paras, places, p, e, 1)
        if found:
            q, end = found[0] if jump else (p, e)
            return last + 1, e, q, end
    return None


# ---------------------------------------------------------------- first pass

def rank(text):
    return hashlib.sha256(f"{SALT}|{text}".encode("utf-8")).hexdigest()


def digest(run):
    return hashlib.sha256(" ".join(run).encode("utf-8")).hexdigest()


def describe(name, kind, pin, record, role, paras, p, g, found):
    e, lands = found
    offsets = [answer(kind, paras, p, g, e, q, end) for q, end in [(p, e)] + lands]
    offsets += [None] * (4 - len(offsets))
    here = paras[p]
    where = [here.no, here.P[g], here.P[e]]
    runs = [digest(here.T[g:e + 1 + AFTER])]
    for q, end in lands[:2]:
        where += [paras[q].no, paras[q].P[end + 1]]
        runs.append(digest(paras[q].T[end - 1:end + 1 + AFTER]))
    return {
        "id": f"{pin}.{here.no}.{here.P[g]}.{name}", "family": pin, "panel": record[1],
        "lang": record[2], "split": record[3], "role": role, "kind": name,
        "p": p, "g": g, "e": e, "lands": lands[:2], "off": offsets,
        "where": where, "runs": runs,
    }


def first_pass(raw, rows, roles):
    cuts, funnel, counted, bare = [], Counter(), {}, 0
    probes = {name: defaultdict(list) for name in CONTROLS}
    for pin, paras, written, empty in works(raw / "forms.tsv", roles):
        counted[pin] = written
        bare += empty
        record, role = rows[pin], roles[pin]
        lang = record[2]
        if role == "test":
            for name, (its_lang, heads, good) in CONTROLS.items():
                if lang != its_lang:
                    continue
                for para in paras:
                    T = para.T
                    for i in range(len(T) - CONTROL_OFFSET):
                        if T[i] in heads:
                            probes[name][pin].append(
                                (int(good(T[i + 1])), int(good(T[i + CONTROL_OFFSET]))))
        places = None
        for name, kind in KINDS.items():
            if kind.lang != lang:
                continue
            for p, para in enumerate(paras):
                for g in range(len(para.T)):
                    if not opens(kind, para.T, para.R, g):
                        continue
                    if places is None:
                        places = index_pairs(paras)
                    found, reason = find_cut(kind, paras, places, p, g)
                    funnel[f"{role} | {name} | {reason}"] += 1
                    if found:
                        cuts.append(describe(name, kind, pin, record, role, paras, p, g, found))
    return cuts, funnel, probes, counted, bare


def drop_copies(cuts):
    """A tested run shared by several works stays with one. Calibration works come first."""
    order = {"calibration": 0, "test": 1, "ab": 2}
    owner, kept = {}, []
    for cut in sorted(cuts, key=lambda c: (order[c["role"]], rank(c["family"]), c["id"])):
        if any(owner.get(run, cut["family"]) != cut["family"] for run in cut["runs"]):
            continue
        for run in cut["runs"]:
            owner[run] = cut["family"]
        kept.append(cut)
    return kept


# ---------------------------------------------------------------- numbers

def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else None


def hit(cut, arm):
    return 1.0 if cut["off"][arm] else 0.0


def by_family(cuts, value):
    groups = defaultdict(list)
    for cut in cuts:
        groups[cut["family"]].append(value(cut))
    return {family: mean(values) for family, values in groups.items()}


def rates(cuts):
    original = mean(by_family(cuts, lambda c: hit(c, 0)).values())
    elsewhere = mean(by_family(cuts, lambda c: (hit(c, 1) + hit(c, 2)) / 2).values())
    return {
        "works": len({c["family"] for c in cuts}), "cuts": len(cuts),
        "original": original, "elsewhere": elsewhere,
        "ratio": original / elsewhere if elsewhere else None,
    }


def near_and_far(cuts):
    return {
        "cut 2-6 words on": rates([c for c in cuts if c["e"] - c["g"] <= 6]),
        "cut 7-12 words on": rates([c for c in cuts if c["e"] - c["g"] > 6]),
    }


def gate(cuts):
    table = {}
    for name in KINDS:
        mine = [c for c in cuts if c["kind"] == name]
        row = rates(mine)
        halves = {str(s): rates([c for c in mine if c["split"] == s]) for s in CALIBRATION}
        row["passed"] = bool(
            row["works"] >= GATE["works"]
            and row["original"] >= GATE["original"]
            and row["elsewhere"] <= GATE["elsewhere"]
            and row["original"] >= GATE["ratio"] * row["elsewhere"]
            and all(h["works"] and h["original"] > GATE["ratio_each_split"] * h["elsewhere"]
                    for h in halves.values()))
        row["by_split"] = halves
        row["by_distance"] = near_and_far(mine)
        table[name] = row
    return table


def paired(values, label):
    """Mean difference across works, sign changes of whole works, resampled interval."""
    values = list(values)
    n = len(values)
    if not n:
        return {"works": 0, "difference": None, "p": None, "interval": None, "detectable": None}
    rng = random.Random(f"{SALT}|{label}")
    observed = sum(values)
    moving = [v for v in values if v]
    reached = 0
    for _ in range(FLIPS):
        signs = rng.choices((-1, 1), k=len(moving))
        if sum(map(mul, moving, signs)) >= observed - 1e-9:
            reached += 1
    means = sorted(sum(rng.choices(values, k=n)) / n for _ in range(RESAMPLES))
    spread = sum(v * v for v in values) ** 0.5 / n
    return {
        "works": n, "difference": observed / n, "p": (1 + reached) / (FLIPS + 1),
        "interval": [means[int(0.025 * RESAMPLES)], means[int(0.975 * RESAMPLES) - 1]],
        "detectable": 3.17 * spread,     # one-sided 1%, 80% power, normal approximation
    }


def compare(cuts, label, first=1, second=2):
    cuts = [c for c in cuts if c["off"][first] is not None and c["off"][second] is not None]
    row = paired(by_family(cuts, lambda c: hit(c, first) - hit(c, second)).values(), label)
    row["cuts"] = len(cuts)
    row["first_rate"] = mean(by_family(cuts, lambda c: hit(c, first)).values())
    row["second_rate"] = mean(by_family(cuts, lambda c: hit(c, second)).values())
    return row


def positive_controls(probes):
    table = {}
    for name, groups in probes.items():
        row = paired([mean(a - b for a, b in pairs) for pairs in groups.values()], name)
        row["adjacent_rate"] = mean(mean(a for a, _ in x) for x in groups.values())
        row["later_rate"] = mean(mean(b for _, b in x) for x in groups.values())
        row["passed"] = bool(row["works"] >= CONTROL["works"]
                             and row["difference"] >= CONTROL["difference"]
                             and row["p"] <= CONTROL["p"])
        table[name] = row
    return table


def verdict(controls, passed, reserved, main_row):
    if not all(row["passed"] for row in controls.values()):
        return "no conclusion: an unrelated positive control was not detected"
    if not passed:
        return "not tested: no join passed the calibration rule"
    if main_row["works"] < MAIN["works"]:
        return "inconclusive: too few works"
    if (reserved["original"] < GATE["original"]
            or reserved["original"] < GATE["ratio_each_split"] * reserved["elsewhere"]):
        return "no conclusion: the joins did not stand out in the reserved originals"
    if main_row["difference"] >= MAIN["difference"] and main_row["p"] <= MAIN["p"]:
        return "next return favoured: compare the distance check before interpreting"
    return "next return not favoured"


# ---------------------------------------------------------------- cards

BOOKLET_HEAD = """\
Each card is a short run of Arabic or Persian words. Some are continuous prose and some are not.
A card may begin or end in the middle of a sentence.

The marks ⟦ ⟧ show a word that usually expects something later.
The mark ‖ shows one place to examine. Every card has both.

Write one line per card, with these fields separated by |

card | words after ‖ that complete the marked word, copied exactly, or none | \
does the join work: yes, unsure or no | literal translation of the whole card, showing where \
the sense breaks | any other connection across ‖ | quotation or formula you recognise, or none

An unfamiliar thought is not a fault, and familiar wording is not a merit.
Work alone. Do not look the words up in a text collection.
"""

CONTINUATION_HEAD = """\
Open this only after handing in your first answers.
Each passage follows directly from the card with the same number. ‖ again marks one place.

card | does the thought of the first card continue: yes, unsure or no | what it now says | \
does the join at ‖ work: yes, unsure or no
"""


def choose_sets(cuts, names):
    """One cut per work. Works where either return answers come first."""
    groups = defaultdict(list)
    for cut in cuts:
        if cut["kind"] in names and cut["off"][0]:
            groups[cut["family"]].append(cut)
    tiers = {True: defaultdict(list), False: defaultdict(list)}
    for group in groups.values():
        lively = [c for c in group if c["off"][1] or c["off"][2]]
        pick = min(lively or group, key=lambda c: rank(c["id"]))
        tiers[bool(lively)][pick["panel"], pick["kind"]].append(pick)
    chosen = []
    for tier in (True, False):
        cells = [sorted(tiers[tier][key], key=lambda c: rank(c["id"]), reverse=True)
                 for key in sorted(tiers[tier])]
        while len(chosen) < SETS and any(cells):
            for cell in cells:
                if cell and len(chosen) < SETS:
                    chosen.append(cell.pop())
    random.Random(f"{SALT}|sets").shuffle(chosen)
    return chosen


def card_text(paras, cut, q, end):
    here, g, e = paras[cut["p"]], cut["g"], cut["e"]
    first = g - 1 if here.T[g] in (CHE, CHAND) else g       # "although" can be two words
    parts = here.R[max(0, g - LEAD):first]
    parts = parts + ["⟦" + " ".join(here.R[first:g + 1]) + "⟧"]
    parts = parts + here.R[g + 1:e + 1] + ["‖"]
    return " ".join(parts + paras[q].R[end + 1:end + 1 + AFTER])


def build_cards(raw, chosen):
    home = {cut["family"]: (number, cut) for number, cut in enumerate(chosen)}
    cards = {}
    if not home:
        return cards
    for pin, paras, _, _ in works(raw / "forms.tsv", home):
        number, cut = home[pin]
        places = index_pairs(paras)
        spots = [(cut["p"], cut["e"])] + cut["lands"]
        for arm, (q, end) in zip(ARMS, spots):
            more, where = None, "-"
            step = carry_on(paras, places, q, end + AFTER, arm != "original")
            if step:
                start, stop, q2, end2 = step
                a, b = paras[q], paras[q2]
                more = " ".join(a.R[start:stop + 1] + ["‖"]
                                + b.R[end2 + 1:end2 + 1 + AFTER])
                where = (f"{a.no}:{a.P[start]}-{a.P[stop]} "
                         f"{b.no}:{b.P[end2 + 1]}-{b.P[end2 + AFTER]}")
            cards[number, arm] = (card_text(paras, cut, q, end), more, where)
    return cards


def write_text(path, text):
    path.parent.mkdir(exist_ok=True)
    with open(path, "x", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def write_table(path, header, rows):
    lines = ["\t".join(header)] + ["\t".join(str(x) for x in row) for row in rows]
    write_text(path, "\n".join(lines) + "\n")


def write_packet(out, chosen, cards):
    key = []
    for b in range(3):
        deck = [(k, ARMS[(k + b) % 3]) for k in range(len(chosen))]
        random.Random(f"{SALT}|booklet {b}").shuffle(deck)
        front, later = [BOOKLET_HEAD], [CONTINUATION_HEAD]
        for place, (k, arm) in enumerate(deck, start=1):
            number, cut = 100 * (b + 1) + place, chosen[k]
            text, more, where = cards[k, arm]
            front.append(f"Card {number}\n{text}\n")
            later.append(f"Card {number}\n{more or 'No continuation under the rule.'}\n")
            key.append((number, b + 1, k + 1, arm, cut["kind"], cut["panel"], cut["lang"],
                        cut["off"][ARMS.index(arm)], cut["id"], where))
        write_text(out / "readers" / f"booklet-{b + 1}.txt", "\n".join(front))
        write_text(out / "withheld" / f"continuation-{b + 1}.txt", "\n".join(later))
    write_table(out / "private" / "key.tsv",
                ("card", "booklet", "set", "arm", "join", "panel", "lang",
                 "formal_answer_word_after_cut", "cut", "continuation_words"), key)


def write_coordinates(out, cuts, chosen):
    used = {cut["id"]: number for number, cut in enumerate(chosen, start=1)}
    write_table(
        out / "private" / "coordinates.tsv",
        ("cut", "panel", "lang", "split", "role", "join", "paragraph", "marked_word",
         "last_word_before_cut", "next_paragraph", "next_first_word", "after_next_paragraph",
         "after_next_first_word", "original_answer", "next_answer", "after_next_answer",
         "third_answer", "set"),
        [[c["id"], c["panel"], c["lang"], c["split"], c["role"], c["kind"]] + c["where"]
         + ["-" if x is None else x for x in c["off"]] + [used.get(c["id"], "-")]
         for c in cuts])


# ---------------------------------------------------------------- checks on invented words

def self_check():
    def expect(label, got, wanted):
        if got != wanted:
            raise SystemExit(f"self-check failed: {label}: got {got!r}, wanted {wanted!r}")

    def first_event(name, text):
        para, kind = make_para(1, text.split()), KINDS[name]
        starts = [i for i in range(len(para.T)) if opens(kind, para.T, para.R, i)]
        expect(f"{name} has one marked word", len(starts), 1)
        for i in range(starts[0] + 1, len(para.T)):
            event = kind.event(para.T, para.R, starts[0], i)
            if event:
                return i, event
        return None

    expect("spelling", norm("أسألك"), norm("اسألک"))
    expect("ask", first_event("ask", "أسألك بالبحر أن تفتح الباب"), (3, 1))
    expect("ask, negative", first_event("ask", "أسألك أن لا تغلق"), (3, 1))
    expect("ask, other word", first_event("ask", "أسألك إن تفتح"), None)
    expect("as_for", first_event("as_for", "أما القمر فهو بعيد"), (2, 1))
    expect("relative agrees", first_event("relative", "التي جلست بها"), (2, 1))
    expect("relative differs", first_event("relative", "التي جلست به"), (2, -1))
    expect("although", first_event("although", "اگر چه باران آمد ولی رفتیم"), (4, 1))
    expect("not_but", first_event("not_but", "نه زرد بلکه سبز"), (2, 1))
    expect("must", first_event("must", "باید در را باز کند"), (4, 1))
    expect("must, past", first_event("must", "باید در را باز کرد"), (4, -1))

    stock = ["".join(t) for t in product("سشصضطظعغ", repeat=3)]

    def fill(n):
        return [stock.pop() for _ in range(n)]

    phrase = ["سفينة", "بعيدة"]
    paras = [
        make_para(1, ["أسألك"] + fill(2) + phrase + fill(20)),
        make_para(2, fill(1) + phrase + ["أن", "تفتح"] + fill(20)),
        make_para(3, phrase + fill(20)),
    ]
    kind, places = KINDS["ask"], index_pairs(paras)
    found, reason = find_cut(kind, paras, places, 0, 0)
    expect("cut", (found, reason), ((4, [(1, 2), (2, 1)]), "cut found"))
    expect("answers", [answer(kind, paras, 0, 0, 4, q, end) for q, end in
                       [(0, 4)] + found[1]], [0, 2, 0])


# ---------------------------------------------------------------- main

def rounded(value):
    if isinstance(value, float):
        return round(value, 4)
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [rounded(v) for v in value]
    return value


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -B test.py RAW OUT")
    raw, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if out == raw or raw in out.parents:
        raise SystemExit("OUT must be outside RAW")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise SystemExit("OUT must be new or empty")
    self_check()

    rows = read_records(raw / "records.csv")
    roles, left_out = assign_roles(rows)
    found, funnel, probes, counted, bare = first_pass(raw, rows, roles)
    lengths = compare_lengths(raw / "records.tsv", rows, counted)
    cuts = drop_copies(found)

    # Which joins are distinctive is settled on calibration works alone.
    table = gate([c for c in cuts if c["role"] == "calibration"])
    passed = [name for name in KINDS if table[name]["passed"]]

    test = [c for c in cuts if c["role"] == "test"]
    in_play = [c for c in test if c["kind"] in passed]
    verified = [c for c in in_play if c["off"][0]]
    others = [c for c in cuts if c["role"] == "ab" and c["kind"] in passed and c["off"][0]]
    controls = positive_controls(probes)
    reserved = rates(in_play)
    main_row = compare(verified, "main")

    # If nothing passes, the packet is descriptive and uses the two widest gaps.
    seen = [n for n in KINDS if table[n]["works"]]
    widest = sorted(seen, key=lambda n: table[n]["elsewhere"] - table[n]["original"])[:2]
    chosen = choose_sets(test, passed or widest)
    cards = build_cards(raw, chosen)

    out.mkdir(parents=True, exist_ok=True)
    write_packet(out, chosen, cards)
    write_coordinates(out, cuts, chosen)
    summary = {
        "verdict": verdict(controls, passed, reserved, main_row),
        "settings": {
            "salt": SALT, "lead": LEAD, "span": SPAN, "after": AFTER, "lookback": LOOKBACK,
            "pair_letters": PAIR_LETTERS, "calibration_splits": CALIBRATION,
            "test_splits": TEST, "gate": GATE, "main": MAIN, "positive_control": CONTROL,
        },
        "input": {
            "records": len(rows),
            "main_record_languages": Counter(r[2] for pin, r in rows.items() if pin == r[0]),
            "left_out": left_out,
            "roles": Counter(roles.values()),
            "wanted_works_missing_from_forms": len(set(roles) - set(counted)),
            "written_tokens_read": sum(counted.values()),
            "tokens_without_letters": bare,
            "comparison_with_records_tsv": lengths,
        },
        "funnel": dict(sorted(funnel.items())),
        "cuts_found": len(found),
        "cuts_after_removing_shared_runs": len(cuts),
        "joins_on_calibration_works": table,
        "joins_passed": passed,
        "unrelated_positive_controls": controls,
        "reserved_works": {
            "rates_of_passed_joins": reserved,
            "rates_by_join": {n: rates([c for c in test if c["kind"] == n]) for n in KINDS},
            "rates_by_distance": near_and_far(in_play),
            "main_next_minus_after_next": main_row,
            "distance_check_after_next_minus_third": compare(verified, "distance", 2, 3),
            "including_originals_without_an_answer": compare(in_play, "all"),
            "by_panel": {x: compare([c for c in verified if c["panel"] == x], x)
                         for x in ("BH", "BB")},
            "by_join": {n: compare([c for c in verified if c["kind"] == n], n) for n in passed},
        },
        "abdul_baha_separately": compare(others, "ab"),
        "packet": {
            "status": "confirmatory" if passed and len(chosen) >= MIN_SETS else "descriptive",
            "sets": len(chosen),
            "sets_with_a_formal_answer_in_either_return":
                sum(1 for c in chosen if c["off"][1] or c["off"][2]),
            "joins": Counter(c["kind"] for c in chosen),
            "panels": Counter(c["panel"] for c in chosen),
            "cards": 3 * len(chosen),
            "cards_with_a_continuation":
                {arm: sum(1 for (_, a), card in cards.items() if a == arm and card[1])
                 for arm in ARMS},
        },
    }
    write_text(out / "summary.json",
               json.dumps(rounded(summary), ensure_ascii=False, indent=2) + "\n")
    print(summary["verdict"])
    print(f"{len(chosen)} sets, {3 * len(chosen)} cards, packet {summary['packet']['status']}")


if __name__ == "__main__":
    main()
