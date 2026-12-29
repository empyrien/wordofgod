#!/usr/bin/env python3
"""Does leaving out repeated wording turn a longer text into a known shorter one?

    python3 -B deletion.py RAW OUT

The one rule, applied to the longer text alone:
    when five or more words return exactly as they stood earlier in the same
    text, leave them out. Keep their first appearance.

The shorter text is used to choose pairs and to look up the joins the rule
makes. It is never used to place a cut. See insertion.md.
Python 3.9 standard library only. No network, no subprocesses.
"""
import csv
import hashlib
import json
import sys
import time
from array import array
from bisect import bisect_left
from collections import Counter, namedtuple
from pathlib import Path

RUN = 5                             # the rule: shortest repeated run left out
GRAM = 4                            # run used to choose pairs and check joins
MIN_SHORT, MAX_SHORT = 60, 5000     # words in the shorter text
MIN_RATIO, MAX_RATIO = 1.1, 3.0     # longer text / shorter text
COVER = 0.60                        # share of the shorter text found in the longer
MIN_GAP, MAX_GAP = 3, 100           # words added at one place
MIN_GAPS = 3                        # such places needed in a pair
PROBES, COMMON, SCREEN = 32, 30, 0.25   # first screening of pairs
SHIFTS = 199                        # comparison placements of the same cuts
HELD = {"2", "3", "4"}              # splits that decide; 0 and 1 are for reading
MIN_GROUPS = 6
ALPHA = 0.05
MOST = 0.5
PLANTS, EVERY, REFRAIN = 40, 20, 6  # artificial pairs
PLANT_FOUND, PLANT_FALSE = 0.70, 0.10
SALT = "deletion-1"
INPUTS = ("records.csv", "records.tsv", "forms-index.tsv", "forms.tsv")

Record = namedtuple("Record", "pin family panel lang split words")


# ---------------------------------------------------------------- the rule

def grams(words, size):
    """Every run of `size` consecutive words, in order."""
    return zip(*(words[k:] for k in range(size)))


def rule(words):
    """Return the cuts [(start, length)] the rule makes, from `words` alone."""
    first = {}
    dead = bytearray(len(words))
    for i, run in enumerate(grams(words, RUN)):
        if first.setdefault(run, i) + RUN <= i:
            dead[i:i + RUN] = b"\1" * RUN
    cuts, start = [], None
    for i, gone in enumerate(dead):
        if gone and start is None:
            start = i
        elif not gone and start is not None:
            cuts.append((start, i - start))
            start = None
    if start is not None:
        cuts.append((start, len(dead) - start))
    return cuts


# ----------------------------------------------------- scoring without alignment

def places(words):
    """Where each pair of neighbouring words stands."""
    where = {}
    for i, pair in enumerate(grams(words, 2)):
        where.setdefault(pair, []).append(i)
    return where


def gaps(short, where, long4):
    """Places where the shorter text closes up words present in the longer.

    A gap is four words that are consecutive in the shorter text, never
    consecutive in the longer, and whose halves stand there in order with
    other words between. The nearest such halves are recorded.
    Returns {four words: (short position, long position, words between)} and
    the number of places with fewer than MIN_GAP words between.
    """
    goal, small = {}, set()
    for t, run in enumerate(grams(short, GRAM)):
        if run in long4 or run in goal or run in small:
            continue
        left, right = where.get(run[:2]), where.get(run[2:])
        if not left or not right:
            continue
        best = None
        for i in left:
            x = bisect_left(right, i + 3)
            if x < len(right):
                size = right[x] - i - 2
                if size <= MAX_GAP and (best is None or size < best[1]):
                    best = (i + 2, size)
        if best is None:
            continue
        if best[1] < MIN_GAP:
            small.add(run)
        else:
            goal[run] = (t + 2, best[0], best[1])
    return goal, len(small)


def join(words, cuts, x):
    """The two words before cut x and the two after it.

    None at either end of the text, where there is no join to check.
    An empty tuple (always a miss) if the cut is over MAX_GAP words or
    another cut is less than two words away.
    """
    start, size = cuts[x]
    end = start + size
    if start < 2 or end > len(words) - 2:
        return None
    if size > MAX_GAP:
        return ()
    if x and start - sum(cuts[x - 1]) < 2:
        return ()
    if x + 1 < len(cuts) and cuts[x + 1][0] - end < 2:
        return ()
    return (words[start - 2], words[start - 1], words[end], words[end + 1])


def score(words, cuts, goal):
    """Return (gaps closed, right cuts, cuts that could be checked)."""
    found, good, usable = set(), 0, 0
    for x in range(len(cuts)):
        key = join(words, cuts, x)
        if key is None:
            continue
        usable += 1
        if key in goal:
            good += 1
            found.add(key)
    return found, good, usable


def shifted(words, cuts, goal):
    """Share of gaps closed when the same cuts are slid along the text."""
    n, out = len(words), []
    for k in range(SHIFTS):
        step = 1 + k * (n - 1) // SHIFTS        # 1 .. n-1, never the original
        moved = sorted(((start + step) % n, size) for start, size in cuts)
        out.append(len(score(words, moved, goal)[0]) / len(goal))
    return out


def cover(short, long4):
    """Share of the shorter text lying in runs also found in the longer."""
    seen = bytearray(len(short))
    for i, run in enumerate(grams(short, GRAM)):
        if run in long4:
            seen[i:i + GRAM] = b"\1" * GRAM
    return sum(seen) / len(short)


def self_check():
    """A small case worked out by hand. Numbers stand for words."""
    refrain = [90, 91, 92, 93, 94]
    short = list(range(1, 13))
    long = short[:4] + refrain + short[4:8] + refrain + short[8:]
    goal, small = gaps(short, places(long), set(grams(long, GRAM)))
    cuts = rule(long)
    found, good, usable = score(long, cuts, goal)
    right = (
        cuts == [(13, 5)]
        and goal == {(3, 4, 5, 6): (4, 4, 5), (7, 8, 9, 10): (8, 13, 5)}
        and small == 0
        and found == {(7, 8, 9, 10)}
        and (good, usable) == (1, 1)
        and rule(short) == []
    )
    if not right:
        raise SystemExit("self-check failed; nothing was read or written")


# ------------------------------------------------------------------- input

def load(raw):
    known = set()
    with open(raw / "forms-index.tsv", encoding="utf-8-sig") as fh:
        for line in fh:
            part = line.rstrip("\r\n").split("\t")
            if len(part) >= 3 and part[2].strip():
                known.add(int(part[0]))
    listed = {}
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            listed[row["pin"]] = (row["family"], row["split"], row["panel"])
    count = Counter()
    records, seen, unknown = [], set(), 0
    with open(raw / "records.tsv", encoding="utf-8-sig") as fh:
        for line in fh:
            part = line.split()
            if not part:
                continue
            count["rows"] += 1
            try:
                pin, family, lang, split = part[:4]
                n = int(part[4])
                total = int(part[5 + n])
                ids = [int(x) for x in part[6 + n:]]
                fits = len(ids) == total and (n == 0 or int(part[4 + n]) == total)
            except (IndexError, ValueError):
                fits = False
            if not fits:
                count["rows_malformed"] += 1
                continue
            if pin in seen or pin not in listed or listed[pin][:2] != (family, split):
                count["rows_disagreeing_with_csv_or_repeated"] += 1
                continue
            seen.add(pin)
            panel = listed[pin][2]
            if panel not in ("BB", "BH"):
                count["rows_other_panel"] += 1
                continue
            for i, x in enumerate(ids):
                if x not in known:
                    unknown -= 1        # each unknown word gets its own number,
                    ids[i] = unknown    # so it matches nothing
            count["words"] += len(ids)
            count["records"] += 1
            records.append(Record(pin, family, panel, lang, split, array("q", ids)))
    count["unknown_words"] = -unknown
    return records, count


def read_written(raw, need):
    """Original spelling and coordinates for the records in need {pin: length}."""
    flat = {}
    with open(raw / "forms.tsv", encoding="utf-8-sig", newline="\n") as fh:
        for line in fh:
            pin = line.partition("\t")[0]
            if pin not in need:
                continue
            part = line.rstrip("\r\n").split("\t")
            tokens = [t for t in part[2:] if t.strip()]
            flat.setdefault(pin, []).extend(
                (int(part[1]), k, token) for k, token in enumerate(tokens, 1))
    return {pin: rows for pin, rows in flat.items() if len(rows) == need[pin]}


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# ------------------------------------------------------------------- pairs

def probe_grams(words):
    m = len(words) - GRAM + 1
    spots = range(m) if m <= PROBES else [k * m // PROBES for k in range(PROBES)]
    return {tuple(words[i:i + GRAM]) for i in spots}


def measure(short, long, long4, where):
    """Everything about one pair except the shifted comparison."""
    goal, small = gaps(short, where, long4)
    if not goal:
        return {"goal": goal, "small": small}
    cuts = rule(long)
    found, good, usable = score(long, cuts, goal)
    return {"goal": goal, "small": small, "cuts": cuts, "found": found,
            "good": good, "usable": usable, "recall": len(found) / len(goal),
            "precision": good / usable if usable else None}


def search(records):
    count = Counter()
    probes = {}
    for s, rec in enumerate(records):
        if MIN_SHORT <= len(rec.words) <= MAX_SHORT:
            count["short_texts"] += 1
            for run in probe_grams(rec.words):
                probes.setdefault(run, []).append(s)
    for run in [r for r, who in probes.items() if len(who) > COMMON]:
        del probes[run]
    left = Counter()
    for who in probes.values():
        left.update(who)
    count["short_texts_too_formulaic_to_screen"] = (
        count["short_texts"] - sum(1 for v in left.values() if v >= 3))

    pairs = []
    for l, long in enumerate(records):
        size = len(long.words)
        if not MIN_SHORT * MIN_RATIO <= size <= MAX_SHORT * MAX_RATIO:
            continue
        long4 = set(grams(long.words, GRAM))
        shared = Counter()
        for run in long4:
            for s in probes.get(run, ()):
                shared[s] += 1
        where = None
        for s in sorted(shared):
            short = records[s]
            n = len(short.words)
            if s == l or not MIN_RATIO * n <= size <= MAX_RATIO * n:
                continue
            if shared[s] < max(3, SCREEN * left[s]):
                continue
            count["pairs_screened_in"] += 1
            part = cover(short.words, long4)
            if part < COVER:
                count["pairs_sharing_too_little"] += 1
                continue
            if where is None:
                where = places(long.words)
            pair = measure(short.words, long.words, long4, where)
            if len(pair["goal"]) < MIN_GAPS:
                count["pairs_with_too_few_additions"] += 1
                continue
            same = short.family == long.family
            pair.update(short=short, long=long, cover=part,
                        kind="same_family" if same else "cross")
            pairs.append(pair)
    return pairs, count


def assign(pairs, split_of):
    """Join linked families, give each group one side and one pair.

    The pair is the one with the longest shorter text, then the largest share
    in common, then the lowest numbers. The rule's score is not consulted.
    """
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for p in pairs:
        if p["kind"] == "cross":
            a, b = find(p["short"].family), find(p["long"].family)
            if a != b:
                parent[max(a, b)] = min(a, b)
    best = {}
    for p in pairs:
        root = find(p["short"].family) if p["kind"] == "cross" else p["short"].family
        p["group"] = root
        p["side"] = "held" if split_of[root] in HELD else "open"
        p["rep"] = False
        order = (-len(p["short"].words), -p["cover"], p["short"].pin, p["long"].pin)
        key = (p["kind"], root)
        if key not in best or order < best[key][0]:
            best[key] = (order, p)
    chosen = [best[key][1] for key in sorted(best)]
    for p in chosen:
        p["rep"] = True
        p["shift"] = shifted(p["long"].words, p["cuts"], p["goal"])
    linked = Counter(find(x) for x in list(parent))
    return chosen, max(linked.values(), default=0)


# --------------------------------------------------------- artificial pairs

def plant(records, used):
    """Known answers: real texts with a run added every EVERY words.

    'repeated' adds the same run each time, which the rule should remove after
    the first. 'varied' adds a new run each time, which it should not find.
    """
    order = sorted(
        (r for r in records if 200 <= len(r.words) <= 600 and r.family not in used),
        key=lambda r: hashlib.sha256((SALT + r.pin).encode()).hexdigest())
    waiting, couples, seen = {}, [], set()
    for r in order:
        if r.family in seen:
            continue
        seen.add(r.family)
        if r.lang in waiting:
            couples.append((waiting.pop(r.lang), r))
        else:
            waiting[r.lang] = r
        if len(couples) == PLANTS:
            break
    out = {}
    for kind in ("repeated", "varied"):
        results = []
        for base, donor in couples:
            short, extra = list(base.words), list(donor.words)
            long = []
            for n, start in enumerate(range(0, len(short), EVERY)):
                long += short[start:start + EVERY]
                if start + EVERY < len(short):
                    at = len(extra) // 2 if kind == "repeated" else n * REFRAIN
                    long += extra[at:at + REFRAIN]
            got = measure(short, long, set(grams(long, GRAM)), places(long))
            if got["goal"]:
                results.append(got)
        out[kind] = {
            "pairs": len(results),
            "recall": mean([r["recall"] for r in results]),
            "precision": mean([r["precision"] for r in results
                               if r["precision"] is not None]),
        }
    out["passed"] = (
        out["repeated"]["pairs"] >= PLANTS // 2
        and out["varied"]["pairs"] >= PLANTS // 2
        and out["repeated"]["recall"] >= PLANT_FOUND
        and out["varied"]["recall"] <= PLANT_FALSE)
    return out


# ------------------------------------------------------------------ results

def mean(values):
    return sum(values) / len(values) if values else None


def summary(chosen, kind, side, decide=False):
    reps = [p for p in chosen if p["kind"] == kind and p["side"] == side]
    out = {"groups": len(reps),
           "groups_with_checkable_cuts": sum(1 for p in reps if p["usable"]),
           "additions": sum(len(p["goal"]) for p in reps),
           "additions_closed": sum(len(p["found"]) for p in reps),
           "checkable_cuts": sum(p["usable"] for p in reps),
           "right_cuts": sum(p["good"] for p in reps),
           "mean_recall": mean([p["recall"] for p in reps]),
           "mean_precision": mean([p["precision"] for p in reps
                                   if p["precision"] is not None])}
    if reps:
        moved = [mean([p["shift"][k] for p in reps]) for k in range(SHIFTS)]
        out["mean_recall_of_moved_cuts"] = mean(moved)
        if decide:
            as_good = sum(1 for v in moved if v >= out["mean_recall"] - 1e-12)
            out["p"] = (1 + as_good) / (1 + SHIFTS)
    return out


def verdict(count, plants, test):
    lost = count["rows_malformed"] + count["rows_disagreeing_with_csv_or_repeated"]
    if (not count["words"] or lost > 0.05 * count["rows"]
            or count["unknown_words"] > 0.10 * count["words"]):
        return "INPUT_PROBLEM"
    if not plants["passed"]:
        return "CONTROL_FAILED"
    if test["groups"] < MIN_GROUPS:
        return "TOO_FEW_GROUPS"
    if test["p"] > ALPHA:
        return "NOT_SUPPORTED"
    if test["groups_with_checkable_cuts"] < MIN_GROUPS:
        return "TOO_FEW_CUTS"
    if test["mean_recall"] < MOST or test["mean_precision"] < MOST:
        return "BETTER_THAN_MOVED_CUTS_BUT_OFTEN_WRONG"
    return "RULE_HOLDS_ON_HELD_OUT_PAIRS"


def listing(pair, written, show):
    """Every cut the rule made and every addition it missed, in order."""
    words, cuts, goal = pair["long"].words, pair["cuts"], pair["goal"]
    items = []
    for x, (start, size) in enumerate(cuts):
        key = join(words, cuts, x)
        if key is None:
            items.append((start, size, "END", None))
        elif key in goal:
            items.append((start, size, "RIGHT", goal[key][0]))
        else:
            items.append((start, size, "WRONG", None))
    for key, (at, start, size) in goal.items():
        if key not in pair["found"]:
            items.append((start, size, "MISSED", at))
    items.sort(key=lambda item: item[:3])
    long, short = written.get(pair["long"].pin), written.get(pair["short"].pin)
    for start, size, kind, at in items:
        row = [pair["group"], pair["kind"], pair["short"].pin, pair["long"].pin, kind]
        row += [long[start][0], long[start][1]] if long else ["?", "?"]
        row.append(size)
        if at is None:
            row += ["-", "-"]
        else:
            row += [short[at][0], short[at][1]] if short else ["?", "?"]
        if show:
            if long:
                text = [token for _, _, token in long]
                end = start + size
                omitted = " ".join(text[start:min(end, start + 40)])
                if size > 40:
                    omitted += " [+%d words]" % (size - 40)
                row += [" ".join(text[max(0, start - 6):start]), omitted,
                        " ".join(text[end:end + 6])]
            else:
                row += ["?", "?", "?"]
        yield row


def write_table(path, header, rows, sep):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        if sep == ",":
            out = csv.writer(fh, lineterminator="\n")
            out.writerow(header)
            out.writerows(rows)
        else:
            fh.write(sep.join(header) + "\n")
            for row in rows:
                fh.write(sep.join(str(x) for x in row) + "\n")


def tidy(value):
    if isinstance(value, float):
        return round(value, 4)
    if isinstance(value, dict):
        return {k: tidy(v) for k, v in value.items()}
    return value


def pair_row(p):
    s, l = p["short"], p["long"]
    values = [p["kind"], p["side"], p["group"], "y" if p["rep"] else "n",
              s.pin, s.family, s.panel, s.lang, len(s.words),
              l.pin, l.family, l.panel, l.lang, len(l.words),
              p["cover"], len(p["goal"]), p["small"], len(p["cuts"]),
              p["usable"], p["good"], len(p["found"]), p["recall"],
              p["precision"], mean(p["shift"]) if p["rep"] else None]
    return [tidy(v) for v in values]


PAIR_HEADER = ("kind side group representative s_pin s_family s_panel s_lang s_words "
               "l_pin l_family l_panel l_lang l_words s_share_in_l additions "
               "small_additions cuts checkable_cuts right_cuts additions_closed "
               "recall precision moved_recall").split()
JOIN_HEADER = ("group kind s_pin l_pin result l_paragraph l_word words_left_out "
               "s_paragraph s_word").split()


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -B deletion.py RAW OUT")
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    self_check()
    if out.exists() and any(out.iterdir()):
        raise SystemExit("OUT must be new or empty")
    out.mkdir(parents=True, exist_ok=True)

    records, count = load(raw)
    pairs, search_count = search(records)
    chosen, largest = assign(pairs, {r.family: r.split for r in records})
    used = {p[side].family for p in pairs for side in ("short", "long")}
    plants = plant(records, used)
    test = summary(chosen, "cross", "held", decide=True)

    need = {p[side].pin: len(p[side].words) for p in chosen for side in ("short", "long")}
    written = read_written(raw, need)

    pairs.sort(key=lambda p: (p["kind"], p["group"], p["short"].pin, p["long"].pin))
    write_table(out / "pairs.csv", PAIR_HEADER, [pair_row(p) for p in pairs], ",")
    write_table(out / "open.tsv", JOIN_HEADER + ["before", "left_out", "after"],
                [row for p in chosen if p["side"] == "open"
                 for row in listing(p, written, True)], "\t")
    write_table(out / "held.tsv", JOIN_HEADER,
                [row for p in chosen if p["side"] == "held"
                 for row in listing(p, written, False)], "\t")

    result = {
        "status": verdict(count, plants, test),
        "deciding_test_cross_held": test,
        "for_reading_cross_open": summary(chosen, "cross", "open"),
        "separate_same_family_open": summary(chosen, "same_family", "open"),
        "separate_same_family_held": summary(chosen, "same_family", "held"),
        "artificial_pairs": plants,
        "input": dict(count),
        "search": dict(search_count),
        "eligible_pairs": dict(Counter(p["kind"] for p in pairs)),
        "largest_group_in_families": largest,
        "records_whose_written_words_do_not_fit": len(need) - len(written),
        "settings": {
            "RUN": RUN, "GRAM": GRAM, "MIN_SHORT": MIN_SHORT, "MAX_SHORT": MAX_SHORT,
            "MIN_RATIO": MIN_RATIO, "MAX_RATIO": MAX_RATIO, "COVER": COVER,
            "MIN_GAP": MIN_GAP, "MAX_GAP": MAX_GAP, "MIN_GAPS": MIN_GAPS,
            "PROBES": PROBES, "COMMON": COMMON, "SCREEN": SCREEN, "SHIFTS": SHIFTS,
            "HELD": sorted(HELD), "MIN_GROUPS": MIN_GROUPS, "ALPHA": ALPHA,
            "MOST": MOST, "PLANTS": PLANTS, "EVERY": EVERY, "REFRAIN": REFRAIN,
            "PLANT_FOUND": PLANT_FOUND, "PLANT_FALSE": PLANT_FALSE, "SALT": SALT},
        "sha256": {name: digest(raw / name) for name in INPUTS},
    }
    with open(out / "result.json", "w", encoding="utf-8") as fh:
        json.dump(tidy(result), fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(result["status"])
    print("CPU seconds: %.0f" % time.process_time())


if __name__ == "__main__":
    main()
