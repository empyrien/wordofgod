"""Reproduce the fixed repeated-noun and four-term scans with pinned corpus loaders."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, pairwise, permutations
import json
from pathlib import Path
import re
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "land-and-lord"))
from turns import normalized  # noqa: E402
from references import raw_rows  # noqa: E402

PANELS = ("BH", "BB", "AB", "SA", "SK", "QU")
ADDRESSES = "هكي"
SPELLINGS = {
    "literal": frozenset(("literal",)),
    "ta": frozenset(("literal", "ta")),
    "hamza": frozenset(("literal", "hamza")),
    "ta_hamza": frozenset(("literal", "ta", "hamza")),
}
SEPARATORS = {
    "written": ("لا", "ولا"),
    "joined": ("لا", "ولا"),
    "expanded": ("لا", "ولا", "فلا", "او", "واو", "فاو", "وولا", "فولا"),
}
TARGETS = ("علو", "دنو", "ظهور", "بطون")
AXES = (frozenset((0, 1)), frozenset((2, 3)))
ORDERS = tuple(permutations(range(4)))
NAMED = dict(zip(TARGETS, "ADZB", strict=True))
CUES = re.compile(
    r"(?:[وف]?[بكل]?(?:ال)?|[وف]?لل)?"
    r"(?:7|سبع(?:[ةه]|ت(?:ه|ها|ك|ي))?|هفت(?:گانه|م|مين)?)"
)
CONNECTIVES = {
    "و",
    "ف",
    "ثم",
    "او",
    "ولا",
    "واو",
    "فلا",
    "تلك",
    "هذه",
    "هذي",
    "ذلك",
    "هذا",
}
PUNCTUATION = re.compile(r"([،؛؟.!?…:;﴿﴾ۚۖۛۗۙۘ]+)")
HAMZA = frozenset("ءئؤأإ")
QHASH = "d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4"
SUFFIXES = ("", "ه", "ها", "هما", "هم", "هن", "ك", "كما", "كم", "كن", "ي", "نا")
CONJUNCTIONS = ("", "و", "ف")
PREPOSITIONS = ("", "ب", "ك", "ل")


def original_rows(base, school, qfile):
    yield from raw_rows(base, school)
    blob = qfile.read_bytes()
    assert sha256(blob).hexdigest() == QHASH
    for surah in json.loads(blob):
        yield (
            f"QU{surah['id']:03}",
            [
                (v["id"], v["text"].replace("ۥ", "").replace("ۦ", ""))
                for v in surah["verses"]
            ],
        )


def tokens(rows):
    words, at, breaks = [], [], set()
    for p, txt in rows:
        parts = normalized(txt).split()
        at.extend((p, i + 1) for i in range(len(parts)))
        if parts:
            breaks.add(len(words) + len(parts) - 1)
        if PUNCTUATION.search(txt):
            used = len(words)
            pieces = PUNCTUATION.split(txt)
            for j, piece in enumerate(pieces):
                if j % 2:
                    if used > len(words):
                        breaks.add(used - 1)
                else:
                    used += len(normalized(piece).split())
            assert used == len(words) + len(parts), (p, txt)
        words.extend(parts)
    return words, at, breaks


def place(at, n):
    return ".".join(map(str, at[n]))


def location(pin, at, a, b):
    return {
        "pin": pin,
        "start": place(at, a),
        "end": place(at, b),
        "width": b - a + 1,
    }


def text(words, a, b):
    return " ".join(words[a:b])


class Unit(NamedTuple):
    start: int
    noun: str
    suffix: str
    spelling: str


def stem_change(noun, bound):
    if noun == bound:
        return "literal"
    if noun[:-1] != bound[:-1] or not bound:
        return None
    if noun[-1] == "ة" and bound[-1] == "ت":
        return "ta"
    if noun[-1] in HAMZA and bound[-1] in HAMZA | {"ا"}:
        return "hamza"
    if noun[-1] == "ا" and bound[-1] in HAMZA:
        return "hamza"
    return None


def units(words):
    for j, cue in enumerate(words[1:-1], 1):
        if cue != "الا":
            continue
        noun, bound = words[j - 1], words[j + 1]
        if (
            len(noun) >= 2
            and noun.isalpha()
            and noun not in ("لا", "الا", "ولا", "او")
            and bound[-1] in ADDRESSES
            and (change := stem_change(noun, bound[:-1]))
        ):
            yield Unit(j - 1, noun, bound[-1], change)


@lru_cache(maxsize=None)
def noun_key(noun, spelling):
    if spelling in ("hamza", "ta_hamza") and noun[-1] in HAMZA | {"ا"}:
        return noun[:-1] + "ء"
    return noun


def separators(words, between):
    if len(between) == 1:
        sep = words[between.start]
        return (
            ("written", "joined", "expanded")
            if sep in SEPARATORS["written"]
            else ("expanded",)
            if sep in SEPARATORS["expanded"]
            else ()
        )
    if len(between) == 2 and words[between.start] in ("و", "ف"):
        left, right = words[between.start : between.stop]
        return (
            ("joined", "expanded")
            if (left, right) == ("و", "لا")
            else ("expanded",)
            if left + right in SEPARATORS["expanded"]
            else ()
        )
    return ()


def distinct_segments(chain, spelling):
    """Emit every inclusion-maximal distinct-noun run in a consecutive chain."""
    last = {}
    lo = 0
    for hi, unit in enumerate(chain):
        key = noun_key(unit.noun, spelling)
        old = last.get(key, -1)
        if old >= lo:
            if hi - lo >= 2:
                yield tuple(chain[lo:hi])
            lo = old + 1
        last[key] = hi
    if len(chain) - lo >= 2:
        yield tuple(chain[lo:])


def runs(words, inventory, spelling, separator):
    recognized = [u for u in inventory if u.spelling in SPELLINGS[spelling]]
    if not recognized:
        return
    chain = [recognized[0]]
    for before, after in pairwise(recognized):
        if before.suffix != after.suffix or separator not in separators(
            words, range(before.start + 3, after.start)
        ):
            yield from distinct_segments(chain, spelling)
            chain = []
        chain.append(after)
    yield from distinct_segments(chain, spelling)


def is_ending(words, breaks, i):
    return i in breaks or (
        i + 1 < len(words)
        and (words[i + 1] in CONNECTIVES or words[i + 1].startswith("و"))
    )


def repeated_words(words, breaks, start):
    """Separate exact frequency, proximity to an explicit seven cue, and ending proxies."""
    lo = max(0, start - 80)
    positions = defaultdict(list)
    cues = []
    for i in range(lo, start):
        word = words[i]
        if len(word) >= 3 and word.isalpha():
            positions[word].append(i)
        if CUES.fullmatch(word):
            cues.append(i)
    for word, found in positions.items():
        if len(found) != 7:
            continue
        cue = tuple(i for i in cues if found[0] < i and abs(found[-1] - i) <= 10)
        ends = tuple(i for i in found if is_ending(words, breaks, i))
        yield word, found, cue, ends


def lexical_forms():
    out = {}
    for i, noun in enumerate(TARGETS):
        for conj in CONJUNCTIONS:
            for prep in PREPOSITIONS:
                for suffix in SUFFIXES:
                    out[conj + prep + noun + suffix] = i
                article = "لل" if prep == "ل" else prep + "ال"
                out[conj + article + noun] = i
    return out


LEXICAL = lexical_forms()


def order_label(order):
    return "".join(NAMED[TARGETS[i]] for i in order)


def formula_windows(words, inventory):
    """Exact stems and suffixes, and the same address across each pair or quartet."""
    for separator in SEPARATORS:
        for run in runs(words, inventory, "literal", separator):
            hits = [TARGETS.index(u.noun) if u.noun in TARGETS else -1 for u in run]
            for j, (a, b) in enumerate(pairwise(hits)):
                if frozenset((a, b)) in AXES:
                    yield separator, order_label((a, b)), run[j : j + 2]
            for j in range(len(run) - 3):
                order = hits[j : j + 4]
                if set(order) == set(range(4)):
                    yield separator, order_label(order), run[j : j + 4]


def lexical_windows(words, forms):
    """Find all ordered distinct-occurrence tuples with inclusive width at most 48."""
    occ = [(i, forms[w]) for i, w in enumerate(words) if w in forms]
    hi = 0
    for lo, (start, tag) in enumerate(occ):
        hi = max(hi, lo + 1)
        while hi < len(occ) and occ[hi][0] - start < 48:
            hi += 1
        candidates = [(i, j) for i, j in occ[lo + 1 : hi] if j != tag]
        if len({j for _, j in candidates}) != 3:
            continue
        for end in combinations(candidates, 3):
            if len({j for _, j in end}) == 3:
                yield ((start, tag), *end)


def write_csv(out, filename, fields, rows):
    with (out / filename).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def spots(at, positions):
    return " ".join(place(at, i) for i in positions)


def word_sequence(run):
    return " ".join(u.noun for u in run)


def normalized_signature(run):
    return run[0].suffix, tuple(noun_key(u.noun, "hamza") for u in run)


DETACHED_CONNECTOR = re.compile(r"(?<!\S)([وف]) (لا|او|ولا)(?!\S)")


def quote_flags(rows, sources):
    """Flag candidate reproductions against earlier and separately attributed panels."""
    index = defaultdict(set)
    verbatim = defaultdict(set)
    for row, run in sources:
        words = row["text"].split()
        places = row["unit_starts"].split()
        suffix, nouns = normalized_signature(run)
        for j in range(len(nouns) - 5):
            ref = f"{row['pin']}:{places[j]}"
            start = run[j].start - run[0].start
            for width in range(6, len(nouns) - j + 1):
                index[suffix, nouns[j : j + width]].add(ref)
                stop = run[j + width - 1].start + 3 - run[0].start
                verbatim[DETACHED_CONNECTOR.sub(r"\1\2", text(words, start, stop))].add(
                    ref
                )
    for row, run in rows:
        refs, identical = (), ()
        if row["pin"].startswith("BH") and row["length"] >= 6:
            refs = index[normalized_signature(run)]
            identical = verbatim[DETACHED_CONNECTOR.sub(r"\1\2", row["text"])]
        yield {
            **row,
            "comparison_verbatim": " ".join(sorted(identical)),
            "comparison_shared_order": " ".join(sorted(refs)),
        }


def point(value):
    return tuple(map(int, value.split(".")))


def lexical_clusters(rows):
    """Merge overlapping tuples within a record so reuse of the same tokens is visible."""
    clusters = []
    for row in sorted(
        rows, key=lambda r: (r["pin"], point(r["start"]), point(r["end"]))
    ):
        if (
            clusters
            and clusters[-1]["pin"] == row["pin"]
            and point(row["start"]) <= point(clusters[-1]["end"])
        ):
            cluster = clusters[-1]
            if point(row["end"]) > point(cluster["end"]):
                cluster["end"] = row["end"]
        else:
            cluster = {
                "pin": row["pin"],
                "start": row["start"],
                "end": row["end"],
                "orders": Counter(),
                "bare_orders": Counter(),
            }
            clusters.append(cluster)
        cluster["orders"][row["order"]] += 1
        if row["all_bare"]:
            cluster["bare_orders"][row["order"]] += 1
    return clusters


def order_controls(counts):
    total = sum(counts.values())
    blocks = sum(v for o, v in counts.items() if set(o[:2]) in ({"A", "D"}, {"Z", "B"}))
    forward_blocks = counts["ADZB"] + counts["ZBAD"]
    return {
        "all_quartets": total,
        "ADZB_observed": counts["ADZB"],
        "uniform_expected_ADZB_all_24_orders": total / 24,
        "blocked_axis_quartets": blocks,
        "uniform_expected_ADZB_8_block_orders": blocks / 8,
        "blocked_forward_on_both_axes": forward_blocks,
        "uniform_expected_ADZB_2_forward_block_orders": forward_blocks / 2,
    }


def scan(base, school, qfile, out):
    coverage = defaultdict(Counter)
    hist = Counter()
    passages = {}
    repeats = {}
    formula = {}
    quartets = []
    bare = {x: i for i, x in enumerate(TARGETS)}
    for pin, rows in original_rows(base, school, qfile):
        panel = pin[:2]
        words, at, breaks = tokens(rows)
        coverage[panel].update(records=1, words=len(words))
        inventory = list(units(words))
        next_unit = {u.start: u for u in inventory}
        for spell in SPELLINGS:
            for sep in SEPARATORS:
                for run in runs(words, inventory, spell, sep):
                    length = len(run)
                    hist[panel, spell, sep, run[0].suffix, length] += 1
                    a, b = run[0].start, run[-1].start + 2
                    loc = location(pin, at, a, b)
                    key = (pin, a, b)
                    if key not in passages:
                        row = {
                            **loc,
                            "length": length,
                            "suffix": run[0].suffix,
                            "rules": [],
                            "nouns": word_sequence(run),
                            "unit_starts": spots(at, (u.start for u in run)),
                            "text": text(words, a, b + 1),
                        }
                        passages[key] = (row, run)
                    passages[key][0]["rules"].append(f"{spell}/{sep}")
                    if length != 7 or key in repeats:
                        continue
                    repeats[key] = []
                    for word, found, cue, ends in repeated_words(words, breaks, a):
                        repeats[key].append(
                            {
                                **loc,
                                "word": word,
                                "word_at": spots(at, found),
                                "cue": " ".join(words[i] for i in cue),
                                "cue_at": spots(at, cue),
                                "ending_count": len(ends),
                                "endings_at": spots(at, ends),
                                "punctuation_or_paragraph_ends": spots(
                                    at, (i for i in found if i in breaks)
                                ),
                                "antecedent": text(words, found[0], a),
                            }
                        )
        for sep, order, run in formula_windows(words, inventory):
            a, b = run[0].start, run[-1].start + 2
            key = (pin, a, b)
            if key not in formula:
                candidates = [
                    next_unit[i]
                    for i in (b + 1, b + 2, b + 3)
                    if i in next_unit
                    and (i == b + 1 or "expanded" in separators(words, range(b + 1, i)))
                ]
                formula[key] = {
                    **location(pin, at, a, b),
                    "order": order,
                    "suffix": run[0].suffix,
                    "separator_rules": [],
                    "text": text(words, a, b + 1),
                    "next_token": text(words, b + 1, b + 2),
                    "next_unit_at": spots(at, (n.start for n in candidates)),
                    "next_unit": " | ".join(
                        text(words, n.start, n.start + 3) for n in candidates
                    ),
                    "right_context": text(words, b + 1, b + 13),
                }
            formula[key]["separator_rules"].append(sep)
        for combo in lexical_windows(words, LEXICAL):
            places, order = zip(*combo, strict=True)
            quartets.append(
                {
                    **location(pin, at, places[0], places[-1]),
                    "order": order_label(order),
                    "positions": spots(at, places),
                    "forms": " ".join(words[i] for i in places),
                    "all_bare": int(all(words[i] in bare for i in places)),
                }
            )
    out.mkdir(parents=True, exist_ok=True)
    run_rows = [
        ({**row, "rules": " ".join(row["rules"])}, run)
        for row, run in passages.values()
    ]
    runs_out = list(
        quote_flags(
            run_rows,
            (
                (row, run)
                for row, run in run_rows
                if row["pin"][:2] != "BH" and row["length"] >= 6
            ),
        )
    )
    formula_rows = [
        {**row, "separator_rules": " ".join(row["separator_rules"])}
        for row in formula.values()
    ]
    repeat_rows = [row for rows in repeats.values() for row in rows]
    hist_rows = [
        {
            "panel": panel,
            "spelling": spell,
            "separator": sep,
            "suffix": suffix,
            "length": length,
            "count": count,
        }
        for (panel, spell, sep, suffix, length), count in sorted(hist.items())
    ]
    loc = "pin start end width"
    for filename, fields, rows in (
        ("run-counts.csv", "panel spelling separator suffix length count", hist_rows),
        (
            "runs.csv",
            f"{loc} length suffix rules nouns unit_starts text comparison_verbatim comparison_shared_order",
            runs_out,
        ),
        (
            "repeated-words.csv",
            f"{loc} word word_at cue cue_at ending_count endings_at punctuation_or_paragraph_ends antecedent",
            repeat_rows,
        ),
        (
            "paired-formulas.csv",
            f"{loc} order suffix separator_rules text next_token next_unit_at next_unit right_context",
            formula_rows,
        ),
        ("lexical-quartets.csv", f"{loc} order positions forms all_bare", quartets),
    ):
        write_csv(out, filename, fields.split(), rows)
    summary = {}
    for panel in PANELS:
        long_panel = [
            row
            for row in runs_out
            if row["pin"].startswith(panel) and row["length"] >= 6
        ]
        repeats_panel = [row for row in repeat_rows if row["pin"].startswith(panel)]
        all_orders, bare_orders = Counter(), Counter()
        for row in quartets:
            if row["pin"].startswith(panel):
                all_orders[row["order"]] += 1
                bare_orders[row["order"]] += row["all_bare"]
        summary[panel] = {
            "coverage": dict(coverage[panel]),
            "maximal_runs": {
                f"{spell}/{sep}": dict(
                    Counter(
                        {
                            length: sum(
                                hist[panel, spell, sep, s, length] for s in ADDRESSES
                            )
                            for length in sorted(
                                {
                                    key[-1]
                                    for key in hist
                                    if key[:3] == (panel, spell, sep)
                                }
                            )
                        }
                    )
                )
                for spell in SPELLINGS
                for sep in SEPARATORS
            },
            "distinct_long_locations": Counter(row["length"] for row in long_panel),
            "repeated_word_groups": len(repeats_panel),
            "repeated_with_cue": sum(bool(row["cue"]) for row in repeats_panel),
            "seven_ending_proxies_with_cue": sum(
                bool(row["cue"]) and row["ending_count"] == 7 for row in repeats_panel
            ),
            "exact_formula_locations": Counter(
                row["order"] for row in formula_rows if row["pin"].startswith(panel)
            ),
            "lexical_orders": {
                order_label(o): all_orders[order_label(o)] for o in ORDERS
            },
            "bare_lexical_orders": {
                order_label(o): bare_orders[order_label(o)] for o in ORDERS
            },
            "lexical_order_controls": order_controls(all_orders),
            "bare_lexical_order_controls": order_controls(bare_orders),
            "lexical_clusters": lexical_clusters(
                row for row in quartets if row["pin"].startswith(panel)
            ),
        }
    (out / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return summary


def arguments():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("school_docx", type=Path)
    parser.add_argument("quran_json", type=Path)
    return parser.parse_args()


if __name__ == "__main__":
    args = arguments()
    scan(args.collection, args.school_docx, args.quran_json, HERE)
