#!/usr/bin/env python3
"""Which orders of four intact pieces are supported by phrases found in other works?

    python3 -B audit.py RAW OUT

Compares unbroken passages from works outside the reference with sets made by
exchanging the same pieces among works. The plan and its limits are in design.md.
Output contains coordinates and counts, no words. Support by a repeated phrase is
not a judgment that a join is grammatical. Python 3.9 standard library only.
"""
import csv
import hashlib
import json
import math
import sys
from array import array
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

# Fixed before any run. Change SALT if any setting is changed.
SALT = "joincontrol/orders/v1"
REFERENCE = ("0", "2", "4")
TEST = ("1", "3")
PANELS = ("BH", "BB", "AB")
LANGS = ("ar", "fa")
K = 4                    # words in a piece
OPEN = 4                 # pieces whose 24 orders are compared
PIECES = 6               # opening plus two later pieces; also works in a block
LENGTH = K * PIECES
MAX_PIECE_FAMILIES = 3   # a piece in more reference families is called common
COPY = 3                 # words on each side of a join in the copied-join check
MIN_FAMILIES = 2         # reference families needed to support a crossing phrase
SHAPES = {2: ((1, 1),), 3: ((1, 2), (2, 1)), 4: ((1, 3), (2, 2), (3, 1))}
PRIMARY = 3              # crossing phrase of at least three words
MIN_BLOCKS = 20          # fewer blocks are described without a decision
ARMS = ("written", "exchanged")

ORDERS = list(permutations(range(OPEN)))
JOINS = {o: tuple(zip(o, o[1:])) for o in ORDERS}
FIXED = ORDERS[0]
DISJOINT = [o for o in ORDERS if not set(JOINS[o]) & set(JOINS[FIXED])]
DIRECTED = [(a, b) for a in range(OPEN) for b in range(OPEN) if a != b]
LATER = [(s, s + 1) for s in range(OPEN - 1, PIECES - 1)]
FOUR = ((0, 1, 2, 3), (1, 3, 0, 2), (3, 2, 1, 0), (2, 0, 3, 1))


def stop(message):
    raise SystemExit("audit.py: " + message)


def digest(text):
    data = (SALT + "|" + text).encode("utf-8")
    return int.from_bytes(hashlib.sha256(data).digest(), "big")


def file_sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


def check_arithmetic():
    """Confirm the counts of shared joins stated in design.md."""
    uses = Counter(j for o in ORDERS for j in JOINS[o])
    shared = Counter(len(set(JOINS[o]) & set(JOINS[FIXED])) for o in ORDERS)
    if len(uses) != 12 or set(uses.values()) != {6}:
        stop("each directed join should occur in six orders")
    if dict(shared) != {3: 1, 2: 3, 1: 9, 0: 11}:
        stop("unexpected overlap between orders")
    if sorted(j for o in FOUR for j in JOINS[o]) != sorted(DIRECTED):
        stop("the four reading orders should use each directed join once")


def graphs_with_an_order():
    """Of the graphs with e of 12 joins present, how many allow a full order?"""
    bit = {j: 1 << i for i, j in enumerate(DIRECTED)}
    masks = [sum(bit[j] for j in JOINS[o]) for o in ORDERS]
    counts = [0] * 13
    for graph in range(1 << 12):
        if any((graph & m) == m for m in masks):
            counts[bin(graph).count("1")] += 1
    return counts


# ---------------------------------------------------------------- input

def load_meta(path):
    with path.open(encoding="utf-8", newline="") as f:
        return {r["pin"]: (r["family"], r["lang"], r["split"], r["panel"])
                for r in csv.DictReader(f)}


def load_known(path):
    known = set()
    with path.open(encoding="utf-8") as f:
        for line in f:
            first = line.split("\t", 1)[0].strip()
            if first:
                known.add(int(first))
    return known


def load_records(path, meta, stats):
    records = []
    split_of = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            stats["records_read"] += 1
            try:
                pin, family, lang, split = t[:4]
                n = int(t[4])
                ends = [int(x) for x in t[5:5 + n]]
                total = int(t[5 + n])
                ids = array("i", map(int, t[6 + n:]))
            except (ValueError, IndexError):
                stats["records_malformed"] += 1
                continue
            last = ends[-1] if ends else 0
            if (len(ends) != n or len(ids) != total or last != total
                    or any(b < a for a, b in zip(ends, ends[1:]))):
                stats["records_malformed"] += 1
                continue
            m = meta.get(pin)
            if m is None:
                stats["records_not_in_csv"] += 1
            elif m[:3] != (family, lang, split):
                stats["records_files_disagree"] += 1
                continue
            if split_of.setdefault(family, split) != split:
                stop("family %s occurs in two splits" % family)
            records.append({"pin": pin, "family": family, "lang": lang,
                            "split": split, "panel": m[3] if m else "?",
                            "ends": ends, "ids": ids})
    return records


# ------------------------------------------------------- passages and phrases

def draw_passage(rec, known):
    """One digest-chosen run of 24 indexed words inside a paragraph, or None."""
    ids = rec["ids"]
    starts = []
    begin = 0
    for paragraph, end in enumerate(rec["ends"], 1):
        run = 0
        for i in range(begin, end):
            run = run + 1 if ids[i] in known else 0
            if run >= LENGTH:
                at = i - LENGTH + 1
                starts.append((paragraph, at - begin, at))
        begin = end
    if not starts:
        return None
    paragraph, offset, at = starts[digest("passage|" + rec["pin"]) % len(starts)]
    words = tuple(ids[at:at + LENGTH])
    return {"pin": rec["pin"], "split": rec["split"], "lang": rec["lang"],
            "panel": rec["panel"], "paragraph": paragraph, "word": offset + 1,
            "pieces": tuple(words[i:i + K] for i in range(0, LENGTH, K))}


def families_with(reference, wanted, cap):
    """Map each wanted word sequence found within a paragraph to <= cap families."""
    lengths = sorted({len(g) for g in wanted})
    found = {}
    for rec in reference:
        begin = 0
        for end in rec["ends"]:
            part = rec["ids"][begin:end]
            begin = end
            for n in lengths:
                if len(part) < n:
                    break
                for g in zip(*(part[i:] for i in range(n))):
                    if g in wanted:
                        families = found.setdefault(g, set())
                        if len(families) < cap:
                            families.add(rec["family"])
    return found


def copy_window(left, right):
    return left[-COPY:] + right[:COPY]


def crossing(left, right, level):
    return [left[-i:] + right[:j] for i, j in SHAPES[level]]


def keep_passages(passages, reference, stats):
    """Drop common pieces, copied joins and pieces shared by two sampled works."""
    wanted = set()
    for p in passages:
        wanted.update(p["pieces"])
        wanted.update(copy_window(a, b) for a, b in zip(p["pieces"], p["pieces"][1:]))
    found = families_with(reference, wanted, MAX_PIECE_FAMILIES + 1)
    kept, used = [], set()
    for p in sorted(passages, key=lambda q: (digest("keep|" + q["pin"]), q["pin"])):
        x = p["pieces"]
        if len(set(x)) < PIECES:
            stats["dropped_repeated_piece"] += 1
        elif any(len(found.get(g, ())) > MAX_PIECE_FAMILIES for g in x):
            stats["dropped_common_piece"] += 1
        elif any(copy_window(a, b) in found for a, b in zip(x, x[1:])):
            stats["dropped_copied_join"] += 1
        elif any(g in used for g in x):
            stats["dropped_shared_piece"] += 1
        else:
            used.update(x)
            kept.append(p)
    return kept


def make_sets(passages, stats):
    """Blocks of six works. Both arms contain exactly the same pieces and slots."""
    strata = defaultdict(list)
    for p in passages:
        strata[(p["split"], p["lang"], p["panel"])].append(p)
    rows = []
    for (split, lang, panel), group in sorted(strata.items()):
        group.sort(key=lambda q: (digest("block|" + q["pin"]), q["pin"]))
        full = len(group) // PIECES
        stats["blocks"] += full
        stats["passages_left_over"] += len(group) - full * PIECES
        for b in range(full):
            block = group[b * PIECES:(b + 1) * PIECES]
            for arm in ARMS:
                step = 0 if arm == "written" else 1
                for j in range(PIECES):
                    source = [block[(j + step * s) % PIECES] for s in range(PIECES)]
                    rows.append({
                        "block": "%s-%s-%s-%03d" % (split, lang, panel, b + 1),
                        "split": split, "lang": lang, "panel": panel,
                        "arm": arm, "number": j + 1,
                        "pieces": [q["pieces"][s] for s, q in enumerate(source)],
                        "places": ["%s.%d.%d" % (q["pin"], q["paragraph"],
                                                 q["word"] + s * K)
                                   for s, q in enumerate(source)]})
    return rows


# ---------------------------------------------------------------- measures

def measure(rows, reference, stats):
    wanted = set()
    for r in rows:
        x = r["pieces"]
        for a, b in DIRECTED + LATER:
            for level in SHAPES:
                wanted.update(crossing(x[a], x[b], level))
        wanted.update(copy_window(a, b) for a, b in zip(x, x[1:]))
    stats["phrases_sought"] = len(wanted)
    found = families_with(reference, wanted, MIN_FAMILIES)

    for r in rows:
        x = r["pieces"]
        if r["arm"] == "exchanged":
            stats["exchanged_joins_copied"] += sum(
                copy_window(a, b) in found for a, b in zip(x, x[1:]))
        strength = {}
        for a, b in DIRECTED + LATER:
            strength[(a, b)] = max(
                [level for level in SHAPES
                 if any(len(found.get(g, ())) >= MIN_FAMILIES
                        for g in crossing(x[a], x[b], level))] or [0])
        r["strength"] = strength
        r["profile"] = tuple(strength[j] for j in JOINS[FIXED])
        scores = {o: sum(strength[j] for j in JOINS[o]) for o in ORDERS}
        best = max(scores.values())
        tied = sum(s == best for s in scores.values())
        r["top_share"] = 1.0 / tied if scores[FIXED] == best else 0.0
        r["levels"] = {}
        for level in SHAPES:
            ok = {j: s >= level for j, s in strength.items()}
            full = {o for o in ORDERS if all(ok[j] for j in JOINS[o])}
            r["levels"][level] = {
                "joins": sum(ok[j] for j in DIRECTED),
                "orders": len(full),
                "fixed": FIXED in full,
                "disjoint": sum(o in full for o in DISJOINT),
                "each": [ok[j] for j in JOINS[FIXED]],
                "later": all(ok[j] for j in LATER)}


def rounded(x):
    return None if x is None else round(x, 6)


def describe(cells, graph_counts):
    n = len(cells)
    p = sum(c["joins"] for c in cells) / (12 * n)
    totals = [c["orders"] for c in cells]
    mean = sum(totals) / n
    rate = mean / 24
    spread = sum((t - mean) ** 2 for t in totals) / n
    effective = 576 * rate * (1 - rate) / spread if spread > 0 else None
    each = [sum(c["each"][i] for c in cells) / n for i in range(OPEN - 1)]
    placed = sum(c["joins"] * (c["joins"] - 1) * (c["joins"] - 2) for c in cells)
    chance_any = sum(g * p ** e * (1 - p) ** (12 - e)
                     for e, g in enumerate(graph_counts))
    return {
        "sets": n,
        "fixed_order_supported": sum(c["fixed"] for c in cells),
        "some_order_supported": sum(t > 0 for t in totals),
        "supported_orders_histogram": {
            str(k): v for k, v in sorted(Counter(totals).items())},
        "supported_orders_mean": rounded(mean),
        "mean_if_joins_independent_at_pooled_rate": rounded(24 * p ** 3),
        "mean_if_each_sets_joins_placed_at_random": rounded(placed / 55 / n),
        "some_order_rate_if_joins_independent": rounded(chance_any),
        "directed_join_rate": rounded(p),
        "independent_orders_equivalent_to_24": rounded(effective),
        "fixed_join_rates": [rounded(e) for e in each],
        "product_of_fixed_join_rates": rounded(each[0] * each[1] * each[2]),
        "both_later_joins_supported": sum(c["later"] for c in cells),
        "fixed_order_and_later_supported": sum(
            c["fixed"] and c["later"] for c in cells)}


def interval(values):
    """Block mean, normal 95 percent interval and exact two-sided sign test."""
    n = len(values)
    up = sum(v > 0 for v in values)
    down = sum(v < 0 for v in values)
    out = {"blocks": n, "mean": None, "low": None, "high": None,
           "blocks_up": up, "blocks_down": down, "sign_p": None}
    if n:
        mean = sum(values) / n
        out["mean"] = rounded(mean)
        if n > 1:
            var = sum((v - mean) ** 2 for v in values) / (n - 1)
            half = 1.96 * math.sqrt(var / n)
            out["low"], out["high"] = rounded(mean - half), rounded(mean + half)
    if up + down:
        m = up + down
        tail = sum(math.comb(m, i) for i in range(min(up, down) + 1))
        out["sign_p"] = rounded(min(1.0, 2 * tail / 2 ** m))
    return out


def paired(rows, level):
    blocks = defaultdict(lambda: {arm: [] for arm in ARMS})
    for r in rows:
        blocks[r["block"]][r["arm"]].append(r["levels"][level])
    fixed, search, own = [], [], []
    for b in blocks.values():
        w, x = b["written"], b["exchanged"]
        base = sum(c["fixed"] for c in w)
        fixed.append((base - sum(c["fixed"] for c in x)) / PIECES)
        search.append((base - sum(c["orders"] > 0 for c in x)) / PIECES)
        own.append((base - sum(c["disjoint"] for c in w) / len(DISJOINT)) / PIECES)
    return {"written_minus_exchanged_fixed_order": interval(fixed),
            "written_minus_exchanged_best_of_24": interval(search),
            "written_minus_its_11_disjoint_orders": interval(own)}


def same_support(rows):
    """Pairs in the two arms with equal support at each fixed opening join."""
    seen = {arm: Counter() for arm in ARMS}
    for r in rows:
        seen[r["arm"]][(r["panel"], r["lang"]) + r["profile"]] += 1
    common = seen["written"] & seen["exchanged"]
    return {"pairs_at_most": sum(common.values()),
            "pairs_at_most_with_no_crossing_phrase": sum(
                c for k, c in common.items() if k[2:] == (0, 0, 0))}


def report_group(rows, graph_counts):
    out = {"levels": {}, "same_support": same_support(rows)}
    for arm in ARMS:
        shares = [r["top_share"] for r in rows if r["arm"] == arm]
        out["fixed_order_top_share_" + arm] = (
            rounded(sum(shares) / len(shares)) if shares else None)
    for level in SHAPES:
        cell = {"paired": paired(rows, level)}
        for arm in ARMS:
            cells = [r["levels"][level] for r in rows if r["arm"] == arm]
            cell[arm] = describe(cells, graph_counts) if cells else None
        out["levels"][str(level)] = cell
    return out


def decision(groups, name):
    """True only if the interval is above zero in both test splits."""
    cells = [groups[s]["BH+BB"]["levels"][str(PRIMARY)]["paired"][name]
             for s in TEST]
    if any(c["blocks"] < MIN_BLOCKS for c in cells):
        return None
    return all(c["low"] > 0 for c in cells)


# ---------------------------------------------------------------- main

def main(argv):
    if len(argv) != 3:
        stop("usage: python3 -B audit.py RAW OUT")
    raw, out = Path(argv[1]), Path(argv[2])
    inputs = [raw / n for n in ("records.csv", "records.tsv", "forms-index.tsv")]
    for path in inputs:
        if not path.is_file():
            stop("missing input %s" % path)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        stop("OUT must be new or empty")
    out.mkdir(parents=True, exist_ok=True)

    check_arithmetic()
    graph_counts = graphs_with_an_order()
    stats = Counter()
    records = load_records(inputs[1], load_meta(inputs[0]), stats)
    known = load_known(inputs[2])
    reference = [r for r in records if r["split"] in REFERENCE]
    works = [r for r in records if r["split"] in TEST and r["pin"] == r["family"]
             and r["lang"] in LANGS and r["panel"] in PANELS]
    stats["reference_records"] = len(reference)
    stats["reference_families"] = len({r["family"] for r in reference})
    stats["reference_words"] = sum(len(r["ids"]) for r in reference)
    stats["test_works"] = len(works)

    drawn = [p for p in (draw_passage(r, known) for r in works) if p]
    stats["passages_drawn"] = len(drawn)
    kept = keep_passages(drawn, reference, stats)
    stats["passages_kept"] = len(kept)
    rows = make_sets(kept, stats)
    measure(rows, reference, stats)

    groups = {}
    for split in TEST:
        here = [r for r in rows if r["split"] == split]
        groups[split] = {"BH+BB": report_group(
            [r for r in here if r["panel"] in ("BH", "BB")], graph_counts)}
        for panel in PANELS:
            for lang in LANGS:
                groups[split]["%s %s" % (panel, lang)] = report_group(
                    [r for r in here if r["panel"] == panel and r["lang"] == lang],
                    graph_counts)

    order = DIRECTED + LATER
    with (out / "sets.tsv").open("x", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(["block", "arm", "set"]
                          + ["piece%d" % (s + 1) for s in range(PIECES)]
                          + ["join%d%d" % (a + 1, b + 1) for a, b in order]
                          + ["supported_orders", "fixed_top_share"]) + "\n")
        for r in rows:
            f.write("\t".join([r["block"], r["arm"], str(r["number"])]
                              + r["places"]
                              + [str(r["strength"][j]) for j in order]
                              + [str(r["levels"][PRIMARY]["orders"]),
                                 "%.6f" % r["top_share"]]) + "\n")

    report = {
        "note": "Phrase support only. No reading or grammatical judgment. See design.md.",
        "settings": {
            "salt": SALT, "reference_splits": REFERENCE, "test_splits": TEST,
            "words_per_piece": K, "opening_pieces": OPEN, "all_pieces": PIECES,
            "max_piece_families": MAX_PIECE_FAMILIES, "copy_words_each_side": COPY,
            "min_families": MIN_FAMILIES, "primary_phrase_words": PRIMARY,
            "min_blocks": MIN_BLOCKS},
        "inputs_sha256": {p.name: file_sha256(p) for p in inputs},
        "counts": dict(sorted(stats.items())),
        "chance_top_share": rounded(1 / 24),
        "primary_written_above_exchanged_in_both_splits":
            decision(groups, "written_minus_exchanged_fixed_order"),
        "secondary_written_above_best_of_24_in_both_splits":
            decision(groups, "written_minus_exchanged_best_of_24"),
        "splits": groups}
    with (out / "audit.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=1)
        f.write("\n")

    print("passages kept %d of %d, blocks %d"
          % (stats["passages_kept"], stats["passages_drawn"], stats["blocks"]))
    for split in TEST:
        cell = groups[split]["BH+BB"]["levels"][str(PRIMARY)]
        for arm in ARMS:
            c = cell[arm]
            if c:
                print("split %s %-9s sets %d, fixed order %d, any of 24 orders %d"
                      % (split, arm, c["sets"], c["fixed_order_supported"],
                         c["some_order_supported"]))
        print("  paired difference",
              cell["paired"]["written_minus_exchanged_fixed_order"])


if __name__ == "__main__":
    main(sys.argv)
