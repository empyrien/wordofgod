#!/usr/bin/env python3
"""How far do the audit's main numbers move when repeated wording is removed?

    python3 -B sensitivity.py RAW OUT

Reads records.csv, records.tsv and forms-index.tsv from RAW. The definitions and
their limits are in sensitivity.md. Written before any result was seen.

A bridge is a passage of 20 words or more found in two catalogue families, exact
or near, as in membership.py. Five versions of the main comparison are made with
audit.py's own functions:

  audit            the published rules, built again
  local_sets       without the blocks that hold a work sharing a passage with
                   another work in the sets; all other blocks unchanged
  local_words      the same sets; repeated words are also hidden in the reference
  disjoint_works   built again from test works whose whole text group lies in
                   their own split, one work for each group
  disjoint_groups  the same sets; a text group counts once as support

A text group is a set of families connected by bridges, directly or in a chain.
Output has positions and counts, no words. Python 3.9 standard library only.
"""
import csv
import math
import random
import statistics
import sys
import time
from array import array
from collections import Counter, defaultdict
from pathlib import Path

import membership
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'phrase-joins'))
import audit

SALT = "sensitivity/v1"
DRAWS = 1000                             # random selections for disjoint_works
MAIN = ("BH", "BB")                      # panels in the main result
LEVEL = audit.PRIMARY                    # crossing phrase of at least three words
LONG = membership.LONG                   # 20 words
SIX = audit.PIECES
OPENING = audit.OPEN - 1                 # joins in the fixed opening order
HIDDEN = -1                              # stands for a repeated word
MEMORY_MB = 1500
INPUTS = ("records.csv", "records.tsv", "forms-index.tsv")
OUTPUTS = ("numbers.csv", "yardstick.csv", "works.csv", "summary.csv")
VARIANTS = ("audit", "local_sets", "local_words", "disjoint_works", "disjoint_groups")
FIXED = "written_minus_exchanged_fixed_order"
BEST = "written_minus_exchanged_best_of_24"

# Items noted by membership.load that should be 0.
ZERO = ("records_where_the_two_files_differ", "word_ids_missing_from_index",
        "families_whose_split_is_not_the_expected_hash")


def stop(message):
    raise SystemExit("sensitivity.py: " + message)


# -------------------------------------------------------------- small helpers

def pin_of(place):
    return place.rsplit(".", 2)[0]


def position(by_pin, place):
    """Record, and place in the full word list, for a pin.paragraph.word label."""
    pin, paragraph, word = place.rsplit(".", 2)
    r, paragraph = by_pin[pin], int(paragraph)
    begin = r.ends[paragraph - 2] if paragraph > 1 else 0
    return r, r.start + begin + int(word) - 1


def supported(row):
    """Do all three joins of the fixed opening order have support?"""
    return row["levels"][LEVEL]["fixed"]


def written(rows):
    return [r for r in rows if r["arm"] == "written"]


def main_panels(rows):
    return [r for r in rows if r["panel"] in MAIN]


def copies(rows):
    """audit.measure replaces the results in a row, so give it new rows."""
    return [dict(r) for r in rows]


# ------------------------------------------------------- bridges and text groups

def find_bridges(raw, note):
    """Passages exactly as membership.py finds them."""
    words, recs = membership.load(raw, note)
    cover = membership.Cover(len(words))
    exact = membership.repeated(words, recs, LONG, None)
    links, _ = membership.exact_passages(recs, exact, cover)
    note("check", "exact_passages_that_differ_on_rereading",
         sum(words[x[2]:x[3]] != words[x[5]:x[6]] for x in links), 0)
    seeds = membership.repeated(words, recs, membership.SEED, membership.SEED_FAMILIES)
    found, cap, _, skipped = membership.near_chains(recs, seeds)
    del seeds
    near, near_pairs = membership.near_passages(recs, found, cover)
    note("bridges", "near_occurrence_cap_used", cap)
    note("bridges", "near_seeds_left_out_by_cap", skipped)

    size = max(r.fam for r in recs)
    pairs = {(recs[x[1]].fam, recs[x[4]].fam) for x in links}
    group_notes("groups_by_exact", recs, membership.join_families(pairs, size), note)
    pairs.update((recs[x[1]].fam, recs[x[4]].fam) for x in near)
    roots = membership.join_families(pairs, size)
    group_notes("groups_by_exact_or_near", recs, roots, note)
    return words, recs, cover, exact, near_pairs, roots


def group_table(recs, roots):
    families, splits, size = defaultdict(set), defaultdict(set), Counter()
    for r in recs:
        g = roots[r.fam]
        families[g].add(r.fam)
        splits[g].add(r.split)
        size[g] += r.end - r.start
    return families, splits, size


def group_notes(section, recs, roots, note):
    families, splits, size = group_table(recs, roots)
    several = [g for g in families if len(families[g]) > 1]
    note(section, "groups_of_two_or_more_families", len(several))
    note(section, "groups_across_splits", sum(len(splits[g]) > 1 for g in several))
    note(section, "families_in_groups", sum(len(families[g]) for g in several))
    if several:
        big = max(several, key=lambda g: (size[g], -g))
        note(section, "largest_group_families", len(families[big]))
        note(section, "largest_group_words", size[big])
        note(section, "largest_group_share_of_all_words",
             round(size[big] / sum(size.values()), 6))


def same_run(words, r, p, s, q, have):
    """Extend `have` equal words at p and q. Do they reach 20 in both records?"""
    n, a, b = have, p - 1, q - 1
    while n < LONG and a >= r.start and b >= s.start and words[a] == words[b]:
        n, a, b = n + 1, a - 1, b - 1
    a, b = p + have, q + have
    while n < LONG and a < r.end and b < s.end and words[a] == words[b]:
        n, a, b = n + 1, a + 1, b + 1
    return n >= LONG


def identical_twenty(words, recs, chosen):
    """A second, separate search for 20 identical words in two families.

    Any 20 words in a row contain a whole ten-word block that starts at a multiple
    of ten. So index those blocks in the chosen records, look for them at every
    position of every record, and extend each match word by word.
    """
    half = LONG // 2
    index = defaultdict(list)
    for r in chosen:
        t = words[r.start:r.end].tolist()
        for i in range(0, len(t) - half + 1, half):
            index[tuple(t[i:i + half])].append((r, r.start + i))
    pairs = set()
    for s in recs:
        t = words[s.start:s.end].tolist()
        for q, g in enumerate(zip(*(t[i:] for i in range(half))), s.start):
            for r, p in index.get(g, ()):
                if (r.fam != s.fam and (r.k, s.k) not in pairs
                        and same_run(words, r, p, s, q, half)):
                    pairs.add((r.k, s.k))
    return pairs


# ----------------------------------------------------------------- variants

def hide(reference, by_pin, repeat):
    """The reference with every repeated word replaced, and how many there were."""
    out, hidden = [], 0
    for rec in reference:
        r = by_pin[rec["pin"]]
        marks = repeat[r.start:r.end]
        n = marks.count(1)
        if n:
            hidden += n
            rec = dict(rec, ids=array("i", (HIDDEN if m else w
                                            for w, m in zip(rec["ids"], marks))))
        out.append(rec)
    return out, hidden


def choose_disjoint(drawn, by_pin, roots, splits):
    """Test works with no chain of bridges to another split, one for each group."""
    best = {}
    for p in drawn:
        if p["panel"] not in MAIN:
            continue
        g = roots[by_pin[p["pin"]].fam]
        if len(splits[g]) > 1:
            continue
        key = (audit.digest("keep|" + p["pin"]), p["pin"])
        if g not in best or key < best[g][0]:
            best[g] = (key, p)
    return [p for _, p in best.values()]


def flips(before, after):
    """Sets whose support changes when only the counting changes."""
    def name(r):
        return r["block"], r["arm"], r["number"]

    was, out = {name(r): supported(r) for r in before}, Counter()
    for r in after:
        if was[name(r)] != supported(r):
            out[r["arm"], "lost" if was[name(r)] else "gained"] += 1
    return out


# ----------------------------------------------------------------- numbers

def quantities(report):
    """The audit's main numbers for one split, from audit.report_group."""
    cell = report["levels"][str(LEVEL)]
    out = {"blocks": cell["paired"][FIXED]["blocks"]}
    for arm in audit.ARMS:
        c = cell[arm] or {}
        n = c.get("sets", 0)
        out[arm + "_sets"] = n
        for name in ("fixed_order_supported", "some_order_supported"):
            out["%s_%s" % (arm, name)] = c.get(name, 0)
            out["%s_%s_rate" % (arm, name)] = round(c[name] / n, 6) if n else None
        out[arm + "_fixed_order_top_share"] = report["fixed_order_top_share_" + arm]
    for name, values in cell["paired"].items():
        for k in ("mean", "low", "high", "blocks_up", "blocks_down", "sign_p"):
            out["%s_%s" % (name, k)] = values[k]
    return out


def block_values(rows, split):
    """Written minus exchanged support for each block, before rounding."""
    total = defaultdict(int)
    for r in rows:
        if r["split"] == split:
            total[r["block"]] += supported(r) if r["arm"] == "written" else -supported(r)
    return [v / SIX for v in total.values()]


# ---------------------------------------------------- how much is ordinary noise?

def drop_sd(values, left):
    """SD of the mean of `left` blocks taken at random from these blocks."""
    n = len(values)
    if n < 2 or not 0 < left <= n:
        return None
    mean = sum(values) / n
    spread = sum((v - mean) ** 2 for v in values) / (n - 1)
    return math.sqrt(spread * (1 / left - 1 / n))


def supported_phrases(reference, passages):
    """Three-word phrases in two reference families that could cross a join.

    A longer supported crossing phrase always contains a supported one of three
    words, so these alone settle support at the main level.
    """
    last1, last2, first1, first2 = set(), set(), set(), set()
    for p in passages:
        for s in range(OPENING):
            a, b = p["pieces"][s], p["pieces"][s + 1]
            last1.add(a[-1])
            last2.add(a[-2:])
            first1.add(b[0])
            first2.add(b[:2])
    once, table = {}, set()
    for rec in reference:
        begin, family = 0, rec["family"]
        for end in rec["ends"]:
            t = rec["ids"][begin:end].tolist()
            begin = end
            for g in zip(t, t[1:], t[2:]):
                if ((g[0] in last1 and g[1:] in first2)
                        or (g[2] in first1 and g[:2] in last2)):
                    if once.setdefault(g, family) != family:
                        table.add(g)
    return table


def crosses(left, right, s, table):
    a, b = left[s], right[s + 1]
    return a[-1:] + b[:2] in table or a[-2:] + b[:1] in table


def count_written(block, table):
    return sum(all(crosses(x, x, s, table) for s in range(OPENING)) for x in block)


def count_exchanged(block, table):
    return sum(all(crosses(block[(j + s) % SIX], block[(j + s + 1) % SIX], s, table)
                   for s in range(OPENING)) for j in range(SIX))


def check_quick_count(rows, table):
    """Blocks where the quick count differs from the audit's own result."""
    pieces, result = defaultdict(dict), Counter()
    for r in rows:
        result[r["block"], r["arm"]] += supported(r)
        if r["arm"] == "written":
            pieces[r["block"]][r["number"]] = r["pieces"]
    wrong = 0
    for name, held in pieces.items():
        block = [held[j + 1] for j in range(SIX)]
        wrong += (count_written(block, table) != result[name, "written"]
                  or count_exchanged(block, table) != result[name, "exchanged"])
    return wrong


def random_selections(kept, rows, table):
    """Differences when as many works are taken at random from the audit's pool."""
    pool = defaultdict(list)
    for p in sorted(kept, key=lambda p: p["pin"]):
        if p["panel"] in MAIN:
            pool[p["split"], p["lang"], p["panel"]].append(
                (p["pieces"], count_written([p["pieces"]], table)))
    size = Counter((r["split"], r["lang"], r["panel"]) for r in written(rows))
    rng = random.Random(SALT)
    means = {split: [] for split in audit.TEST}
    for _ in range(DRAWS):
        values = {split: [] for split in audit.TEST}
        for stratum in sorted(size):
            group = pool[stratum]
            pick = rng.sample(group, min(size[stratum], len(group) // SIX * SIX))
            for b in range(0, len(pick), SIX):
                block = pick[b:b + SIX]
                values[stratum[0]].append(
                    (sum(w for _, w in block)
                     - count_exchanged([x for x, _ in block], table)) / SIX)
        for split, v in values.items():
            if v:
                means[split].append(sum(v) / len(v))
    return means


def yardsticks(tables, kept, phrases):
    body = []
    draws = random_selections(kept, tables["disjoint_works"], phrases)
    for split in audit.TEST:
        old = block_values(tables["audit"], split)
        if not old:
            continue
        base = sum(old) / len(old)
        for name in ("local_sets", "disjoint_works"):
            new = block_values(tables[name], split)
            if not new:
                body.append((name, split, len(old), 0, round(base, 6))
                            + ("",) * 7)
                continue
            seen = sum(new) / len(new)
            if name == "local_sets":
                sd = drop_sd(old, len(new))
                rest = (round(base, 6), "" if sd is None else round(sd, 6), "", "", "")
            elif not draws[split]:
                rest = ("",) * 5
            else:
                v = sorted(draws[split])
                centre, cut = sum(v) / len(v), int(0.025 * len(v))
                far = sum(abs(x - centre) >= abs(seen - centre) - 1e-12 for x in v)
                rest = (round(centre, 6), round(statistics.pstdev(v), 6),
                        round(v[cut], 6), round(v[-1 - cut], 6),
                        round((1 + far) / (1 + len(v)), 6))
            body.append((name, split, len(old), len(new), round(base, 6),
                         round(seen, 6), round(seen - base, 6)) + rest)
    return body


# ----------------------------------------------------------------- reports

def rated_pairs(rows):
    """The rating pairs, chosen by membership.py's copy of the five.py rule."""
    joins = list(audit.JOINS[audit.FIXED]) + audit.LATER
    return membership.rating_pairs([{
        "key": "%s/%s/%d" % (r["block"], r["arm"], r["number"]),
        "block": r["block"], "arm": r["arm"], "places": r["places"],
        "stratum": (r["split"], r["lang"], r["panel"]),
        "strength": {"catalogue_family": tuple(r["strength"][j] for j in joins)}}
        for r in rows])


def rating_notes(pairs, by_pin, repeat, crossing, note):
    excerpts = touching = clear = 0
    pair_of = {}
    for n, pair in enumerate(pairs, 1):
        for row in pair:
            shown = ([(row["places"][0], audit.LENGTH)] if row["arm"] == "written"
                     else [(place, audit.K) for place in row["places"]])
            for place, size in shown:
                _, at = position(by_pin, place)
                excerpts += 1
                touching += repeat.count(1, at, at + size) > 0
                pair_of[pin_of(place)] = n
        clear += not any(pin_of(x) in crossing for row in pair for x in row["places"])
    note("rating", "pairs", len(pairs), 24)
    note("rating", "excerpts", excerpts, 168)
    note("rating", "excerpts_touching_a_repeated_passage", touching, 0)
    note("rating", "works", len(pair_of))
    note("rating", "works_whose_group_crosses_splits",
         sum(pin in crossing for pin in pair_of))
    note("rating", "pairs_without_such_a_work", clear)
    return pair_of


def composition(name, rows, by_pin, note):
    sizes = defaultdict(list)
    for r in written(rows):
        rec = by_pin[pin_of(r["places"][0])]
        sizes["%s %s %s" % (r["split"], r["panel"], r["lang"])].append(rec.end - rec.start)
    for stratum, v in sorted(sizes.items()):
        note("works_in_" + name, stratum, len(v))
        note("median_words_of_works_in_" + name, stratum, statistics.median(v))


def write(path, header, body):
    with open(path, "x", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(body)


def peak_mb():
    try:
        import resource
    except ImportError:
        return None
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(peak / (1 << 20 if sys.platform == "darwin" else 1 << 10))


# -------------------------------------------------------------------- main

def main(raw, out):
    began = time.process_time()
    for name in INPUTS:
        if not (raw / name).is_file():
            stop("missing input %s" % (raw / name))
    for name in OUTPUTS:
        if (out / name).exists():
            stop("will not replace %s" % (out / name))
    out.mkdir(parents=True, exist_ok=True)
    table = []

    def note(section, item, value, expected=""):
        table.append((section, item, value, 0 if item in ZERO else expected))

    # Bridges and groups over all five splits and all three panels.
    words, recs, cover, exact, near_pairs, roots = find_bridges(raw, note)
    by_pin = {r.pin: r for r in recs}
    repeat = cover.maps["either", "any"]
    families, splits, _ = group_table(recs, roots)

    # The audit, built again with its own functions and in its own order.
    audit.check_arithmetic()
    graphs = audit.graphs_with_an_order()
    stats = Counter()
    records = audit.load_records(raw / "records.tsv",
                                 audit.load_meta(raw / "records.csv"), stats)
    known = audit.load_known(raw / "forms-index.tsv")
    if HIDDEN in known:
        stop("the mark for a repeated word is also a word ID")
    note("check", "records_not_used_by_the_audit", len(recs) - len(records), 0)
    reference = [r for r in records if r["split"] in audit.REFERENCE]
    works = [r for r in records if r["split"] in audit.TEST and r["pin"] == r["family"]
             and r["lang"] in audit.LANGS and r["panel"] in audit.PANELS]
    drawn = [p for p in (audit.draw_passage(r, known) for r in works) if p]
    kept = audit.keep_passages(drawn, reference, stats)
    tables = {"audit": main_panels(audit.make_sets(kept, stats))}
    audit.measure(tables["audit"], reference, Counter())
    if not tables["audit"]:
        stop("the audit's rules give no complete block")

    # Local: only works and words that stand in an actual match.
    set_pins = [pin_of(r["places"][0]) for r in written(tables["audit"])]
    in_sets = {by_pin[pin].k for pin in set_pins}
    matched = membership.with_partner(in_sets, exact, near_pairs)
    lost = {r["block"] for r in written(tables["audit"])
            if by_pin[pin_of(r["places"][0])].k in matched}
    note("sets", "works_in_sets", len(in_sets), 1092)
    note("sets", "works_sharing_a_passage_with_another_work_in_sets", len(matched), 35)
    note("sets", "blocks_holding_such_a_work", len(lost))
    tables["local_sets"] = [r for r in tables["audit"] if r["block"] not in lost]
    masked, hidden = hide(reference, by_pin, repeat)
    note("sets", "reference_words", sum(len(r["ids"]) for r in reference))
    note("sets", "reference_words_hidden_in_local_words", hidden)
    tables["local_words"] = copies(tables["local_sets"])
    audit.measure(tables["local_words"], masked, Counter())
    del masked

    # Transitive: no chain of bridges may lead from a test work to another split.
    chosen = choose_disjoint(drawn, by_pin, roots, splits)
    kept_apart = audit.keep_passages(chosen, reference, Counter())
    tables["disjoint_works"] = main_panels(audit.make_sets(kept_apart, Counter()))
    audit.measure(tables["disjoint_works"], reference, Counter())
    grouped = [dict(r, family=roots[by_pin[r["pin"]].fam]) for r in reference]
    tables["disjoint_groups"] = copies(tables["disjoint_works"])
    audit.measure(tables["disjoint_groups"], grouped, Counter())
    weight = Counter()
    for r in grouped:
        weight[r["family"]] += len(r["ids"])
    note("sets", "reference_families", len({r["family"] for r in reference}))
    note("sets", "reference_text_groups", len(weight))
    note("sets", "reference_words_in_its_largest_text_group", max(weight.values()))
    del grouped

    crossing = {r.pin for r in recs if len(splits[roots[r.fam]]) > 1}
    in_other = {pin for pin in set_pins if cover.count(
        "either", "other_split", by_pin[pin].start, by_pin[pin].end)}
    in_reference = {pin for pin in set_pins if cover.count(
        "either", "reference", by_pin[pin].start, by_pin[pin].end)}
    note("sets", "works_with_a_direct_match_in_the_reference", len(in_reference))
    note("sets", "works_with_a_direct_match_in_another_split", len(in_other))
    note("sets", "works_whose_group_crosses_splits", sum(p in crossing for p in set_pins))
    main_drawn = [p["pin"] for p in drawn if p["panel"] in MAIN]
    note("sets", "drawn_works", len(main_drawn))
    note("sets", "drawn_works_whose_group_crosses_splits",
         sum(pin in crossing for pin in main_drawn))
    note("sets", "drawn_works_left_in_disjoint", len(chosen))

    # Is every exact bridge gone? Asked again by a different search.
    apart = {by_pin[pin_of(r["places"][0])].fam for r in written(tables["disjoint_works"])}
    pairs = identical_twenty(words, recs,
                             [r for r in recs if r.k in in_sets or r.fam in apart])
    note("check", "exact_bridges_left_in_disjoint_works", sum(
        recs[a].fam in apart and (recs[a].split != recs[b].split or recs[b].fam in apart)
        for a, b in pairs), 0)
    second = {a for a, b in pairs if a in in_sets and b in in_sets}
    first = membership.with_partner(in_sets, exact, set())
    note("sets", "of_the_matched_works_by_20_identical_words", len(first))
    note("check", "set_works_on_which_the_two_exact_searches_differ", len(first ^ second), 0)
    del pairs, exact

    # Steps in which the sets stay the same and only support is counted anew.
    for before, after in (("local_sets", "local_words"),
                          ("disjoint_works", "disjoint_groups")):
        change = flips(tables[before], tables[after])
        for arm in audit.ARMS:
            note("step_" + after, arm + "_sets_losing_support", change[arm, "lost"])
            note("check", "%s_%s_sets_gaining_support" % (after, arm),
                 change[arm, "gained"], 0)

    # Ordinary variation from removing works or regrouping them.
    phrases = supported_phrases(reference, main_panels(kept))
    note("check", "blocks_where_the_quick_count_differs",
         check_quick_count(tables["audit"], phrases), 0)
    yard = yardsticks(tables, kept, phrases)
    del phrases

    numbers, shown = [], {}
    for name in VARIANTS:
        reports = {split: {"BH+BB": audit.report_group(
            [r for r in tables[name] if r["split"] == split], graphs)}
            for split in audit.TEST}
        for split in audit.TEST:
            q = shown[name, split] = quantities(reports[split]["BH+BB"])
            for item, value in q.items():
                base = shown["audit", split][item]
                change = "" if value is None or base is None else round(value - base, 6)
                numbers.append((name, split, item, "" if value is None else value,
                                "" if base is None else base, change))
        for rule in (FIXED, BEST):
            answer = audit.decision(reports, rule)
            note("above_zero_in_both_splits", "%s %s" % (name, rule),
                 "too few blocks" if answer is None else answer)

    pair_of = rating_notes(rated_pairs(tables["audit"]), by_pin, repeat, crossing, note)
    composition("audit", tables["audit"], by_pin, note)
    composition("disjoint", tables["disjoint_works"], by_pin, note)

    listed = {pin_of(r["places"][0]) for r in written(tables["disjoint_works"])}
    names = {r.fam: r.family for r in recs}      # a group is called after its first family
    body = []
    for r in written(tables["audit"]):
        rec, at = position(by_pin, r["places"][0])
        g = roots[rec.fam]
        body.append((
            rec.pin, r["split"], r["lang"], r["panel"], r["block"], r["number"],
            rec.end - rec.start, int(supported(r)), int(rec.k in matched),
            int(rec.pin in in_reference), int(rec.pin in in_other),
            repeat.count(1, at, at + audit.LENGTH), names[g],
            len(families[g]), "".join(map(str, sorted(splits[g]))),
            int(r["block"] not in lost), int(rec.pin in listed),
            pair_of.get(rec.pin, "")))

    cpu, peak = time.process_time() - began, peak_mb()
    note("run", "cpu_seconds", round(cpu, 1))
    note("run", "peak_memory_mb", "" if peak is None else peak)

    write(out / "numbers.csv", ("variant", "split", "quantity", "value", "audit",
                                "change"), numbers)
    write(out / "yardstick.csv", (
        "variant", "split", "audit_blocks", "blocks", "audit_difference", "difference",
        "change", "random_mean", "random_sd", "random_low", "random_high",
        "share_as_far"), yard)
    write(out / "works.csv", (
        "pin", "split", "lang", "panel", "block", "set", "words", "supported_in_audit",
        "matches_another_work_in_sets", "matches_reference", "matches_another_split",
        "sample_words_repeated", "text_group", "group_families", "group_splits",
        "in_local_sets", "in_disjoint", "rated_pair"), body)
    write(out / "summary.csv", ("section", "item", "value", "expected"), table)

    for section, item, value, expected in table:
        if expected != "" and value != expected:
            print("RESOLVE FIRST: %s, %s is %s, expected %s"
                  % (section, item, value, expected))
    for name in VARIANTS:
        for split in audit.TEST:
            q = shown[name, split]
            print("%-15s split %s blocks %3d written %s exchanged %s difference %s (%s to %s)"
                  % (name, split, q["blocks"],
                     q["written_fixed_order_supported_rate"],
                     q["exchanged_fixed_order_supported_rate"],
                     q[FIXED + "_mean"], q[FIXED + "_low"], q[FIXED + "_high"]))
    print("cpu seconds %.1f, peak memory MB %s" % (cpu, peak))
    if peak is not None and peak > MEMORY_MB:
        print("MEMORY: above the limit of %d MB" % MEMORY_MB)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        stop("usage: python3 -B sensitivity.py RAW OUT")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
