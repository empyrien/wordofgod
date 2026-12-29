#!/usr/bin/env python3
"""Independent check of the all-orders test. The reasons are in review.md.

    python3 -B verify.py RAW OUT

Reads RAW/sets.tsv with the original records, finds the words again from the
listed positions, recomputes every support strength and the primary comparison,
and checks a sample of strengths by a second method. It then asks a question the
audit leaves open: when the support test must choose one order of the same four
pieces, does it choose the written one more often than chance and more often than
in the exchanged sets?

Written before any result was seen. Does not import audit.py. Output contains
positions and counts, no words. Python 3.9 standard library only.
"""
import csv
import hashlib
import json
import math
import sys
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

AUDIT_SALT = "joincontrol/orders/v1"      # needed to repeat the audit's draw
SALT = "independentorder/verify/v1"       # tie breaks and the sample made here
REFERENCE = ("0", "2", "4")
TEST = ("1", "3")
PANELS = ("BH", "BB", "AB")
MAIN_PANELS = ("BH", "BB")
LANGS = ("ar", "fa")
ARMS = ("written", "exchanged")
RUN = 24                 # words in a passage: six pieces of four
SUPPORT = 3              # crossing phrase of at least three words
MIN_FAMILIES = 2         # reference families needed for support
COMMON = 3               # a piece in more families than this was excluded
CAP = COMMON + 1         # families remembered for each phrase
MIN_BLOCKS = 20
SAMPLE = 25              # joins checked directly for each arm and strength
WIDE = 2.093             # t value for 19 degrees of freedom, the widest case at 20 blocks
GAP = -1                 # placed between paragraphs in the direct check
CHANCE = 1 / 24

ORDERS = list(permutations(range(4)))
GENUINE = (0, 1, 2, 3)
REVERSE = (3, 2, 1, 0)
JOINS = {o: tuple(zip(o, o[1:])) for o in ORDERS}
TRUE_JOINS = set(JOINS[GENUINE])
DISJOINT = [o for o in ORDERS if not TRUE_JOINS & set(JOINS[o])]
PAIRS = [(a, b) for a in range(4) for b in range(4) if a != b]
COLUMNS = PAIRS + [(3, 4), (4, 5)]
HEADER = (["block", "arm", "set"] + ["piece%d" % (s + 1) for s in range(6)]
          + ["join%d%d" % (a + 1, b + 1) for a, b in COLUMNS]
          + ["supported_orders", "fixed_top_share"])

# The first score decides. The second is the one behind the audit's top share.
SCORES = {"supported_joins": lambda s: int(s >= SUPPORT),
          "strength_sum": lambda s: s}
DECIDING = "supported_joins"

PROBLEMS = (
    "pin_listed_twice", "family_in_two_splits", "rows_repeated_or_extra",
    "block_incomplete", "written_not_consecutive", "exchange_not_as_described",
    "label_differs", "unknown_word_in_piece", "work_in_two_sets",
    "identical_pieces_in_a_set", "piece_text_used_twice",
    "draw_or_block_differs", "strength_differs", "supported_orders_differ",
    "top_share_differs", "sample_strength_differs")


def stop(message):
    raise SystemExit("verify.py: " + message)


def digest(salt, text):
    return int.from_bytes(
        hashlib.sha256((salt + "|" + text).encode("utf-8")).digest(), "big")


def file_sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


def name_of(order):
    return "".join(str(s + 1) for s in order)


def mean(values):
    return sum(values) / len(values) if values else None


def short(x):
    return None if x is None else round(x, 9)


# ------------------------------------------------------------------ input

def read_records(raw, counts):
    with (raw / "records.csv").open(encoding="utf-8", newline="") as f:
        table = {r["pin"]: r for r in csv.DictReader(f)}
    records = []
    with (raw / "records.tsv").open(encoding="utf-8") as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            counts["records_read"] += 1
            try:
                pin, family, lang, split = t[:4]
                n = int(t[4])
                ends = [int(x) for x in t[5:5 + n]]
                total = int(t[5 + n])
                ids = array("i", [int(x) for x in t[6 + n:]])
            except (ValueError, IndexError):
                counts["records_malformed"] += 1
                continue
            if (len(ends) != n or len(ids) != total
                    or (ends[-1] if ends else 0) != total
                    or any(b < a for a, b in zip(ends, ends[1:]))):
                counts["records_malformed"] += 1
                continue
            row = table.get(pin)
            if row is None:
                counts["records_not_in_csv"] += 1
            elif (row["family"], row["lang"], row["split"]) != (family, lang, split):
                counts["records_files_disagree"] += 1
                continue
            records.append({"pin": pin, "family": family, "lang": lang,
                            "split": split, "panel": row["panel"] if row else "?",
                            "ends": ends, "ids": ids})
    return records


def read_known(path):
    known = set()
    with path.open(encoding="utf-8") as f:
        for line in f:
            first = line.split("\t", 1)[0].strip()
            if first:
                known.add(int(first))
    return known


def read_sets(path, by_pin, known, problems):
    """Rows of sets.tsv, with words taken from the records at the listed places."""
    rows = []
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames != HEADER:
            stop("sets.tsv does not have the expected columns")
        for line in reader:
            split, lang, panel = line["block"].split("-")[:3]
            places, pieces, lengths, inside = [], [], {}, True
            for s in range(6):
                pin, paragraph, word = line["piece%d" % (s + 1)].rsplit(".", 2)
                paragraph, word = int(paragraph), int(word)
                rec = by_pin.get(pin)
                if rec is None or not 1 <= paragraph <= len(rec["ends"]):
                    stop("no such paragraph: %s.%d" % (pin, paragraph))
                begin = rec["ends"][paragraph - 2] if paragraph > 1 else 0
                end = rec["ends"][paragraph - 1]
                at = begin + word - 1
                if word < 1 or at + 4 > end:
                    stop("piece leaves its paragraph: %s.%d.%d"
                         % (pin, paragraph, word))
                words = tuple(rec["ids"][at:at + 4])
                places.append((pin, paragraph, word))
                pieces.append(words)
                lengths[(pin, paragraph)] = end - begin
                if s < 4:
                    start = at - 4 * s      # first word of the source passage
                    inside = inside and start > begin and start + RUN < end
                problems["unknown_word_in_piece"] += any(w not in known for w in words)
                problems["label_differs"] += (
                    rec["pin"] != rec["family"]
                    or (rec["split"], rec["lang"], rec["panel"]) != (split, lang, panel))
            rows.append({
                "block": line["block"], "arm": line["arm"], "number": int(line["set"]),
                "split": split, "lang": lang, "panel": panel,
                "places": places, "pieces": pieces, "lengths": lengths,
                "inside": inside,
                "listed": {j: int(line["join%d%d" % (j[0] + 1, j[1] + 1)])
                           for j in COLUMNS},
                "listed_orders": int(line["supported_orders"]),
                "listed_share": line["fixed_top_share"]})
    if not rows:
        stop("sets.tsv has no rows")
    return rows


def check_layout(rows, problems):
    """Are both arms the same pieces in the same slots, as design.md says?"""
    table = {(r["block"], r["arm"], r["number"]): r["places"] for r in rows}
    blocks = sorted({r["block"] for r in rows})
    problems["rows_repeated_or_extra"] = max(0, len(rows) - 12 * len(blocks)) \
        + len(rows) - len(table)
    for b in blocks:
        if any((b, arm, j) not in table for arm in ARMS for j in range(1, 7)):
            problems["block_incomplete"] += 1
            continue
        for j in range(6):
            pin, paragraph, word = table[(b, "written", j + 1)][0]
            problems["written_not_consecutive"] += (
                table[(b, "written", j + 1)]
                != [(pin, paragraph, word + 4 * s) for s in range(6)])
            problems["exchange_not_as_described"] += (
                table[(b, "exchanged", j + 1)]
                != [table[(b, "written", (j + s) % 6 + 1)][s] for s in range(6)])
    written = [r for r in rows if r["arm"] == "written"]
    works = Counter(r["places"][0][0] for r in written)
    texts = Counter(x for r in written for x in r["pieces"])
    problems["work_in_two_sets"] = sum(c > 1 for c in works.values())
    problems["piece_text_used_twice"] = sum(c > 1 for c in texts.values())
    problems["identical_pieces_in_a_set"] = sum(
        len(set(r["pieces"])) < 6 for r in rows)


def check_forms(path, rows):
    """Do the written forms have as many words in each sampled paragraph?"""
    if not path.is_file():
        return None
    wanted = {}
    for r in rows:
        wanted.update(r["lengths"])
    agree = differ = 0
    with path.open(encoding="utf-8") as f:
        for line in f:
            t = line.rstrip("\r\n").split("\t", 2)
            if len(t) < 3 or not t[1].strip().isdigit():
                continue
            size = wanted.get((t[0], int(t[1])))
            if size is None:
                continue
            if sum(bool(w.strip()) for w in t[2].split("\t")) == size:
                agree += 1
            else:
                differ += 1
    return {"paragraphs_sampled": len(wanted), "same_word_count": agree,
            "different_word_count": differ,
            "not_found": len(wanted) - agree - differ}


# ------------------------------------------------------- phrases and strengths

def crossings(left, right, n):
    """Every run of n words that uses the end of left and the start of right."""
    return [left[-i:] + right[:n - i]
            for i in range(max(1, n - 4), min(4, n - 1) + 1)]


def centre(left, right):
    return left[-3:] + right[:3]


def scan(reference, wanted):
    """Reference families (at most CAP) containing each wanted run of words."""
    sizes = sorted({len(g) for g in wanted})
    found = {}
    for rec in reference:
        begin = 0
        for end in rec["ends"]:
            words = tuple(rec["ids"][begin:end])
            begin = end
            for n in sizes:
                for s in range(len(words) - n + 1):
                    g = words[s:s + n]
                    if g in wanted:
                        families = found.setdefault(g, set())
                        if len(families) < CAP:
                            families.add(rec["family"])
    return found


def strength(left, right, count):
    """Longest crossing phrase, 2 to 4 words, in enough families. 0 if none."""
    best = 0
    for n in (2, 3, 4):
        if any(count(g) >= MIN_FAMILIES for g in crossings(left, right, n)):
            best = n
    return best


def check_sample(rows, reference, problems):
    """Look up a stratified sample of joins word by word in the reference."""
    groups = defaultdict(list)
    for r in rows:
        for j in COLUMNS:
            key = digest(SALT, "sample|%s|%s|%d|%d%d"
                         % ((r["block"], r["arm"], r["number"]) + j))
            groups[(r["arm"], r["listed"][j])].append((key, r, j))
    chosen = []
    for g in sorted(groups):
        chosen.extend(sorted(groups[g], key=lambda t: t[0])[:SAMPLE])

    flat, starts, families = array("i"), [], []
    for rec in reference:
        starts.append(len(flat))
        families.append(rec["family"])
        begin = 0
        for end in rec["ends"]:
            flat.extend(rec["ids"][begin:end])
            flat.append(GAP)
            begin = end
    places = {w: array("i") for _, r, j in chosen for s in j for w in r["pieces"][s]}
    for at, w in enumerate(flat):
        if w in places:
            places[w].append(at)

    def count(phrase):
        k = min(range(len(phrase)), key=lambda i: len(places[phrase[i]]))
        seen = set()
        for at in places[phrase[k]]:
            s = at - k
            if s >= 0 and tuple(flat[s:s + len(phrase)]) == phrase:
                seen.add(families[bisect_right(starts, s) - 1])
        return len(seen)

    out = {}
    for _, r, j in chosen:
        cell = out.setdefault("%s, listed strength %d" % (r["arm"], r["listed"][j]),
                              {"checked": 0, "agree": 0})
        same = strength(r["pieces"][j[0]], r["pieces"][j[1]], count) == r["listed"][j]
        cell["checked"] += 1
        cell["agree"] += same
        problems["sample_strength_differs"] += not same
    return out


# ------------------------------------------------------- choosing one order

def choose(strengths, value, label):
    """Score all 24 orders. Ties share the credit, and a digest also picks one."""
    totals = [sum(value(strengths[j]) for j in JOINS[o]) for o in ORDERS]
    top = max(totals)
    best = [o for o, t in zip(ORDERS, totals) if t == top]
    return {
        "top": top, "best": best, "ties": len(best),
        "share": 1 / len(best) if GENUINE in best else 0.0,
        "pick": min(best, key=lambda o: digest(
            SALT, "tie|%s|%s" % (label, name_of(o)))),
        "joins": mean([len(TRUE_JOINS & set(JOINS[o])) for o in best])}


def measure(rows, found, problems):
    def count(phrase):
        return len(found.get(phrase, ()))

    for r in rows:
        x = r["pieces"]
        r["strength"] = {(a, b): strength(x[a], x[b], count) for a, b in COLUMNS}
        problems["strength_differs"] += sum(
            r["strength"][j] != r["listed"][j] for j in COLUMNS)
        r["supported"] = [o for o in ORDERS
                          if all(r["strength"][j] >= SUPPORT for j in JOINS[o])]
        problems["supported_orders_differ"] += len(r["supported"]) != r["listed_orders"]
        label = "%s|%s|%d" % (r["block"], r["arm"], r["number"])
        r["choice"] = {name: choose(r["strength"], value, label)
                       for name, value in SCORES.items()}
        problems["top_share_differs"] += (
            "%.6f" % r["choice"]["strength_sum"]["share"] != r["listed_share"])
        r["five"] = any(g in found for a, b in PAIRS
                        for g in crossings(x[a], x[b], 5))


# ------------------------------------------------------------- statistics

def exact_p(tail, total):
    """A ratio of whole numbers, never rounded to zero."""
    p = tail / total
    return {"p": "%.6g" % p if p > 0 else "below 1e-300",
            "log10_p": round(math.log10(tail) - math.log10(total), 3)}


def interval(values, width):
    n = len(values)
    out = {"units": n, "mean": short(mean(values)), "low": None, "high": None}
    if n > 1:
        m = mean(values)
        half = width * math.sqrt(sum((v - m) ** 2 for v in values) / (n - 1) / n)
        out["low"], out["high"] = short(m - half), short(m + half)
    return out


def sign_test(numbers):
    up = sum(v > 0 for v in numbers)
    down = sum(v < 0 for v in numbers)
    out = {"up": up, "down": down, "tied": len(numbers) - up - down, "sign_test": None}
    m = up + down
    if m:
        tail = 2 * sum(math.comb(m, i) for i in range(min(up, down) + 1))
        out["sign_test"] = exact_p(min(tail, 2 ** m), 2 ** m)
    return out


def sign_flip(numbers):
    """Exact two-sided test of a sum of whole numbers, each sign equally likely."""
    steps = [abs(v) for v in numbers if v]
    if not steps:
        return None
    ways = {0: 1}
    for v in steps:
        new = defaultdict(int)
        for total, w in ways.items():
            new[total + v] += w
            new[total - v] += w
        ways = new
    seen = abs(sum(numbers))
    tail = sum(w for total, w in ways.items() if abs(total) >= seen)
    return exact_p(tail, 2 ** len(steps))


def at_least(hits, n):
    """Exact chance of this many hits or more, each with probability 1/24."""
    if not n:
        return None
    term = math.comb(n, hits) * 23 ** (n - hits)
    tail = 0
    for k in range(hits, n + 1):
        tail += term
        term = term * (n - k) // ((k + 1) * 23)
    return exact_p(tail, 24 ** n)


def block_totals(rows, written, exchanged):
    totals = defaultdict(int)
    for r in rows:
        totals[r["block"]] += written(r) if r["arm"] == "written" else -exchanged(r)
    return [totals[b] for b in sorted(totals)]


# ---------------------------------------------------------------- reports

def primary(rows):
    """The audit's comparisons, computed again, and two it does not decide on."""
    def fixed(r):
        return int(GENUINE in r["supported"])

    def some(r):
        return int(bool(r["supported"]))

    def own(r):
        return 11 * fixed(r) - sum(o in r["supported"] for o in DISJOINT)

    def report(numbers, scale):
        out = interval([v / scale for v in numbers], 1.96)
        out.update(sign_test(numbers))
        return out

    out = {}
    for arm in ARMS:
        here = [r for r in rows if r["arm"] == arm]
        out[arm] = {"sets": len(here),
                    "fixed_order_supported": sum(fixed(r) for r in here),
                    "some_order_supported": sum(some(r) for r in here)}
    first = block_totals(rows, fixed, fixed)
    out["written_minus_exchanged_fixed_order"] = report(first, 6)
    out["written_minus_exchanged_fixed_order"]["sign_flip"] = sign_flip(first)
    out["written_minus_exchanged_best_of_24"] = report(
        block_totals(rows, fixed, some), 6)
    out["written_minus_its_11_disjoint_orders"] = report(
        block_totals(rows, own, lambda r: 0), 66)
    out["not_in_audit"] = {
        "best_of_24_in_both_arms": report(block_totals(rows, some, some), 6),
        "disjoint_order_gap_written_minus_exchanged": report(
            block_totals(rows, own, own), 66)}
    return out


def forced(rows, name):
    """One order must be chosen. How much of the choice goes to the written one?"""
    out = {}
    for arm in ARMS:
        c = [r["choice"][name] for r in rows if r["arm"] == arm]
        single = [x for x in c if x["ties"] == 1]
        right = sum(x["pick"] == GENUINE for x in single)
        picked = sum(x["pick"] == GENUINE for x in c)
        by_top = {}
        for top in sorted({x["top"] for x in c}):
            shares = [x["share"] for x in c if x["top"] == top]
            by_top[str(top)] = {"sets": len(shares),
                                "genuine_share": short(mean(shares))}
        out[arm] = {
            "sets": len(c),
            "genuine_share": short(mean([x["share"] for x in c])),
            "one_best_order": len(single),
            "one_best_order_is_genuine": right,
            "one_best_order_exact": at_least(right, len(single)),
            "tied_including_genuine": sum(x["ties"] > 1 and x["share"] > 0 for x in c),
            "tied_without_genuine": sum(x["ties"] > 1 and x["share"] == 0 for x in c),
            "all_24_tied": sum(x["ties"] == 24 for x in c),
            "digest_pick_is_genuine": picked,
            "digest_pick_exact": at_least(picked, len(c)),
            "genuine_joins_in_choice": short(mean([x["joins"] for x in c])),
            "by_best_score": by_top}
    cells = defaultdict(lambda: {arm: [] for arm in ARMS})
    for r in rows:
        cells[r["block"]][r["arm"]].append(r["choice"][name]["share"])
    cells = [cells[b] for b in sorted(cells)]
    for arm in ARMS:
        out[arm + "_minus_chance"] = interval(
            [mean(c[arm]) - CHANCE for c in cells if c[arm]], WIDE)
    out["written_minus_exchanged"] = interval(
        [mean(c["written"]) - mean(c["exchanged"]) for c in cells
         if c["written"] and c["exchanged"]], WIDE)
    return out


def pick_test(rows):
    """Exact block test of the literal single choices in the two arms."""
    def hit(r):
        return int(r["choice"][DECIDING]["pick"] == GENUINE)

    numbers = block_totals(rows, hit, hit)
    out = interval([v / 6 for v in numbers], WIDE)
    out.update(sign_test(numbers))
    out["sign_flip"] = sign_flip(numbers)
    return out


def slots(rows):
    """Does position within the source passage favor an order by itself?"""
    out = {}
    for arm in ARMS:
        here = [r for r in rows if r["arm"] == arm]
        n = len(here)
        if not n:
            out[arm] = None
            continue
        hits = {j: sum(r["strength"][j] >= SUPPORT for r in here) for j in PAIRS}
        sums = {o: sum(hits[j] for j in JOINS[o]) for o in ORDERS}
        above = sum(s > sums[GENUINE] for s in sums.values())
        level = sum(s == sums[GENUINE] for s in sums.values())
        shares = Counter()
        for r in here:
            c = r["choice"][DECIDING]
            for o in c["best"]:
                shares[o] += 1 / c["ties"]
        out[arm] = {
            "support_rate_by_join": {"%d%d" % (a + 1, b + 1): short(hits[(a, b)] / n)
                                     for a, b in PAIRS},
            "rank_of_genuine_order_from_these_rates": 1 + above + (level - 1) / 2,
            "choice_share_by_order": {name_of(o): short(shares[o] / n) for o in ORDERS}}
    return out


def direction(rows):
    """Written order against its exact reverse, by number of supported joins."""
    def gap(r):
        s = r["strength"]
        return (sum(s[j] >= SUPPORT for j in JOINS[GENUINE])
                - sum(s[j] >= SUPPORT for j in JOINS[REVERSE]))

    return {arm: sign_test([gap(r) for r in rows if r["arm"] == arm]) for arm in ARMS}


def phrase_reuse(rows, found):
    """How many different phrases lie behind the supported written joins?"""
    uses, joins = Counter(), 0
    for r in rows:
        if r["arm"] != "written":
            continue
        for a, b in JOINS[GENUINE]:
            hits = {g for g in crossings(r["pieces"][a], r["pieces"][b], SUPPORT)
                    if len(found.get(g, ())) >= MIN_FAMILIES}
            joins += bool(hits)
            uses.update(hits)
    return {"supported_joins": joins, "different_phrases": len(uses),
            "most_joins_for_one_phrase": max(uses.values(), default=0)}


def shared_runs(rows, size):
    """Sampled works whose passages share a run of this many words."""
    holders = defaultdict(set)
    for r in rows:
        if r["arm"] == "written":
            words = tuple(w for x in r["pieces"] for w in x)
            for s in range(len(words) - size + 1):
                holders[words[s:s + size]].add(r["places"][0][0])
    return {pin for pins in holders.values() if len(pins) > 1 for pin in pins}


# ------------------------------------------------- repeating the draw

def draw(rec, known):
    """The audit's one 24-word passage for a work, or None."""
    bad = [0]
    for w in rec["ids"]:
        bad.append(bad[-1] + (w not in known))
    starts, begin = [], 0
    for paragraph, end in enumerate(rec["ends"], 1):
        for s in range(begin, end - RUN + 1):
            if bad[s + RUN] == bad[s]:
                starts.append((paragraph, s - begin + 1, s))
        begin = end
    if not starts:
        return None
    paragraph, word, s = starts[digest(AUDIT_SALT, "passage|" + rec["pin"]) % len(starts)]
    words = tuple(rec["ids"][s:s + RUN])
    return {"pin": rec["pin"], "split": rec["split"], "lang": rec["lang"],
            "panel": rec["panel"], "place": (rec["pin"], paragraph, word),
            "pieces": [words[i:i + 4] for i in range(0, RUN, 4)]}


def classify(passages, found):
    """Repeat the audit's exclusions, in its order."""
    used, status = set(), {}
    for p in sorted(passages, key=lambda q: (digest(AUDIT_SALT, "keep|" + q["pin"]),
                                             q["pin"])):
        x = p["pieces"]
        if len(set(x)) < 6:
            why = "repeated_piece"
        elif any(len(found.get(g, ())) > COMMON for g in x):
            why = "common_piece"
        elif any(centre(a, b) in found for a, b in zip(x, x[1:])):
            why = "copied_join"
        elif any(g in used for g in x):
            why = "shared_piece"
        else:
            why = "left_over"          # changed below if placed in a block
            used.update(x)
        status[p["pin"]] = why
    return status


def check_draw(passages, status, rows, problems):
    strata = defaultdict(list)
    for p in passages:
        if status[p["pin"]] == "left_over":
            strata[(p["split"], p["lang"], p["panel"])].append(p)
    expected = {}
    for key, group in strata.items():
        group.sort(key=lambda q: (digest(AUDIT_SALT, "block|" + q["pin"]), q["pin"]))
        for i in range(len(group) // 6 * 6):
            block = "%s-%s-%s-%03d" % (key + (i // 6 + 1,))
            expected[(block, i % 6 + 1)] = group[i]["place"]
            status[group[i]["pin"]] = "in_sets"
    listed = {(r["block"], r["number"]): r["places"][0]
              for r in rows if r["arm"] == "written"}
    problems["draw_or_block_differs"] = sum(
        expected.get(k) != listed.get(k) for k in set(expected) | set(listed))


def retention(works, passages, status, found):
    table = defaultdict(Counter)
    for rec in works:
        table["%s %s %s" % (rec["split"], rec["panel"], rec["lang"])]["works"] += 1
    for p in passages:
        cell = table["%s %s %s" % (p["split"], p["panel"], p["lang"])]
        cell["with_a_passage"] += 1
        cell[status[p["pin"]]] += 1
    out = {"counts": {k: dict(sorted(v.items())) for k, v in sorted(table.items())},
           "forced_choice_before_exclusions": {}}

    def count(phrase):
        return len(found.get(phrase, ()))

    for split in TEST:
        shares, identical = defaultdict(list), 0
        for p in passages:
            if p["split"] != split or p["panel"] not in MAIN_PANELS:
                continue
            x = p["pieces"]
            if len(set(x[:4])) < 4:
                identical += 1         # two of the 24 orders would be the same text
                continue
            s = {(a, b): strength(x[a], x[b], count) for a, b in PAIRS}
            share = choose(s, SCORES[DECIDING], "drawn|" + p["pin"])["share"]
            shares[status[p["pin"]]].append(share)
            shares["all_drawn"].append(share)
        out["forced_choice_before_exclusions"][split] = {
            "openings_with_identical_pieces_set_aside": identical,
            "genuine_share": {k: {"passages": len(v), "share": short(mean(v))}
                              for k, v in sorted(shares.items())},
            "all_drawn_minus_chance": interval(
                [v - CHANCE for v in shares["all_drawn"]], WIDE)}
    return out


# ------------------------------------------------------------------ main

def both_splits(cells):
    """True if every interval is above zero. None if any has too few blocks."""
    if any(c["units"] < MIN_BLOCKS for c in cells):
        return None
    return all(c["low"] > 0 for c in cells)


def main(argv):
    if len(argv) != 3:
        stop("usage: python3 -B verify.py RAW OUT")
    raw, out = Path(argv[1]), Path(argv[2])
    names = ("records.csv", "records.tsv", "forms-index.tsv", "sets.tsv")
    for name in names:
        if not (raw / name).is_file():
            stop("missing input %s" % (raw / name))
    for name in ("verify.json", "choices.tsv"):
        if (out / name).exists():
            stop("will not replace %s" % (out / name))
    if len(ORDERS) != 24 or len(DISJOINT) != 11:
        stop("unexpected number of orders")
    out.mkdir(parents=True, exist_ok=True)

    counts = Counter()
    problems = Counter({name: 0 for name in PROBLEMS})
    records = read_records(raw, counts)
    by_pin = {r["pin"]: r for r in records}
    problems["pin_listed_twice"] = len(records) - len(by_pin)
    splits = defaultdict(set)
    for r in records:
        splits[r["family"]].add(r["split"])
    problems["family_in_two_splits"] = sum(len(s) > 1 for s in splits.values())
    known = read_known(raw / "forms-index.tsv")
    if GAP in known:
        stop("the paragraph marker is also a word ID")
    reference = [r for r in records if r["split"] in REFERENCE]
    works = [r for r in records if r["split"] in TEST and r["pin"] == r["family"]
             and r["lang"] in LANGS and r["panel"] in PANELS]
    counts["reference_records"] = len(reference)
    counts["reference_families"] = len({r["family"] for r in reference})
    counts["reference_words"] = sum(len(r["ids"]) for r in reference)

    rows = read_sets(raw / "sets.tsv", by_pin, known, problems)
    check_layout(rows, problems)
    passages = [p for p in (draw(r, known) for r in works) if p]

    wanted = set()
    for r in rows:
        x = r["pieces"]
        for a, b in COLUMNS:
            for n in (2, 3, 4):
                wanted.update(crossings(x[a], x[b], n))
        for a, b in PAIRS:
            wanted.update(crossings(x[a], x[b], 5))
    for p in passages:
        x = p["pieces"]
        wanted.update(x)
        wanted.update(centre(a, b) for a, b in zip(x, x[1:]))
        for a, b in PAIRS:
            for n in (2, 3, 4):
                wanted.update(crossings(x[a], x[b], n))
    found = scan(reference, wanted)

    measure(rows, found, problems)
    status = classify(passages, found)
    check_draw(passages, status, rows, problems)
    sample = check_sample(rows, reference, problems)

    linked = shared_runs(rows, 6)
    linked_blocks = {r["block"] for r in rows if r["places"][0][0] in linked
                     and r["arm"] == "written"}
    subsets = {
        "no_five_word_reference_run_at_any_join": lambda r: not r["five"],
        "source_passages_inside_paragraphs": lambda r: r["inside"],
        "blocks_without_shared_six_word_runs":
            lambda r: r["block"] not in linked_blocks,
        "not_all_24_tied": lambda r: r["choice"][DECIDING]["ties"] < 24}

    report = {}
    for split in TEST:
        here = [r for r in rows if r["split"] == split and r["panel"] in MAIN_PANELS]
        report[split] = {
            "primary": primary(here),
            "forced_choice": forced(here, DECIDING),
            "forced_choice_digest_picks": pick_test(here),
            "forced_choice_by_strength_sum": forced(here, "strength_sum"),
            "forced_choice_subsets": {
                name: forced([r for r in here if keep(r)], DECIDING)
                for name, keep in subsets.items()},
            "slots": slots(here),
            "written_order_against_reverse": direction(here),
            "phrases_behind_written_support": phrase_reuse(here, found),
            "by_author_and_language": {
                "%s %s" % (panel, lang): forced(
                    [r for r in rows if (r["split"], r["panel"], r["lang"])
                     == (split, panel, lang)], DECIDING)
                for panel in PANELS for lang in LANGS}}

    choice = [report[s]["forced_choice"] for s in TEST]
    result = {
        "note": "Phrase support only. No reading or grammatical judgment. See review.md.",
        "settings": {
            "salt": SALT, "audit_salt": AUDIT_SALT, "support_words": SUPPORT,
            "min_families": MIN_FAMILIES, "min_blocks": MIN_BLOCKS,
            "sample_per_arm_and_strength": SAMPLE, "interval_multiplier": WIDE,
            "deciding_score": DECIDING, "chance_share": short(CHANCE),
            "chance_genuine_joins_in_choice": 0.75},
        "inputs_sha256": {name: file_sha256(raw / name) for name in names},
        "problems": dict(problems),
        "sets_file_agrees_with_records": not any(problems.values()),
        "sampled_strengths": sample,
        "written_form_word_counts": check_forms(raw / "forms.tsv", rows),
        "counts": dict(sorted(counts.items())),
        "primary_written_above_exchanged_in_both_splits": both_splits(
            [report[s]["primary"]["written_minus_exchanged_fixed_order"] for s in TEST]),
        "secondary_written_above_best_of_24_in_both_splits": both_splits(
            [report[s]["primary"]["written_minus_exchanged_best_of_24"] for s in TEST]),
        "forced_choice_favors_genuine_order_in_both_splits": both_splits(
            [c[k] for c in choice
             for k in ("written_minus_chance", "written_minus_exchanged")]),
        "dependence": {
            "works_sharing_a_four_word_run": len(shared_runs(rows, 4)),
            "works_sharing_a_six_word_run": len(linked),
            "blocks_containing_them": len(linked_blocks)},
        "retention": retention(works, passages, status, found),
        "splits": report}

    with (out / "choices.tsv").open("x", encoding="utf-8", newline="\n") as f:
        f.write("block\tarm\tset\tbest_score\torders_tied\tgenuine_share\t"
                "digest_pick\tgenuine_share_by_strength_sum\n")
        for r in rows:
            c = r["choice"][DECIDING]
            f.write("%s\t%s\t%d\t%d\t%d\t%.6f\t%s\t%.6f\n" % (
                r["block"], r["arm"], r["number"], c["top"], c["ties"], c["share"],
                name_of(c["pick"]), r["choice"]["strength_sum"]["share"]))
    with (out / "verify.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=1)
        f.write("\n")

    bad = {k: v for k, v in problems.items() if v}
    print("sets.tsv agrees with the records" if not bad
          else "PROBLEMS, resolve before using any result: %s" % bad)
    for split in TEST:
        p, c = report[split]["primary"], report[split]["forced_choice"]
        d = p["written_minus_exchanged_fixed_order"]
        print("split %s primary difference %s, interval %s to %s, blocks %d"
              % (split, d["mean"], d["low"], d["high"], d["units"]))
        for arm in ARMS:
            print("  one order chosen, %-9s genuine share %s (chance %.4f), "
                  "one best order %d, of which genuine %d"
                  % (arm, c[arm]["genuine_share"], CHANCE, c[arm]["one_best_order"],
                     c[arm]["one_best_order_is_genuine"]))
        print("  written minus exchanged share", c["written_minus_exchanged"])
    for key in ("primary_written_above_exchanged_in_both_splits",
                "secondary_written_above_best_of_24_in_both_splits",
                "forced_choice_favors_genuine_order_in_both_splits"):
        print("%s: %s" % (key, result[key]))


if __name__ == "__main__":
    main(sys.argv)
