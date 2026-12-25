#!/usr/bin/env python3
"""Does local phrase support separate continuous text from assembled selections?

    python3 -B study.py RAW OUT

A fixed calibration on known sources. It transfers the 24-order study's phrase
support to word-level selections: instead of ranking orders of four pieces, it
scores the joins of a selection in its delivered order, one pass, no search over
arrangements. The score is the number of interior joins carrying a crossing
phrase of at least three words found in at least two reference families.

It builds four matched classes from the test splits and attests their phrases
against the reference splits (0, 2, 4), which never overlap the test splits:

    genuine   a contiguous run of words from one paragraph (readable)
    shuffle   the same words in one fixed reordering (vocabulary held constant)
    skip      authentic words of the same work at a fixed stride (the
              number-reading analogue: real words, broken adjacency)
    splice    two authentic halves joined at one seam (a degraded authentic
              fragment crossing a single unfamiliar join)

It reports, with honest two-sided error rates, how often each class is flagged
at every threshold, the paired differences within works, a separation measure,
and what happens when only a few examples are available. Phrase support is an
analogy for local ease of joining, not a judgment of grammar. The script writes
positions, identifiers and counts, never any words, and makes no reading or
hidden-language claim. Python 3.9 standard library only; no network.
"""
import csv
import hashlib
import json
import math
import sys
from array import array
from collections import Counter, defaultdict
from pathlib import Path

SALT = "wordcontinuation/study/v1"
REFERENCE = ("0", "2", "4")        # attestation source, as in the 24-order study
TEST = ("1", "3")                  # selections are built here; disjoint from REFERENCE
PANELS = ("BH", "BB", "AB")
MAIN = ("BH", "BB")                # the two authors under study; AB stays descriptive
LANGS = ("ar", "fa")
LENGTH = 12                        # words per selection (the 24-order opening length)
JOINS = LENGTH - 1                 # interior joins scored per selection
HALF = LENGTH // 2
STRIDE = 2                         # the skip (number-reading) negative takes every 2nd word
SKIP_RUN = STRIDE * (LENGTH - 1) + 1
SIZES = (2, 3, 4)                  # crossing-phrase lengths tried, as in the study
SUPPORT = 3                        # the deciding level: a phrase of at least three words
MIN_FAMILIES = 2                   # reference families needed to call a phrase attested
GAP = -1                           # between paragraphs, so no phrase spans a boundary
MAX_PER_STRATUM = 250              # works drawn per split*panel*lang, bounded and balanced
MIN_PAIRS = 20                     # fewer pairs are described without a decision
SMALL = 20                         # subsample used to show the cost of too few examples
SIGN_FLIP_LIMIT = 150              # exact sign-flip only when the nonzero count is modest
Z = 1.96
CLASSES = ("genuine", "shuffle", "skip", "splice")
NEGATIVES = ("shuffle", "skip", "splice")


def stop(message):
    raise SystemExit("study.py: " + message)


def digest(salt, text):
    return int.from_bytes(
        hashlib.sha256((salt + "|" + text).encode("utf-8")).digest(), "big")


def file_sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


def mean(values):
    return sum(values) / len(values) if values else None


def short(x):
    return None if x is None else round(x, 6)


def wilson(k, n):
    """Wilson 95 percent interval for a proportion. None when there is no count."""
    if not n:
        return [None, None]
    p = k / n
    d = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / d
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return [short((centre - half)), short((centre + half))]


def zero_event_upper(n, alpha=0.05):
    """Largest rate consistent with zero events in n trials at 95 percent."""
    return None if not n else short(1 - alpha ** (1.0 / n))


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


# -------------------------------------------------------- building selections

def known_runs(rec, known):
    """Maximal runs of known words, as (paragraph, global_start, length)."""
    runs = []
    ids = rec["ids"]
    begin = 0
    for paragraph, end in enumerate(rec["ends"], 1):
        i = begin
        while i < end:
            if ids[i] in known:
                j = i
                while j < end and ids[j] in known:
                    j += 1
                runs.append((paragraph, i, j - i))
                i = j
            else:
                i += 1
        begin = end
    return runs


def coordinates(rec, globals_):
    """(paragraph, 1-based word) for each global index, and an anchor string."""
    begins = [0] + rec["ends"][:-1]
    coords = []
    for g in globals_:
        p = 1
        while p < len(rec["ends"]) and g >= rec["ends"][p - 1]:
            p += 1
        coords.append((p, g - begins[p - 1] + 1))
    anchor = "%s.%d.%d" % (rec["pin"], coords[0][0], coords[0][1])
    return coords, anchor


def shuffled(seq, label):
    """One fixed reordering by a seeded Fisher-Yates shuffle."""
    order = list(range(len(seq)))
    for i in range(len(order) - 1, 0, -1):
        j = digest(SALT, "%s|%d" % (label, i)) % (i + 1)
        order[i], order[j] = order[j], order[i]
    return [seq[o] for o in order], order


def draw(rec, known, counts):
    """Up to four matched selections for one work, each a list of global indices."""
    runs = known_runs(rec, known)
    out = {}

    pos_runs = [r for r in runs if r[2] >= LENGTH]
    if pos_runs:
        para, gstart, length = pos_runs[digest(SALT, "pos|" + rec["pin"]) % len(pos_runs)]
        off = digest(SALT, "posoff|" + rec["pin"]) % (length - LENGTH + 1)
        genuine = list(range(gstart + off, gstart + off + LENGTH))
        out["genuine"] = genuine
        order = shuffled(genuine, "shuf|" + rec["pin"])[1]
        mixed = [genuine[o] for o in order]
        ids = rec["ids"]
        if tuple(ids[g] for g in mixed) != tuple(ids[g] for g in genuine):
            out["shuffle"] = mixed
        else:
            counts["degenerate_shuffle"] += 1

    skip_runs = [r for r in runs if r[2] >= SKIP_RUN]
    if skip_runs:
        para, gstart, length = skip_runs[digest(SALT, "skip|" + rec["pin"]) % len(skip_runs)]
        off = digest(SALT, "skipoff|" + rec["pin"]) % (length - SKIP_RUN + 1)
        out["skip"] = [gstart + off + STRIDE * j for j in range(LENGTH)]

    half_runs = [r for r in runs if r[2] >= HALF]
    if len(half_runs) >= 2:
        ranked = sorted(half_runs, key=lambda r: digest(
            SALT, "splice|%s|%d|%d" % (rec["pin"], r[0], r[1])))
        a, b = ranked[0], ranked[1]
        out["splice"] = list(range(a[1], a[1] + HALF)) + list(range(b[1], b[1] + HALF))

    return out


# ------------------------------------------------------- phrases and attestation

def scan(reference, wanted, cap):
    """Reference families (up to cap) that contain each wanted run of words."""
    sizes = sorted({len(w) for w in wanted})
    found = {}
    for rec in reference:
        fam = rec["family"]
        begin = 0
        for end in rec["ends"]:
            seg = rec["ids"][begin:end].tolist()
            begin = end
            span = len(seg)
            for n in sizes:
                for s in range(span - n + 1):
                    w = tuple(seg[s:s + n])
                    if w in wanted:
                        fs = found.get(w)
                        if fs is None:
                            found[w] = {fam}
                        elif len(fs) < cap:
                            fs.add(fam)
    return found


def join_levels(ids, attested):
    """Longest attested crossing phrase at each interior join, else 0."""
    levels = []
    for i in range(len(ids) - 1):
        best = 0
        for n in SIZES:
            lo = max(0, i + 2 - n)
            hi = min(i, len(ids) - n)
            for s in range(lo, hi + 1):
                if attested(ids[s:s + n]):
                    best = n
                    break
        levels.append(best)
    return levels


# ------------------------------------------------------------------ statistics

def sign_test(numbers):
    up = sum(v > 0 for v in numbers)
    down = sum(v < 0 for v in numbers)
    out = {"up": up, "down": down, "tied": len(numbers) - up - down, "sign_p": None}
    m = up + down
    if m:
        tail = 2 * sum(math.comb(m, i) for i in range(min(up, down) + 1))
        out["sign_p"] = "%.6g" % (min(tail, 2 ** m) / 2 ** m)
    return out


def sign_flip(numbers):
    """Exact two-sided sign-flip test of a sum of whole numbers, if small enough."""
    steps = [abs(v) for v in numbers if v]
    if not steps or len(steps) > SIGN_FLIP_LIMIT:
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
    return "%.6g" % (tail / 2 ** len(steps))


def paired_report(diffs):
    n = len(diffs)
    out = {"pairs": n, "mean": None, "low": None, "high": None}
    if n:
        m = sum(diffs) / n
        out["mean"] = short(m)
        if n > 1:
            var = sum((d - m) ** 2 for d in diffs) / (n - 1)
            half = Z * math.sqrt(var / n)
            out["low"], out["high"] = short(m - half), short(m + half)
    out.update(sign_test(diffs))
    out["sign_flip"] = sign_flip(diffs)
    return out


def auc(pos, neg):
    """P(genuine score > negative score) + half the ties. 0.5 means no separation."""
    if not pos or not neg:
        return None
    gc, nc = Counter(pos), Counter(neg)
    total = 0.0
    for gv, gn in gc.items():
        for nv, nn in nc.items():
            if gv > nv:
                total += gn * nn
            elif gv == nv:
                total += 0.5 * gn * nn
    return short(total / (len(pos) * len(neg)))


def roc(genuine, negative):
    """Flag rate of each class at every threshold, with Wilson intervals."""
    ng, nn = len(genuine), len(negative)
    rows = []
    for k in range(1, JOINS + 1):
        gk = sum(c >= k for c in genuine)
        nk = sum(c >= k for c in negative)
        rows.append({
            "min_supported_joins": k,
            "genuine_flagged": gk, "genuine_n": ng,
            "genuine_rate": short(gk / ng) if ng else None,
            "genuine_wilson": wilson(gk, ng),
            "negative_flagged": nk, "negative_n": nn,
            "false_accept_rate": short(nk / nn) if nn else None,
            "false_accept_wilson": wilson(nk, nn),
            "separation": short(gk / ng - nk / nn) if ng and nn else None})
    return rows


# ------------------------------------------------------------------ assembly

def group_counts(selections, predicate):
    by_class = {c: [] for c in CLASSES}
    for s in selections:
        if predicate(s):
            by_class[s["cls"]].append(s["supported"])
    return by_class


def calibrate(selections, units, predicate):
    by_class = group_counts(selections, predicate)
    genuine = by_class["genuine"]
    out = {
        "class_supported_joins": {
            c: {"n": len(v), "mean": short(mean(v)),
                "histogram": {str(k): c2 for k, c2 in sorted(Counter(v).items())}}
            for c, v in by_class.items()},
        "separation_auc": {c: auc(genuine, by_class[c]) for c in NEGATIVES},
        "roc": {c: roc(genuine, by_class[c]) for c in NEGATIVES},
        "paired": {}}

    chosen = [s["pin"] for s in selections if predicate(s)]
    seen = set(chosen)
    for c in NEGATIVES:
        diffs = [units[p]["genuine"] - units[p][c]
                 for p in seen
                 if "genuine" in units[p] and c in units[p]]
        out["paired"]["genuine_minus_" + c] = paired_report(diffs)

    frozen = None
    best = None
    for row in out["roc"]["skip"]:
        if row["separation"] is not None and (best is None or row["separation"] > best):
            best, frozen = row["separation"], row["min_supported_joins"]
    out["frozen_threshold_from_skip"] = frozen
    if frozen is not None:
        at = {}
        for c in NEGATIVES:
            row = out["roc"][c][frozen - 1]
            at[c] = {"false_accept": row["false_accept_rate"],
                     "false_accept_wilson": row["false_accept_wilson"]}
        g = out["roc"]["skip"][frozen - 1]
        at["genuine_false_reject"] = {
            "rate": short(1 - g["genuine_rate"]) if g["genuine_rate"] is not None else None,
            "flagged": g["genuine_flagged"], "n": g["genuine_n"]}
        out["error_at_frozen_threshold"] = at
    return out


# ------------------------------------------------------------- forms cross-check

def check_forms(path, paragraphs):
    """One pass of forms.tsv: do its token counts match the records we used?"""
    if not path.is_file():
        return None
    agree = differ = 0
    with path.open(encoding="utf-8") as f:
        for line in f:
            t = line.rstrip("\r\n").split("\t", 2)
            if len(t) < 3 or not t[1].strip().isdigit():
                continue
            want = paragraphs.get((t[0], int(t[1])))
            if want is None:
                continue
            if sum(bool(w.strip()) for w in t[2].split("\t")) == want:
                agree += 1
            else:
                differ += 1
    return {"paragraphs_used": len(paragraphs), "same_word_count": agree,
            "different_word_count": differ, "not_found": len(paragraphs) - agree - differ}


# ------------------------------------------------------------------ main

def main(argv):
    if len(argv) != 3:
        stop("usage: python3 -B study.py RAW OUT")
    raw, out = Path(argv[1]), Path(argv[2])
    for name in ("records.csv", "records.tsv", "forms-index.tsv"):
        if not (raw / name).is_file():
            stop("missing input %s" % (raw / name))
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        stop("OUT must be new or empty")
    out.mkdir(parents=True, exist_ok=True)

    counts = Counter()
    records = read_records(raw, counts)
    known = read_known(raw / "forms-index.tsv")
    if GAP in known:
        stop("the paragraph marker is also a word ID")
    splits = defaultdict(set)
    for r in records:
        splits[r["family"]].add(r["split"])
    counts["families_in_two_splits"] = sum(len(s) > 1 for s in splits.values())

    reference = [r for r in records if r["split"] in REFERENCE]
    counts["reference_records"] = len(reference)
    counts["reference_families"] = len({r["family"] for r in reference})
    counts["reference_words"] = sum(len(r["ids"]) for r in reference)

    works = [r for r in records if r["split"] in TEST and r["pin"] == r["family"]
             and r["lang"] in LANGS and r["panel"] in PANELS]
    counts["test_works_eligible"] = len(works)

    strata = defaultdict(list)
    for r in works:
        strata[(r["split"], r["panel"], r["lang"])].append(r)
    drawn = []
    for key, group in strata.items():
        group.sort(key=lambda r: (digest(SALT, "take|" + r["pin"]), r["pin"]))
        drawn.extend(group[:MAX_PER_STRATUM])
    counts["works_drawn"] = len(drawn)
    by_pin = {r["pin"]: r for r in drawn}

    selections = []
    paragraphs = {}
    for rec in drawn:
        picks = draw(rec, known, counts)
        begins = [0] + rec["ends"][:-1]
        for cls, globals_ in picks.items():
            coords, anchor = coordinates(rec, globals_)
            ids = tuple(int(rec["ids"][g]) for g in globals_)
            for p, _ in coords:
                paragraphs[(rec["pin"], p)] = rec["ends"][p - 1] - begins[p - 1]
            selections.append({
                "pin": rec["pin"], "split": rec["split"], "panel": rec["panel"],
                "lang": rec["lang"], "cls": cls, "ids": ids, "anchor": anchor})
            counts["selections_" + cls] += 1

    wanted = set()
    for s in selections:
        ids = s["ids"]
        for n in SIZES:
            for i in range(len(ids) - n + 1):
                wanted.add(ids[i:i + n])
    counts["distinct_phrases_sought"] = len(wanted)
    found = scan(reference, wanted, MIN_FAMILIES)
    counts["phrases_attested"] = len(found)

    def attested(phrase):
        return len(found.get(phrase, ())) >= MIN_FAMILIES

    units = defaultdict(dict)
    for s in selections:
        levels = join_levels(s["ids"], attested)
        s["levels"] = levels
        s["supported"] = sum(l >= SUPPORT for l in levels)
        s["supported2"] = sum(l >= 2 for l in levels)
        s["supported4"] = sum(l >= 4 for l in levels)
        units[s["pin"]][s["cls"]] = s["supported"]

    def is_main(s):
        return s["panel"] in MAIN

    report = {
        "pooled_main": calibrate(selections, units, is_main),
        "by_split": {},
        "by_panel_language": {}}
    for split in TEST:
        report["by_split"][split] = calibrate(
            selections, units,
            lambda s, sp=split: s["panel"] in MAIN and s["split"] == sp)
    for panel in PANELS:
        for lang in LANGS:
            cell = calibrate(
                selections, units,
                lambda s, pa=panel, la=lang: s["panel"] == pa and s["lang"] == la)
            cell["too_few"] = cell["class_supported_joins"]["genuine"]["n"] < MIN_PAIRS
            report["by_panel_language"]["%s %s" % (panel, lang)] = cell

    # Decisions: genuine must beat each negative in both test splits for BH+BB.
    def decided(negative):
        cells = [report["by_split"][sp]["paired"]["genuine_minus_" + negative]
                 for sp in TEST]
        if any(c["pairs"] < MIN_PAIRS for c in cells):
            return None
        return all(c["low"] is not None and c["low"] > 0 for c in cells)

    # The cost of too few examples, shown on a fixed subsample of genuine-skip pairs.
    main_pairs = sorted(
        (p for p, u in units.items()
         if by_pin.get(p) and by_pin[p]["panel"] in MAIN
         and "genuine" in u and "skip" in u),
        key=lambda p: digest(SALT, "small|" + p))
    full_diffs = [units[p]["genuine"] - units[p]["skip"] for p in main_pairs]
    small_diffs = [units[p]["genuine"] - units[p]["skip"] for p in main_pairs[:SMALL]]
    small_gen = [units[p]["genuine"] for p in main_pairs[:SMALL]]
    k_small = sum(c >= (report["pooled_main"]["frozen_threshold_from_skip"] or 1)
                  for c in small_gen)
    smallest = min(
        ((name, c["class_supported_joins"]["genuine"]["n"])
         for name, c in report["by_panel_language"].items()),
        key=lambda t: t[1])
    too_few = {
        "all_genuine_skip_pairs_main": paired_report(full_diffs),
        "first_%d_pairs" % SMALL: paired_report(small_diffs),
        "frozen_flag_rate_on_%d_genuine" % SMALL: {
            "flagged": k_small, "n": len(small_gen),
            "wilson": wilson(k_small, len(small_gen))},
        "zero_event_upper_bound_at_%d" % SMALL: zero_event_upper(SMALL),
        "smallest_panel_language_cell": {"name": smallest[0], "genuine_n": smallest[1]},
        "note": ("With few examples the interval widens and empty author-language "
                 "cells cannot be tested at all. A high score suggests a selection "
                 "for human reading; it does not establish meaning.")}

    result = {
        "note": ("Local phrase support only. An analogy for ease of joining, not "
                 "grammar. No reading or hidden-language judgment. See proposal.md."),
        "settings": {
            "salt": SALT, "reference_splits": REFERENCE, "test_splits": TEST,
            "length": LENGTH, "interior_joins": JOINS, "stride": STRIDE,
            "phrase_sizes": SIZES, "support_words": SUPPORT,
            "min_families": MIN_FAMILIES, "max_per_stratum": MAX_PER_STRATUM,
            "min_pairs": MIN_PAIRS, "subsample": SMALL},
        "inputs_sha256": {
            name: file_sha256(raw / name)
            for name in ("records.csv", "records.tsv", "forms-index.tsv")
            if (raw / name).is_file()},
        "counts": dict(sorted(counts.items())),
        "forms_cross_check": check_forms(raw / "forms.tsv", paragraphs),
        "decisions": {
            "genuine_above_skip_both_splits": decided("skip"),
            "genuine_above_shuffle_both_splits": decided("shuffle"),
            "splice_is_a_sensitivity_probe": True},
        "too_few_examples": too_few,
        "calibration": report}

    with (out / "scores.tsv").open("x", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(["work", "split", "panel", "lang", "class", "anchor",
                           "words", "joins", "supported2", "supported3",
                           "supported4", "join_levels"]) + "\n")
        for s in sorted(selections, key=lambda s: (s["pin"], s["cls"])):
            f.write("\t".join([
                s["pin"], s["split"], s["panel"], s["lang"], s["cls"], s["anchor"],
                str(LENGTH), str(JOINS), str(s["supported2"]), str(s["supported"]),
                str(s["supported4"]), "".join(str(l) for l in s["levels"])]) + "\n")
    with (out / "study.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=1)
        f.write("\n")

    pm = report["pooled_main"]
    print("works drawn %d, selections %d, phrases sought %d, attested %d"
          % (counts["works_drawn"], len(selections),
             counts["distinct_phrases_sought"], counts["phrases_attested"]))
    for c in CLASSES:
        cell = pm["class_supported_joins"][c]
        print("  %-8s n=%s mean supported joins=%s" % (c, cell["n"], cell["mean"]))
    print("  separation AUC vs skip %s, vs shuffle %s, vs splice %s"
          % (pm["separation_auc"]["skip"], pm["separation_auc"]["shuffle"],
             pm["separation_auc"]["splice"]))
    print("  frozen threshold (>= supported joins): %s"
          % pm["frozen_threshold_from_skip"])
    for key, value in result["decisions"].items():
        print("  %s: %s" % (key, value))


if __name__ == "__main__":
    main(sys.argv)
