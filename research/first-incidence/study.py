#!/usr/bin/env python3
"""Each letter once: keep a word when it brings a letter not yet counted.

    python3 -B study.py RAW OUT

Offline, Python 3.9 standard library only. The rule, the comparisons and the
decisions are described in plan.md. Existing output files are never replaced.
"""
import csv
import hashlib
import json
import random
import sys
import unicodedata
from array import array
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

# The 28 letters in abjad order, with their usual values.
LETTERS = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VALUES = [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)]
BIT = {letter: 1 << i for i, letter in enumerate(LETTERS)}
WORTH = dict(zip(LETTERS, VALUES))
ALL_SEEN = (1 << len(LETTERS)) - 1

# Written forms counted as one of the 28. A lone hamza and all marks are ignored.
ALIKE = {
    "آ": "ا", "أ": "ا", "إ": "ا", "ٱ": "ا",
    "ى": "ي", "ی": "ي", "ئ": "ي",
    "ؤ": "و",
    "ة": "ه", "ۀ": "ه", "ہ": "ه", "ھ": "ه", "ە": "ه",
    "ک": "ك", "گ": "ك",
    "پ": "ب", "چ": "ج", "ژ": "ز",
}

# The separate letters that open the suras, in the order of the Qur'an.
OPENINGS = (
    "الم الم المص الر الر الر المر الر الر كهيعص طه طسم طس طسم "
    "الم الم الم الم يس ص حم حم حم عسق حم حم حم حم ق ن"
).split()
OPENINGS_KEPT = "الم المص الر كهيعص طه طسم حم عسق ن".split()

REFERENCE = ("0", "1", "2")      # families that say which word pairs are attested
FIRST, HELD = "3", "4"           # first look, then the held families
CLAIMS = ("BB", "BH")            # panels with a decision
PANELS = ("BB", "BH", "AB")      # AB is reported for comparison only
CONTROLS = ("letters", "positions", "order")
MIN_WORDS = 200                  # shortest text used
SAME_OPENING = 12                # texts sharing this many first words count once
RUNS = 199                       # runs of each comparison
MIN_TEXTS = 30                   # fewest measured texts for a decision
LEVEL = 0.05
ALIGNED = 0.8                    # written and index words with the same letters
PLANTS = (0.1, 0.25, 0.5, 1.0)   # share of joins replaced by real neighbours
ITEM = 8                         # words in one reading item
PER_PANEL = 20                   # texts per panel in the reading sheets
KINDS = ("rule", "borrowed", "shuffled", "prose")
SEED = "each letter once"
FILES = ["result.json", "coverage.csv", "signals.csv", "held.tsv", "sheet-key.tsv"] + [
    f"sheet-{i}.tsv" for i in range(1, len(KINDS) + 1)
]


# ---------------------------------------------------------------- the rule

def letters(word):
    found = []
    for sign in unicodedata.normalize("NFKC", word):
        sign = ALIKE.get(sign, sign)
        if sign in BIT:
            found.append(sign)
    return found


def mask(word):
    total = 0
    for letter in letters(word):
        total |= BIT[letter]
    return total


def spell(bits):
    return "".join(letter for letter in LETTERS if bits & BIT[letter])


def kept(tokens, masks):
    """Positions of the words that bring a new letter, and the letters seen."""
    seen, places = 0, []
    for i, token in enumerate(tokens):
        now = seen | masks[token]
        if now != seen:
            places.append(i)
            seen = now
            if seen == ALL_SEEN:
                break
    return places, seen


def worked_example():
    """The author's count of the sura openings: 693, the number of al-Mutakabbir."""
    places, seen = kept(OPENINGS, {group: mask(group) for group in OPENINGS})
    groups = [OPENINGS[i] for i in places]
    total = sum(WORTH[letter] for letter in spell(seen))
    name = sum(WORTH[letter] for letter in letters("المتكبر"))
    if groups != OPENINGS_KEPT or total != 693 or name != 693 or sum(VALUES) != 5995:
        raise SystemExit("The worked example does not come out. Nothing was read.")
    return {"groups": len(OPENINGS), "kept": groups, "letters": spell(seen),
            "sum": total, "name": name, "sum_of_all_28": sum(VALUES)}


# ---------------------------------------------------------------- the input

def read_catalogue(path):
    needed = {"pin", "family", "panel", "lang", "split", "words"}
    with open(path, encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source)
        missing = needed - set(rows.fieldnames or [])
        if missing:
            raise SystemExit(f"{path} lacks {sorted(missing)}")
        return {row["pin"]: row for row in rows}


def read_records(path, wanted):
    """Yield pin, cumulative paragraph ends and word numbers (as text)."""
    with open(path, encoding="utf-8-sig") as source:
        for line in source:
            pin = line.split(" ", 1)[0].strip()
            if pin not in wanted:
                continue
            part = line.split()
            n = int(part[4])
            ends = [int(x) for x in part[5:5 + n]]
            total = int(part[5 + n])
            ids = part[6 + n:]
            if len(ids) != total or (ends and ends[-1] != total):
                raise SystemExit(f"{path}: {pin} does not have the stated layout")
            yield pin, ends, ids


def choose(catalogue):
    """The longest text of each family in the two target splits."""
    best = {}
    for pin, row in catalogue.items():
        if row["split"] not in (FIRST, HELD) or row["panel"] not in PANELS:
            continue
        rank = (-int(row["words"]), pin)
        if row["family"] not in best or rank < best[row["family"]]:
            best[row["family"]] = rank
    families = Counter()
    for _, pin in best.values():
        families[catalogue[pin]["split"], catalogue[pin]["panel"]] += 1
    return {pin for size, pin in best.values() if -size >= MIN_WORDS}, families


def load_texts(path, catalogue, wanted):
    vocab, texts = {}, []
    for pin, _, ids in read_records(path, wanted):
        row = catalogue[pin]
        texts.append({
            "pin": pin, "family": row["family"], "panel": row["panel"],
            "lang": row["lang"], "cell": (row["split"], row["panel"]),
            "tokens": array("i", [vocab.setdefault(x, len(vocab)) for x in ids]),
        })
    texts.sort(key=lambda text: text["pin"])
    chosen, openings, same, short = [], set(), Counter(), Counter()
    for text in texts:
        if len(text["tokens"]) < MIN_WORDS:
            short[text["cell"]] += 1
            continue
        opening = (text["cell"][0], tuple(text["tokens"][:SAME_OPENING]))
        if opening in openings:
            same[text["cell"]] += 1
            continue
        openings.add(opening)
        chosen.append(text)
    return vocab, chosen, same, short, len(wanted) - len(texts)


def read_words(path, vocab):
    words, stated = [None] * len(vocab), [None] * len(vocab)
    with open(path, encoding="utf-8-sig") as source:
        for line in source:
            part = line.rstrip("\r\n").split("\t")
            k = vocab.get(part[0])
            if k is not None and len(part) >= 3:
                stated[k], words[k] = part[1], part[2]
    return words, stated


def compare_values(words, stated):
    """Does our letter list give the supplied number of each word?"""
    same, checked, examples = 0, 0, []
    for word, number in zip(words, stated):
        if word is None:
            continue
        ours = sum(WORTH[letter] for letter in letters(word))
        checked += 1
        if str(ours) == str(number).strip():
            same += 1
        elif len(examples) < 20:
            examples.append([word, number, ours])
    return {"words": checked, "same": same, "not_in_index": words.count(None),
            "differences": examples}


def read_reference(path, catalogue, vocab):
    """Adjacent pairs inside paragraphs, and word counts, in the reference splits."""
    wanted = {pin for pin, row in catalogue.items() if row["split"] in REFERENCE}
    size, pairs, counts, words = len(vocab), set(), [0] * len(vocab), 0
    for _, ends, ids in read_records(path, wanted):
        words += len(ids)
        start = 0
        for end in ends:
            before = None
            for x in ids[start:end]:
                k = vocab.get(x)
                if k is not None:
                    counts[k] += 1
                    if before is not None:
                        pairs.add(before * size + k)
                before = k
            start = end
    return pairs, counts, {"records": len(wanted), "words": words, "pairs": len(pairs)}


def read_forms(path, need):
    """Written forms at the needed positions, and the number of words per text."""
    found = {pin: [0, {}] for pin in need}
    with open(path, encoding="utf-8-sig") as source:
        for line in source:
            pin, _, rest = line.partition("\t")
            state = found.get(pin)
            if state is None:
                continue
            part = rest.rstrip("\r\n").split("\t")
            inside = 0
            for word in part[1:]:
                if not word:
                    continue
                inside += 1
                if state[0] in need[pin]:
                    state[1][state[0]] = (part[0], inside, word)
                state[0] += 1
    return found


# ---------------------------------------------------------------- the score

def score(texts, paths, pairs, size, planted=0.0, rng=None):
    """Mean share of attested joins per text, over joins that skip words.

    A join of two words already side by side in the source is left out. With
    `planted`, that share of joins gets the true neighbour of its second word.
    """
    total, number = Counter(), Counter()
    for text, places in zip(texts, paths):
        tokens, hits, fresh = text["tokens"], 0, 0
        for p, q in zip(places, places[1:]):
            if q == p + 1:
                continue
            fresh += 1
            left = q - 1 if planted and q and rng.random() < planted else p
            if (tokens[left] * size + tokens[q]) in pairs:
                hits += 1
        if fresh:
            total[text["cell"]] += hits / fresh
            number[text["cell"]] += 1
    return {cell: (total[cell] / number[cell], number[cell]) for cell in number}


def make_strata(masks, counts):
    """Words alike in number of different letters and in frequency (powers of 2)."""
    groups = defaultdict(list)
    for k, bits in enumerate(masks):
        groups[bin(bits).count("1"), counts[k].bit_length()].append(k)
    return list(groups.values())


def borrow(masks, strata, rng):
    """Give every word the letters of another word in its group."""
    new = masks[:]
    for group in strata:
        other = group[:]
        rng.shuffle(other)
        for k, source in zip(group, other):
            new[k] = masks[source]
    return new


def donor_pools(texts):
    """Texts of the same split, panel and language, or panel if there is only one."""
    near, wide = defaultdict(list), defaultdict(list)
    for i, text in enumerate(texts):
        near[text["cell"], text["lang"]].append(i)
        wide[text["cell"]].append(i)
    return [near[t["cell"], t["lang"]] if len(near[t["cell"], t["lang"]]) > 1
            else wide[t["cell"]] for t in texts]


def donated(texts, paths, pools, rng):
    """Read each text at the positions found in some other text."""
    result = []
    for i, text in enumerate(texts):
        pool = pools[i]
        j = pool[rng.randrange(len(pool))]
        while j == i and len(pool) > 1:
            j = pool[rng.randrange(len(pool))]
        result.append([p for p in paths[j] if p < len(text["tokens"])])
    return result


def chance(value, others):
    return (1 + sum(other >= value for other in others)) / (1 + len(others))


def holm(values):
    result, last = {}, 0.0
    order = sorted(values, key=values.get)
    for i, key in enumerate(order):
        last = max(last, min(1.0, (len(order) - i) * values[key]))
        result[key] = last
    return result


# ---------------------------------------------------------------- the output

def write_table(path, rows):
    with open(path, "x", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=list(rows[0]) if rows else ["empty"])
        writer.writeheader()
        writer.writerows(rows)


def write_tabs(path, head, rows):
    with open(path, "x", encoding="utf-8", newline="\n") as target:
        for row in [head, *rows]:
            target.write("\t".join(str(cell) for cell in row) + "\n")


def held_words(texts, paths, complete, borrowed, borrowed_complete, words, masks,
               pairs, forms_path):
    """Written words of every held BB and BH text, checked against the index."""
    size, chosen, need = len(masks), [], {}
    for i, text in enumerate(texts):
        if text["cell"][0] != HELD or text["panel"] not in CLAIMS or not paths[i]:
            continue
        chosen.append(i)
        end = paths[i][-1]
        need[text["pin"]] = (set(paths[i]) | set(borrowed[i][-ITEM:])
                             | set(range(max(0, end - ITEM + 1), end + 1)))
    forms = read_forms(forms_path, need)
    rows, ready, failed = [], [], []
    for i in chosen:
        text, places, tokens = texts[i], paths[i], texts[i]["tokens"]
        count, written = forms[text["pin"]]
        agree = sum(mask(written[p][2]) == masks[tokens[p]] for p in written)
        # The index may spell some letters its own way, so agreement need not be full.
        aligned = (count == len(tokens) and len(written) == len(need[text["pin"]])
                   and agree >= ALIGNED * len(written))
        if not aligned:
            failed.append([text["pin"], len(tokens), count, agree, len(written)])
            continue
        seen, new, joins = 0, [], []
        for n, p in enumerate(places):
            new.append(spell(masks[tokens[p]] & ~seen))
            seen |= masks[tokens[p]]
            if n == 0:
                joins.append("start")
            elif p == places[n - 1] + 1:
                joins.append("beside")
            else:
                known = (tokens[places[n - 1]] * size + tokens[p]) in pairs
                joins.append("attested" if known else "new")
        rows.append([
            text["pin"], text["family"], text["panel"], text["lang"],
            "yes" if complete[i] else "no",
            " ".join(written[p][2] for p in places),
            " ".join(f"{written[p][0]}:{written[p][1]}" for p in places),
            " ".join(str(p + 1) for p in places),
            " ".join(new), " ".join(joins),
            " ".join(words[tokens[p]] or "?" for p in places),
        ])
        if (complete[i] and borrowed_complete[i]
                and len(places) >= ITEM and len(borrowed[i]) >= ITEM):
            ready.append((i, written))
    return rows, ready, {"texts": len(chosen), "written": len(rows),
                         "not_aligned": failed}


def reading_sheets(ready, texts, paths, borrowed, rng):
    """Four sheets. Each text appears on every sheet, as a different kind."""
    chosen = []
    for panel in CLAIMS:
        group = [entry for entry in ready if texts[entry[0]]["panel"] == panel]
        group.sort(key=lambda entry: hashlib.sha256(
            (SEED + texts[entry[0]]["pin"]).encode()).hexdigest())
        chosen += group[:PER_PANEL]
    sheets = [[] for _ in KINDS]
    for n, (i, written) in enumerate(chosen):
        last = paths[i][-ITEM:]
        end = paths[i][-1]
        places = {
            "rule": last,
            "borrowed": borrowed[i][-ITEM:],
            "shuffled": rng.sample(last, len(last)),
            "prose": list(range(end - ITEM + 1, end + 1)),
        }
        for j, kind in enumerate(KINDS):
            line = " ".join(written[p][2] for p in places[kind])
            sheets[(n + j) % len(KINDS)].append((line, texts[i], kind, places[kind]))
    key = []
    for number, sheet in enumerate(sheets, 1):
        rng.shuffle(sheet)
        for n, (line, text, kind, places) in enumerate(sheet, 1):
            key.append([f"{number}-{n:02d}", text["pin"], text["panel"], kind,
                        " ".join(str(p + 1) for p in places)])
    return sheets, key, Counter(texts[i]["panel"] for i, _ in chosen)


def main(raw, out):
    raw, out = Path(raw), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    present = [name for name in FILES if (out / name).exists()]
    if present:
        raise SystemExit(f"{out} already has {present}")
    example = worked_example()

    # Read the texts and the word pairs of the reference families.
    catalogue = read_catalogue(raw / "records.csv")
    wanted, families = choose(catalogue)
    vocab, texts, same, short, absent = load_texts(raw / "records.tsv", catalogue, wanted)
    if not texts:
        raise SystemExit("No text meets the conditions.")
    words, stated = read_words(raw / "forms-index.tsv", vocab)
    values = compare_values(words, stated)
    masks = [mask(word) if word else 0 for word in words]
    pairs, counts, reference = read_reference(raw / "records.tsv", catalogue, vocab)
    size = len(vocab)

    # Apply the rule once.
    results = [kept(text["tokens"], masks) for text in texts]
    paths = [places for places, _ in results]
    complete = [seen == ALL_SEEN for _, seen in results]
    observed = score(texts, paths, pairs, size)

    # Three comparisons on the same texts.
    runs = {name: [] for name in CONTROLS}
    strata = make_strata(masks, counts)
    pools = donor_pools(texts)
    draw = {name: random.Random(f"{SEED}:{name}") for name in CONTROLS}
    borrowed = borrowed_complete = None
    for run in range(RUNS):
        other = borrow(masks, strata, draw["letters"])
        found = [kept(text["tokens"], other) for text in texts]
        if run == 0:
            borrowed = [places for places, _ in found]
            borrowed_complete = [seen == ALL_SEEN for _, seen in found]
        runs["letters"].append(score(texts, [p for p, _ in found], pairs, size))
        runs["positions"].append(
            score(texts, donated(texts, paths, pools, draw["positions"]), pairs, size))
        mixed = [draw["order"].sample(places, len(places)) for places in paths]
        runs["order"].append(score(texts, mixed, pairs, size))

    # What the score does when real neighbours are put into the joins.
    planted = {share: score(texts, paths, pairs, size, share,
                            random.Random(f"{SEED}:plant:{share}")) for share in PLANTS}

    signals, decisions = [], {}
    for cell in sorted(observed):
        value, number = observed[cell]
        row = {"split": cell[0], "panel": cell[1], "texts": number,
               "rule": round(value, 5)}
        against, better = {}, True
        for name in CONTROLS:
            others = [run[cell][0] for run in runs[name] if cell in run]
            against[name] = others
            middle = sum(others) / len(others) if others else 0.0
            better = better and bool(others) and value > middle
            row[f"{name}_mean"] = round(middle, 5)
            row[f"{name}_highest"] = round(max(others), 5) if others else ""
            row[f"{name}_p"] = round(chance(value, others), 5)
        # A result has to beat every comparison, so the largest p-value counts.
        row["p"] = max(row[f"{name}_p"] for name in CONTROLS)
        for share in PLANTS:
            amount = planted[share][cell][0]
            row[f"planted_{share}"] = round(amount, 5)
            row[f"planted_{share}_p"] = round(
                max(chance(amount, against[name]) for name in CONTROLS), 5)
        signals.append(row)
        decisions[cell] = (number, row["p"], better)

    # The decision uses the held families only. The first look must point the same way.
    tested = {panel: decisions[HELD, panel][1]
              if decisions.get((HELD, panel), (0,))[0] >= MIN_TEXTS else 1.0
              for panel in CLAIMS}
    adjusted, verdicts = holm(tested), {}
    for panel in CLAIMS:
        number, _, better = decisions.get((HELD, panel), (0, 1.0, False))
        first = decisions.get((FIRST, panel), (0, 1.0, False))[2]
        if number < MIN_TEXTS:
            word = "too few texts"
        elif adjusted[panel] <= LEVEL and better and first:
            word = "joins exceed all three comparisons"
        else:
            word = "no advantage shown"
        verdicts[panel] = {"texts": number, "p": tested[panel],
                           "holm": round(adjusted[panel], 5), "decision": word}

    coverage = []
    for cell in sorted(families):
        group = [i for i, text in enumerate(texts) if text["cell"] == cell]
        ends = [paths[i][-1] + 1 for i in group if complete[i]]
        steps = [(p, q) for i in group for p, q in zip(paths[i], paths[i][1:])]
        shared = [len(set(paths[i]) & set(borrowed[i])) / len(paths[i])
                  for i in group if paths[i]]
        coverage.append({
            "split": cell[0], "panel": cell[1], "families": families[cell],
            "same_opening": same[cell], "short_on_reading": short[cell],
            "texts": len(group), "words": sum(len(texts[i]["tokens"]) for i in group),
            "kept_words": sum(len(paths[i]) for i in group),
            "median_kept": median(len(paths[i]) for i in group) if group else "",
            "all_28_letters": len(ends),
            "median_word_of_last_letter": median(ends) if ends else "",
            "joins_beside": sum(q == p + 1 for p, q in steps),
            "joins_skipping": sum(q != p + 1 for p, q in steps),
            "kept_also_with_borrowed_letters":
                round(sum(shared) / len(shared), 4) if shared else "",
        })

    rows, ready, written = held_words(texts, paths, complete, borrowed,
                                      borrowed_complete, words, masks, pairs,
                                      raw / "forms.tsv")
    sheets, key, in_sheets = reading_sheets(ready, texts, paths, borrowed,
                                            random.Random(f"{SEED}:sheets"))

    write_table(out / "coverage.csv", coverage)
    write_table(out / "signals.csv", signals)
    write_tabs(out / "held.tsv",
               ["pin", "family", "panel", "lang", "all_28", "written_words",
                "paragraph:word", "word_in_text", "new_letters", "join",
                "index_words"], rows)
    for number, sheet in enumerate(sheets, 1):
        write_tabs(out / f"sheet-{number}.tsv", ["item", "words"],
                   [[f"{number}-{n:02d}", entry[0]] for n, entry in enumerate(sheet, 1)])
    write_tabs(out / "sheet-key.tsv",
               ["item", "pin", "panel", "kind", "word_in_text"], key)
    result = {
        "rule": "keep a word when it brings a letter not yet counted",
        "worked_example": example,
        "settings": {"reference": REFERENCE, "first": FIRST, "held": HELD,
                     "min_words": MIN_WORDS, "same_opening": SAME_OPENING,
                     "runs": RUNS, "min_texts": MIN_TEXTS, "level": LEVEL,
                     "item": ITEM, "per_panel": PER_PANEL, "seed": SEED},
        "input": {"records_in_catalogue": len(catalogue), "chosen_but_absent": absent,
                  "word_types": size, "values": values, "reference": reference},
        "held_words": written, "texts_in_sheets": dict(in_sheets),
        "coverage": coverage, "signals": signals, "decisions": verdicts,
    }
    with open(out / "result.json", "x", encoding="utf-8") as target:
        json.dump(result, target, ensure_ascii=False, indent=1)
        target.write("\n")
    for panel in CLAIMS:
        print(panel, verdicts[panel])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -B study.py RAW OUT")
    main(sys.argv[1], sys.argv[2])
