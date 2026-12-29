#!/usr/bin/env python3
"""Does the second half continue the first?

    python3 -B detect.py RAW OUT

Phrase support (study.py) asks whether a wording recurs elsewhere. This asks
something else: do the word forms on the two sides of the join usually stand next
to each other? Each word is reduced to a form, either one of the 150 most
widespread words of its language or an opening and an ending. Reference families
supply how often one form follows another, compared with chance.

The test exchanges the endings of two written passages. The same four halves
appear in both arms, so nothing about a half taken alone can produce a result.

    within           both passages from one work, at most 200 words apart
    across           two works of one author and language, matched on vocabulary
    same_work_only   no join is written; does belonging to one work raise the score?

There is one test: within, Baha'u'llah and the Bab together. All other rows are
description. Output has positions and numbers, never words. See continuation.md.
Python 3.9 standard library only; no network.
"""
import csv
import gc
import hashlib
import json
import math
import sys
import time
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path

try:
    import resource
except ImportError:
    resource = None

SALT = "continuation/join/v1"
REFERENCE = ("0", "2", "4")        # as in study.py
TEST = ("1", "3")
PANELS = ("BH", "BB", "AB")
MAIN = ("BH", "BB")                # AB is described in its own rows only
LANGS = ("ar", "fa")
HALF = 6
LENGTH = 2 * HALF
NEAR = 200                         # furthest apart two passages of one work may start
CONTEXT = 100                      # words each side used to match works on vocabulary
COPY = 0.5                         # more alike than this may be a copy; not paired
MAX_WORKS = 500                    # per author, language and split
FREQUENT = 150                     # widespread words kept as themselves
ADDED = 5.0                        # added to observed and expected counts
MIN_FAMILIES = 2                   # phrase support, as in study.py
MIN_UNITS = 20
CPU_LIMIT = 330                    # seconds; checked between stages
Z = 1.96
MEASURES = ("join", "join_other_authors", "support")
KINDS = ("within", "across", "same_work_only")

FOLD = str.maketrans({"ى": "ي", "ی": "ي", "ئ": "ي", "ک": "ك", "أ": "ا",
                      "إ": "ا", "آ": "ا", "ٱ": "ا", "ؤ": "و", "ـ": None})
OPENINGS = ("وال", "فال", "بال", "كال", "ال", "لل")
ENDINGS = ("ها", "هم", "كم", "نا", "ون", "ين", "ات", "ان", "وا", "ند", "ست")


def stop(message):
    raise SystemExit("detect.py: " + message)


def clock(stage):
    used = time.process_time()
    print("  [%5.0f CPU s] %s" % (used, stage), flush=True)
    if used > CPU_LIMIT:
        stop("over %d CPU seconds after: %s. Nothing written." % (CPU_LIMIT, stage))


def digest(text):
    return int.from_bytes(
        hashlib.sha256((SALT + "|" + text).encode("utf-8")).digest(), "big")


def file_sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


def short(x):
    return None if x is None else round(x, 4)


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


def read_words(path):
    words = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            t = line.rstrip("\r\n").split("\t")
            if len(t) >= 3 and t[0].strip() and t[2].strip():
                words[int(t[0])] = t[2].strip()
    return words


# ------------------------------------------------------------- the measure

def shape(word):
    """Opening and ending of a word, e.g. a word in al- ending in t."""
    w = "".join(c for c in word.translate(FOLD) if c.isalpha())
    if not w:
        return "#"
    head = next((p for p in OPENINGS
                 if w.startswith(p) and len(w) >= len(p) + 2), w[0])
    tail = next((s for s in ENDINGS
                 if w.endswith(s) and len(w) >= len(s) + 2), w[-1])
    return head + "-" + tail


def attraction(seen, left, right, total):
    """Log of observed over expected, five added to each. Zero is neutral."""
    expected = left * right / total if total else 0.0
    return math.log((seen + ADDED) / (expected + ADDED))


def grouped(reference, lang, panels):
    families = defaultdict(list)
    for r in reference:
        if r["lang"] == lang and r["panel"] in panels:
            families[r["family"]].append(r)
    return families


def family_spread(families):
    """In how many families does each word occur?"""
    spread = Counter()
    for recs in families.values():
        seen = set()
        for r in recs:
            seen.update(r["ids"])
        spread.update(seen)
    return spread


def fit(reference, lang, panels, shape_code, shapes):
    """Count which form follows which, at one and two words' distance.

    A pair of words counts once per family however often the family repeats it,
    so a refrain or a second copy has no extra weight. No pair crosses a paragraph.
    """
    families = grouped(reference, lang, panels)
    spread = family_spread(families)
    common = sorted((w for w in spread if w in shape_code),
                    key=lambda w: (-spread[w], w))[:FREQUENT]
    code = dict(shape_code)
    for rank, w in enumerate(common):
        code[w] = shapes + rank
    size = shapes + FREQUENT
    tables = {}
    for gap in (1, 2):
        seen = Counter()
        for recs in families.values():
            pairs = set()
            for r in recs:
                begin = 0
                for end in r["ends"]:
                    part = r["ids"][begin:end]
                    begin = end
                    pairs.update(zip(part, part[gap:]))
            seen.update(code[a] * size + code[b]
                        for a, b in pairs if a in code and b in code)
        left, right = [0] * size, [0] * size
        for key, n in seen.items():
            a, b = divmod(key, size)
            left[a] += n
            right[b] += n
        tables[gap] = (seen, left, right, sum(left))
    return {"code": code, "size": size, "tables": tables, "families": len(families)}


def join_fit(model, ids):
    """The three pairs that exist only because this ending follows this opening."""
    code, size = model["code"], model["size"]
    w5, w6, w7, w8 = (code[w] for w in ids[HALF - 2:HALF + 2])
    score = 0.0
    for a, b, gap in ((w6, w7, 1), (w5, w7, 2), (w6, w8, 2)):
        seen, left, right, total = model["tables"][gap]
        score += attraction(seen.get(a * size + b, 0), left[a], right[b], total)
    return round(score, 9)


# ------------------------------------------------------------ the baseline

def scan(reference, wanted):
    """Which wanted runs occur in the reference, and in how many families (to 2)."""
    found = {}
    for r in reference:
        begin = 0
        for end in r["ends"]:
            part = r["ids"][begin:end].tolist()
            begin = end
            for n, runs in wanted.items():
                if len(part) < n:
                    continue
                for run in runs.intersection(zip(*(part[k:] for k in range(n)))):
                    fams = found.setdefault(run, set())
                    if len(fams) < MIN_FAMILIES:
                        fams.add(r["family"])
    return found


def phrase_support(ids, found):
    """study.py's score: joins inside a phrase of three or more words found in two
    families. A recurring four-word phrase contains recurring three-word phrases
    over all its joins, so three-word phrases are enough to give the same count."""
    joins = set()
    for s in range(len(ids) - 2):
        if len(found.get(ids[s:s + 3], ())) >= MIN_FAMILIES:
            joins.update((s, s + 1))
    return len(joins)


# ----------------------------------------------------- passages and exchanges

def two_passages(rec, words):
    """Two separate 12-word runs, each inside a paragraph, at most NEAR apart."""
    starts, begin = [], 0
    for end in rec["ends"]:
        run = 0
        for i in range(begin, end):
            run = run + 1 if rec["ids"][i] in words else 0
            if run >= LENGTH:
                starts.append(i - LENGTH + 1)
        begin = end
    if not starts:
        return None
    first = starts[digest("first|" + rec["pin"]) % len(starts)]
    near = [g for g in starts if LENGTH <= abs(g - first) <= NEAR]
    if not near:
        return None
    return first, near[digest("second|" + rec["pin"]) % len(near)]


def surroundings(rec, start, words):
    ids = rec["ids"]
    around = ids[max(0, start - CONTEXT):start] + ids[start + LENGTH:
                                                      start + LENGTH + CONTEXT]
    return {w for w in around if w in words}


def likeness(a, b, rare):
    """Cosine of two word sets, rare words weighing more."""
    shared = math.fsum(rare[w] for w in a["topic"] & b["topic"])
    size = math.sqrt(a["norm"] * b["norm"])
    return shared / size if size else 0.0


def match_by_topic(works, rare, counts):
    """Pair each work with the unused work whose surrounding vocabulary is closest."""
    free, pairs = list(works), []
    while len(free) > 1:
        one = free.pop(0)
        alike = [likeness(one, other, rare) for other in free]
        allowed = [(v, -k) for k, v in enumerate(alike) if v <= COPY]
        counts["possible_copies_not_paired"] += len(alike) - len(allowed)
        if not allowed:
            counts["works_without_a_partner"] += 1
            continue
        best, k = max(allowed)
        pairs.append((one, free.pop(-k), best, alike[0]))
    return pairs


def exchange(kind, rec, o1, e1, o2, e2, counts):
    """Two openings and two endings: kept 1-1 and 2-2, exchanged 1-2 and 2-1."""
    def text(half):
        return tuple(half[0]["ids"][half[1]:half[1] + HALF])

    if text(o1) == text(o2) or text(e1) == text(e2):
        counts[kind + "_dropped_identical_half"] += 1
        return None
    joins = ((o1, e1), (o2, e2), (o1, e2), (o2, e1))
    return {"kind": kind, "panel": rec["panel"], "lang": rec["lang"],
            "split": rec["split"], "joins": joins,
            "ids": [text(o) + text(e) for o, e in joins], "scores": {}}


def written_in(run, recs):
    for r in recs:
        ids = r["ids"]
        if run in zip(ids, ids[1:], ids[2:], ids[3:]):
            return True
    return False


def place(rec, g):
    p = bisect_right(rec["ends"], g)
    return "%s.%d.%d" % (rec["pin"], p + 1, g - (rec["ends"][p - 1] if p else 0) + 1)


# ------------------------------------------------------------------ statistics

def outcome(difference):
    d = round(difference, 9)
    return 1.0 if d > 0 else 0.0 if d < 0 else 0.5


def wilson(rate, n):
    if not n:
        return [None, None]
    d = 1 + Z * Z / n
    centre = (rate + Z * Z / (2 * n)) / d
    half = Z * math.sqrt(rate * (1 - rate) / n + Z * Z / (4 * n * n)) / d
    return [short(max(0.0, centre - half)), short(min(1.0, centre + half))]


def rate(values):
    n = len(values)
    m = math.fsum(values) / n if n else None
    return {"rate": short(m), "interval": wilson(m, n)}


def auc(high, low):
    """Chance that one kept join outscores one exchanged join, ties half."""
    if not high or not low:
        return None
    low = sorted(low)
    below = sum(bisect_left(low, v) + bisect_right(low, v) for v in high) / 2
    return short(below / (len(high) * len(low)))


def sign_p(ahead, behind):
    m = ahead + behind
    if not m:
        return 1.0
    ways = tail = 1
    for i in range(min(ahead, behind)):
        ways = ways * (m - i) // (i + 1)
        tail += ways
    return min(2 * tail, 2 ** m) / 2 ** m


def contrast(scores):
    k1, k2, x1, x2 = scores
    return outcome((k1 + k2) - (x1 + x2))


def summary(units, name):
    results = [contrast(u["scores"][name]) for u in units]
    choice, kept, moved = [], [], []
    for u in units:
        k1, k2, x1, x2 = u["scores"][name]
        choice.append((outcome(k1 - x1) + outcome(k2 - x2)) / 2)
        kept += [k1, k2]
        moved += [x1, x2]
    out = {"ahead": results.count(1.0), "behind": results.count(0.0),
           "tied": results.count(0.5), "exchange": rate(results),
           "same_opening": rate(choice), "single_join_auc": auc(kept, moved)}
    if name != "support" and kept:
        out["above_zero"] = {"kept": short(sum(v > 0 for v in kept) / len(kept)),
                             "exchanged": short(sum(v > 0 for v in moved) / len(moved))}
    return out


def gain(units):
    """Join minus support in the exchange outcome, unit by unit."""
    d = [contrast(u["scores"]["join"]) - contrast(u["scores"]["support"])
         for u in units]
    n = len(d)
    if n < 2:
        return {"mean": None, "interval": [None, None]}
    m = math.fsum(d) / n
    half = Z * math.sqrt(math.fsum((v - m) ** 2 for v in d) / (n - 1) / n)
    return {"mean": short(m), "interval": [short(m - half), short(m + half)]}


def rows():
    """Every row that will be shown, fixed here."""
    def main_and(test):
        return lambda u: u["panel"] in MAIN and test(u)

    yield "all", main_and(lambda u: True)
    for s in TEST:
        yield "split " + s, main_and(lambda u, s=s: u["split"] == s)
    yield "not copied", main_and(lambda u: not u["copied"])
    yield "unfamiliar", main_and(lambda u: not u["pair_seen"])
    for g in LANGS:
        yield "unfamiliar " + g, main_and(
            lambda u, g=g: u["lang"] == g and not u["pair_seen"])
    for p in PANELS:
        for g in LANGS:
            yield p + " " + g, lambda u, p=p, g=g: u["panel"] == p and u["lang"] == g


# ------------------------------------------------------------- worked checks

def self_check():
    """Small invented cases with answers worked out by hand."""
    def expect(ok, what):
        if not ok:
            stop("self-check failed: " + what)

    expect(abs(attraction(30, 2000, 3000, 1000000) - 1.157453) < 1e-6, "log(35/11)")
    expect(abs(attraction(0, 2000, 3000, 1000000) + 0.788457) < 1e-6, "log(5/11)")
    expect(attraction(0, 0, 0, 0) == 0, "an unseen form is neutral")
    expect((shape("والكتاب"), shape("كتابهم"), shape("قال"))
           == ("وال-ب", "ك-هم", "ق-ل"), "word forms")
    # Openings worth 1 and 2 and endings worth 10 and 20, with no interaction.
    expect(contrast((11, 22, 21, 12)) == 0.5, "values of halves alone cancel")
    found = {(2, 3, 4): {"x", "y"}, (1, 2, 3): {"x"}}
    expect(phrase_support((1, 2, 3, 4, 5), found) == 2, "phrase support")
    toy = [{"family": f, "lang": "ar", "panel": "BH", "ends": [len(i)],
            "ids": array("i", i)} for f, i in (("x", [1, 2, 1, 2]), ("y", [1, 2]))]
    model = fit(toy, "ar", PANELS, {1: 0, 2: 1}, 2)
    seen, _, _, total = model["tables"][1]
    key = model["code"][1] * model["size"] + model["code"][2]
    expect((seen[key], total) == (2, 3), "a repeated pair counts once per family")
    expect(auc([2, 1], [1, 0]) == 0.875, "ties count half")
    expect(sign_p(6, 0) == 0.03125, "sign test")


# ------------------------------------------------------------------ main

def main(argv):
    if len(argv) != 3:
        stop("usage: python3 -B detect.py RAW OUT")
    raw, out = Path(argv[1]), Path(argv[2])
    inputs = ("records.csv", "records.tsv", "forms-index.tsv")
    for name in inputs:
        if not (raw / name).is_file():
            stop("missing input %s" % (raw / name))
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        stop("OUT must be new or empty")
    gc.disable()                   # millions of short-lived tuples, no cycles
    self_check()

    counts = Counter()
    records = read_records(raw, counts)
    words = read_words(raw / "forms-index.tsv")
    names, shape_code = {}, {}
    for w, text in words.items():
        shape_code[w] = names.setdefault(shape(text), len(names))
    counts["word_shapes"] = len(names)
    clock("read %d records" % len(records))

    reference = [r for r in records if r["split"] in REFERENCE]
    held = {r["family"] for r in reference}
    counts["reference_families"] = len(held)
    strata = defaultdict(list)
    for r in records:
        if (r["split"] in TEST and r["pin"] == r["family"]
                and r["lang"] in LANGS and r["panel"] in PANELS):
            if r["family"] in held:
                counts["test_works_dropped_family_in_reference"] += 1
            else:
                strata[(r["panel"], r["lang"], r["split"])].append(r)

    # Draw passages and exchange endings. No score is looked at here.
    units, alike = [], []
    for lang in LANGS:
        families = grouped(reference, lang, PANELS)
        spread, rare = family_spread(families), {}
        for key in sorted(k for k in strata if k[1] == lang):
            works = []
            for rec in sorted(strata[key], key=lambda r: (digest("draw|" + r["pin"]),
                                                          r["pin"])):
                if len(works) == MAX_WORKS:
                    break
                picked = two_passages(rec, words)
                if picked is None:
                    counts["works_without_two_passages"] += 1
                    continue
                topic = surroundings(rec, picked[0], words)
                for w in topic:
                    if w not in rare:
                        rare[w] = math.log((len(families) + 1) / (spread[w] + 1)) ** 2
                works.append({"rec": rec, "first": picked[0], "early": min(picked),
                              "late": max(picked), "topic": topic,
                              "norm": math.fsum(rare[w] for w in topic)})
            for w in works:
                r, a, b = w["rec"], w["early"], w["late"]
                units.append(exchange("within", r, (r, a), (r, a + HALF),
                                      (r, b), (r, b + HALF), counts))
            for f, g, best, plain in match_by_topic(works, rare, counts):
                r, q = f["rec"], g["rec"]
                units.append(exchange(
                    "across", r, (r, f["first"]), (r, f["first"] + HALF),
                    (q, g["first"]), (q, g["first"] + HALF), counts))
                units.append(exchange(
                    "same_work_only", r, (r, f["early"]), (r, f["late"] + HALF),
                    (q, g["early"]), (q, g["late"] + HALF), counts))
                if key[0] in MAIN:
                    alike.append((best, plain))
    units = [u for u in units if u]
    if not any(u["panel"] in MAIN and u["kind"] == "within" for u in units):
        stop("no usable work by either author in the test splits")
    clock("drew %d exchanges" % len(units))

    # Baseline, and whether the wording at any join is already in the reference.
    wanted = {2: set(), 3: set(), HALF: set()}
    for u in units:
        for ids in u["ids"]:
            wanted[2].add(ids[HALF - 1:HALF + 1])
            wanted[3].update(ids[s:s + 3] for s in range(LENGTH - 2))
            wanted[HALF].add(ids[HALF // 2:HALF // 2 + HALF])
    found = scan(reference, wanted)
    for u in units:
        u["scores"]["support"] = [phrase_support(ids, found) for ids in u["ids"]]
        u["seen"] = [ids[HALF - 1:HALF + 1] in found for ids in u["ids"]]
        u["pair_seen"] = any(u["seen"])
        u["copied"] = any(ids[HALF // 2:HALF // 2 + HALF] in found for ids in u["ids"])
        if u["panel"] in MAIN:
            counts[u["kind"] + "_with_a_familiar_pair"] += u["pair_seen"]
            counts[u["kind"] + "_with_a_copied_six_word_run"] += u["copied"]
            if u["kind"] != "same_work_only":
                counts[u["kind"] + "_exchanged_join_also_written"] += any(
                    written_in(u["ids"][k][HALF - 2:HALF + 2],
                               [half[0] for half in u["joins"][k]]) for k in (2, 3))
    found = wanted = None
    clock("scored phrase support")

    # The measure: once with every author, once without the author being tested.
    models = []
    for lang in LANGS:
        for left_out in (None,) + PANELS:
            group = [u for u in units if u["lang"] == lang
                     and left_out in (None, u["panel"])]
            if not group:
                continue
            panels = [p for p in PANELS if p != left_out]
            model = fit(reference, lang, panels, shape_code, len(names))
            name = "join" if left_out is None else "join_other_authors"
            for u in group:
                u["scores"][name] = [join_fit(model, ids) for ids in u["ids"]]
            models.append({"lang": lang, "authors": panels,
                           "families": model["families"],
                           "adjacent_pairs": model["tables"][1][3]})
            model = None
            clock("fitted %s from %s" % (lang, " ".join(panels)))

    tables = {}
    for kind in KINDS:
        tables[kind] = {}
        for name, test in rows():
            group = [u for u in units if u["kind"] == kind and test(u)]
            cell = {"units": len(group), "too_few": len(group) < MIN_UNITS}
            for measure in MEASURES:
                cell[measure] = summary(group, measure)
            cell["join_minus_support"] = gain(group)
            tables[kind][name] = cell

    primary = tables["within"]["all"]
    p = sign_p(primary["join"]["ahead"], primary["join"]["behind"])
    if primary["too_few"]:
        answer = "too few works"
    elif p >= 0.05:
        answer = "not shown"
    else:
        answer = ("written joins score higher"
                  if primary["join"]["ahead"] > primary["join"]["behind"]
                  else "written joins score lower")
    order = [outcome(u["scores"]["join"][2] - u["scores"]["join"][3])
             for u in units if u["kind"] == "within" and u["panel"] in MAIN]

    result = {
        "note": "Fit of neighbouring word forms. Not a judgment of sense or intention.",
        "test": {"comparison": "within, BH and BB, splits 1 and 3 together",
                 "works": primary["units"], "ahead": primary["join"]["ahead"],
                 "behind": primary["join"]["behind"], "tied": primary["join"]["tied"],
                 "exact_two_sided_sign_p": "%.4g" % p, "answer": answer},
        "tables": tables,
        "text_order": dict(rate(order), works=len(order), meaning=(
            "how often the exchanged join running forward in the text outscores "
            "the one running backward")),
        "topic_matching": {
            "pairs": len(alike),
            "mean_likeness_matched": short(
                math.fsum(a for a, _ in alike) / len(alike)) if alike else None,
            "mean_likeness_unmatched": short(
                math.fsum(b for _, b in alike) / len(alike)) if alike else None},
        "models": models,
        "counts": dict(sorted(counts.items())),
        "settings": {
            "salt": SALT, "reference_splits": REFERENCE, "test_splits": TEST,
            "half": HALF, "near": NEAR, "context": CONTEXT, "copy": COPY,
            "max_works": MAX_WORKS, "frequent": FREQUENT, "added": ADDED,
            "openings": OPENINGS, "endings": ENDINGS,
            "support_families": MIN_FAMILIES, "min_units": MIN_UNITS},
        "inputs_sha256": {name: file_sha256(raw / name) for name in inputs}}

    out.mkdir(parents=True, exist_ok=True)
    with (out / "detect.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
        f.write("\n")
    with (out / "joins.tsv").open("x", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(("comparison", "unit", "author", "lang", "split", "arm",
                           "opening", "ending", "pair_in_reference") + MEASURES) + "\n")
        for n, u in enumerate(units, 1):
            for k, (o, e) in enumerate(u["joins"]):
                f.write("\t".join(
                    [u["kind"], str(n), u["panel"], u["lang"], u["split"],
                     "kept" if k < 2 else "exchanged", place(*o), place(*e),
                     str(int(u["seen"][k]))]
                    + ["%.6g" % u["scores"][m][k] for m in MEASURES]) + "\n")

    print("\nTEST within, BH and BB: %s (%d ahead, %d behind, %d tied, p=%s)" % (
        answer, primary["join"]["ahead"], primary["join"]["behind"],
        primary["join"]["tied"], result["test"]["exact_two_sided_sign_p"]))
    print("Exchange rate, 0.5 is no information. Single = AUC of one join alone.")
    print("%-15s %-14s %6s %7s %7s %7s %8s %8s" % (
        "comparison", "row", "units", "join", "others", "support", "single", "s.supp"))
    for kind in KINDS:
        for name, cell in tables[kind].items():
            show = [cell[m]["exchange"]["rate"] for m in MEASURES]
            show += [cell[m]["single_join_auc"] for m in ("join", "support")]
            print("%-15s %-14s %6d %7s %7s %7s %8s %8s%s" % (
                (kind, name, cell["units"])
                + tuple("-" if v is None else "%.3f" % v for v in show)
                + ("  too few" if cell["too_few"] else "",)))
    if resource:
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print("peak memory %.0f MB" % (
            peak / (1 << 20) if sys.platform == "darwin" else peak / 1024))
    print("CPU seconds %.0f. Wrote detect.json and joins.tsv." % time.process_time())


if __name__ == "__main__":
    main(sys.argv)
