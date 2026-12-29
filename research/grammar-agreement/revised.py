#!/usr/bin/env python3
"""Does "in it" after الذي or التي belong to the noun just before?

Usage: python3 -B revised.py RAW OUT
Reads RAW/records.csv and RAW/forms.tsv. OUT must be new or empty.
Needs study.py in the same folder and uses its clause finder unchanged.
The rule and the meaning of every result are fixed in proposal.md.
"""
import hashlib
import json
import math
import re
import sys
from collections import Counter, namedtuple
from pathlib import Path

import study

SEED = "in-it-2026-12-24"
COUNTED = (1, 2, 3)                     # splits used to count and to learn
TESTED = study.RESERVED_SPLIT           # opened only if the counts allow it

WORKS_NEEDED = 40                       # works per split, on average
AGAINST_LIMIT = 0.05                    # works where a visible gender disagrees
AUDIT_SIZE, AUDIT_FEWEST = 40, 30       # links given to readers
COMPARISONS, COMPARISONS_FEWEST = 20, 10    # less certain passages mixed in
CONTEXT = 25                            # most words shown before the cut
FIRST_PARSER = 33 / 40                  # accuracy of study.py in its audit

READER_NOTE = """# Which word is being described?

The Arabic is printed as in the source. Only the [ ] and { } are added. Square
brackets mark الذي or التي. Curly brackets mark a word that follows it and
contains a pronoun. A passage may begin or end in the middle of a sentence.

Work alone and look nothing up. For each passage fill in one row of answers.csv.

1. **described_word**: copy the word that [ ] describes. It may be beside the
   bracket, farther back, or missing. Write none if it is missing.
2. **pronoun_same**: does the pronoun in { } refer to that word? Write yes, no
   or unclear.
3. **other_word**: copy any other word that [ ] could describe instead, judging
   by grammar and sense. Write none if there is none.
4. **reason**: say in a few words what decided it.
5. **source**: name the work if you recognize it.
"""


# --- The rule --------------------------------------------------------------

def either(words):
    return "|".join(sorted(study.listed(words)))


SEPARATE = either("في من الى على عن")
THIS = either("هذا ذلك هذه تلك")
# A preposition, perhaps "this" or "that", then one word with the article.
PHRASE = re.compile(
    rf"(?:^| )[وف]?"
    rf"(?:(?:{SEPARATE}) (?:(?P<near>{THIS}) )?ال"
    rf"|[بلك](?P<joined>{THIS}) ال"
    rf"|[بك]ال|لل)"
    rf"(?P<noun>\w{{3,}})$")
IN_IT = {study.search_form("فيه"): "m", study.search_form("فيها"): "f"}

# gender is what the spelling of the noun or its demonstrative shows, if any.
Link = namedtuple("Link", "clause role noun gender passage")


def classify(clause):
    """Give a clause one of four roles, or return None.

    link       the rule: a governed noun, then الذي or التي, then "in it"
    ruled out  the same words, but a visible gender disagrees
    other      a governed noun whose clause does not open with "in it"
    open       "in it" after a word that may depend on an earlier noun
    """
    if clause.seam != "relative":
        return None
    first = IN_IT.get(clause.after_forms[0], "")
    found = PHRASE.search(" ".join(clause.before_forms[-3:]))
    if found:
        noun, this = found["noun"], found["near"] or found["joined"]
        gender = (study.GENDERED[this] if this
                  else "f" if noun.endswith("ة") else "")
        agrees = {gender, first} <= {"", clause.kind}
        if first:
            role = "link" if agrees else "ruled out"
        elif agrees and IN_IT.keys().isdisjoint(clause.after_forms[:3]):
            role = "other"
        else:
            return None
        return Link(clause, role, noun, gender, "")
    nearest, earlier = clause.before_forms[-1], clause.before_forms[-2]
    if (first == clause.kind and re.match(r"ال\w{3}", nearest)
            and not study.is_function(earlier)):
        return Link(clause, "open", nearest[2:], "", "")
    return None


def passage(written, clause):
    """The source words around a cut, with two marks added."""
    cut, last = clause.places[1], clause.places[2]
    pronoun = next(place for place in range(cut + 1, last + 1)
                   if study.search_form(written[place - 1]))
    shown = []
    for place in range(max(1, cut - CONTEXT), last + 1):
        word = written[place - 1]
        if word:
            shown.append(f"[{word}]" if place == cut
                         else f"{{{word}}}" if place == pronoun else word)
    return " ".join(shown)


# --- Reading the works -----------------------------------------------------

def collect(path, records, pins):
    """Classified clauses by work, and works whose word totals differ."""
    found, mismatched = {}, []
    for pin, paragraphs in study.works(path, pins):
        total = sum(1 for _, written in paragraphs for word in written if word)
        if total != int(records[pin]["words"]):
            mismatched.append(pin)
        clauses, _ = study.find_clauses(pin, int(records[pin]["split"]),
                                        paragraphs)
        text = dict(paragraphs)
        found[pin] = [
            link._replace(passage=passage(text[link.clause.paragraph],
                                          link.clause))
            for link in map(classify, clauses) if link]
    return found, mismatched


def unshared(path, found, everyone):
    """Drop clauses whose wording also occurs in another main record."""
    runs, seams = {}, {}
    for links in found.values():
        for link in links:
            long_keys, short_key = study.keys(link.clause)
            runs.update(dict.fromkeys(long_keys))
            seams[short_key] = None
    for pin, paragraphs in study.works(path, everyone):
        study.scan(paragraphs, pin, runs, seams)
    return {pin: [link for link in links
                  if not study.shared(link.clause, runs, seams)]
            for pin, links in found.items()}


# --- Fixed draws -----------------------------------------------------------

def draw(*parts):
    text = "|".join(map(str, (SEED,) + parts))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def in_order(pins, label):
    return sorted(pins, key=lambda pin: draw(label, pin))


def one_per_work(found, role):
    chosen = {}
    for pin, links in found.items():
        mine = [link for link in links if link.role == role]
        if mine:
            chosen[pin] = min(mine, key=lambda link: draw(
                "clause", *study.where(link.clause)))
    return chosen


# --- Counting --------------------------------------------------------------

def visible(found):
    """Works where the noun shows its gender, and those where it disagrees."""
    shown, against, pronoun = set(), set(), set()
    for pin, links in found.items():
        for link in links:
            if link.role not in ("link", "ruled out"):
                continue
            if link.gender:
                shown.add(pin)
                if link.gender != link.clause.kind:
                    against.add(pin)
            if IN_IT[link.clause.after_forms[0]] != link.clause.kind:
                pronoun.add(pin)
    return {"works_where_the_noun_shows_gender": len(shown),
            "of_these_the_relative_disagrees": len(against),
            "works_where_the_pronoun_disagrees": len(pronoun)}


def learn(found):
    """How often "in it" follows each noun. A work counts once per outcome."""
    followed, seen = Counter(), Counter()
    for links in found.values():
        for noun, role in {(link.noun, link.role) for link in links
                           if link.role in ("link", "other")}:
            seen[noun] += 1
            followed[noun] += int(role == "link")
    rates = {noun: followed[noun] / seen[noun] for noun in seen}
    commonest = max(followed, key=lambda noun: (followed[noun], noun),
                    default="")
    return rates, commonest


def compare(links, others, rates):
    """Pair clauses of one gender from two works.

    The score is above zero if the noun followed by "in it" is also the noun
    more often followed by "in it" in splits 1 to 3.
    """
    pairs = []
    for gender in "mf":
        left, right = ([side[pin] for pin in in_order(side, "pair")
                        if side[pin].clause.kind == gender]
                       for side in (links, others))
        pairs += zip(left, right)
    scored = []
    for a, b in pairs:
        known = a.noun in rates and b.noun in rates
        x, y = (rates[a.noun], rates[b.noun]) if known else (0, 0)
        scored.append((a, b, (x > y) - (x < y)))
    return scored


def pass_mark(n):
    """Fewest right answers that the first parser would reach below 5%."""
    chance = 0.0
    for right in range(n, -1, -1):
        chance += (math.comb(n, right) * FIRST_PARSER ** right
                   * (1 - FIRST_PARSER) ** (n - right))
        if chance > study.LEVEL:
            return right + 1
    return 0


# --- Files -----------------------------------------------------------------

def write_links(path, *groups):
    study.write_table(
        path, "pin split role paragraph first_word cut_word last_word "
              "relative shown_gender noun",
        [(pin, link.clause.split, link.role, link.clause.paragraph,
          *link.clause.places, link.clause.kind, link.gender, link.noun)
         for found in groups for pin in sorted(found) for link in found[pin]])


def write_packet(out, links, comparisons):
    """Mixed passages for readers. Only the key says which is which."""
    reader, private = out / "reader", out / "private"
    reader.mkdir()
    private.mkdir()
    entries = {**{pin: ("link", link) for pin, link in links.items()},
               **{pin: ("comparison", link)
                  for pin, link in comparisons.items()}}
    text, blank, key = [READER_NOTE], [], []
    for n, pin in enumerate(in_order(entries, "place"), 1):
        group, link = entries[pin]
        label = f"P{n:02d}"
        text.append(f"## {label}\n\n{link.passage}\n")
        blank.append((label, "", "", "", "", ""))
        key.append((label, group, pin, link.clause.paragraph,
                    link.clause.places[1], link.clause.before[-1]))
    (reader / "passages.md").write_text("\n".join(text), encoding="utf-8")
    study.write_table(reader / "answers.csv",
                      "passage described_word pronoun_same other_word reason "
                      "source", blank)
    study.write_table(private / "key.csv",
                      "passage group pin paragraph cut_word nearest_word", key)


def same_parser(here):
    """Is study.py the version that produced the first result?"""
    earlier = here / "summary.json"
    if not earlier.exists():
        return None
    recorded = json.loads(earlier.read_text(encoding="utf-8"))
    return (recorded.get("script_sha256", {}).get("study.py")
            == study.sha256(here / "study.py"))


def self_check():
    """Invented sentences, one for each decision. Stop if any goes wrong."""
    examples = (
        ("link", "و جلس الرجل القديم في البيت الذي فيه كتب والده منذ سنين طويلة"),
        ("link", "و رجع الولد الى هذه المدينة التي فيها بيت صديقه منذ ايام قليلة"),
        ("link", "و مر الرجل القديم كل صباح بالبيت الذي فيه كتب والده منذ سنين طويلة"),
        ("open", "و نظر الرجل الى باب البيت الذي فيه صورة قديمة من زمن والده"),
        (None, "و الناس في المدينة ينكرون الذي فيه خير لهم في كل يوم"),
        ("ruled out",
         "و جلس الرجل القديم في الحديقة الذي فيه خير كثير لكل الناس هناك"),
        ("other", "و جلس الرجل القديم في البيت الذي بناه والده قبل سنين طويلة جدا"),
    )
    rows = [(n, text.split()) for n, (_, text) in enumerate(examples, 1)]
    clauses, _ = study.find_clauses("example", 0, rows)
    roles = [getattr(classify(clause), "role", None) for clause in clauses]
    good = (roles == [role for role, _ in examples]
            and passage(rows[0][1], clauses[0]) == examples[0][1].replace(
                "الذي فيه", "[الذي] {فيه}")
            and pass_mark(40) == 38 and pass_mark(30) == 29)
    if not good:
        sys.exit("The built-in examples failed. Nothing was written.")


# --- The study -------------------------------------------------------------

def main(raw, out):
    if out.exists() and any(out.iterdir()):
        sys.exit("OUT must be new or empty")
    study.self_check()
    self_check()
    out.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve().parent
    path = raw / "forms.tsv"
    records = study.read_records(raw / "records.csv")
    barred = set(study.EXCLUDED) | {records[pin]["family"]
                                    for pin in study.EXCLUDED if pin in records}
    split_of = {pin: int(record["split"]) for pin, record in records.items()
                if pin == record["family"]}
    studied = {pin for pin in split_of
               if records[pin]["panel"] == "BH" and records[pin]["lang"] == "ar"
               and pin not in barred}

    summary = {"status": "", "reasons": []}

    def finish(status, reasons):
        summary.update(status=status, reasons=reasons)
        outputs = sorted(item for item in out.rglob("*") if item.is_file())
        summary["study_py_is_the_version_first_run"] = same_parser(here)
        summary["input_sha256"] = {name: study.sha256(raw / name)
                                   for name in ("records.csv", "forms.tsv")}
        summary["script_sha256"] = {
            name: study.sha256(here / name)
            for name in ("revised.py", "study.py", "proposal.md")
            if (here / name).exists()}
        summary["output_sha256"] = {
            item.relative_to(out).as_posix(): study.sha256(item)
            for item in outputs}
        study.write_json(out / "summary.json", summary)
        print(status)

    # Stage 1. Splits 1 to 3 only. Rows of split 4 are passed over by number.
    early, mismatched = collect(
        path, records, {pin for pin in studied if split_of[pin] in COUNTED})
    early = unshared(path, early, {pin for pin, split in split_of.items()
                                   if split != TESTED})
    counts, less_certain = (
        Counter(split_of[pin] for pin in one_per_work(early, role))
        for role in ("link", "open"))
    agreement = visible(early)
    rates, commonest = learn(early)
    summary["splits_1_to_3"] = {
        "works_with_a_link": {split: counts[split] for split in COUNTED},
        "works_with_a_comparison_passage": {split: less_certain[split]
                                            for split in COUNTED},
        "agreement": agreement,
        "nouns_learned": len(rates),
        "commonest_noun_before_in_it": commonest,
        "word_totals_differ": mismatched}
    reasons = []
    if sum(counts.values()) < WORKS_NEEDED * len(COUNTED):
        reasons.append(f"fewer than {WORKS_NEEDED} works per split have a link")
    if sum(less_certain.values()) < COMPARISONS * len(COUNTED):
        reasons.append(f"fewer than {COMPARISONS} works per split have a "
                       "comparison passage")
    if (agreement["of_these_the_relative_disagrees"]
            > AGAINST_LIMIT * agreement["works_where_the_noun_shows_gender"]):
        reasons.append("visible gender disagrees too often")
    if reasons:
        write_links(out / "links.csv", early)
        finish("stopped, split 4 not opened", reasons)
        return

    # Stage 2. Split 4, once.
    late, mismatched = collect(
        path, records, {pin for pin in studied if split_of[pin] == TESTED})
    works_read = len(late)
    late = unshared(path, late, split_of)
    links = one_per_work(late, "link")
    others = one_per_work({pin: found for pin, found in late.items()
                           if pin not in links}, "other")
    scored = compare(links, others, rates)
    without = [row for row in scored
               if commonest not in (row[0].noun, row[1].noun)]
    tests = {"all_pairs": study.tally(score for *_, score in scored),
             "without_the_commonest_noun":
                 study.tally(score for *_, score in without)}
    beyond = all(test["p"] <= study.LEVEL for test in tests.values())

    chosen = {pin: links[pin] for pin in in_order(links, "audit")[:AUDIT_SIZE]}
    unclear = one_per_work({pin: found for pin, found in late.items()
                            if pin not in chosen}, "open")
    mixed_in = {pin: unclear[pin]
                for pin in in_order(unclear, "audit")[:COMPARISONS]}
    if len(chosen) < AUDIT_FEWEST:
        reasons.append(f"{len(chosen)} links for readers, "
                       f"{AUDIT_FEWEST} needed")
    if len(mixed_in) < COMPARISONS_FEWEST:
        reasons.append(f"{len(mixed_in)} comparison passages, "
                       f"{COMPARISONS_FEWEST} needed")
    if len(mismatched) > study.MISMATCH_LIMIT * works_read:
        reasons.append("word totals differ from records.csv")

    summary["split_4"] = {
        "works_read": works_read,
        "works_with_a_link": len(links),
        "agreement": visible(late),
        "word_totals_differ": mismatched,
        "same_gender_comparison": tests,
        "noun_and_in_it_go_together_beyond_gender": beyond,
        "audit": {"links": len(chosen),
                  "different_nouns": len({link.noun
                                          for link in chosen.values()}),
                  "comparison_passages": len(mixed_in),
                  "right_needed": pass_mark(len(chosen))
                  if len(chosen) >= AUDIT_FEWEST else None}}
    write_links(out / "links.csv", early, late)
    study.write_table(
        out / "pairs.csv",
        "relative pin_with_in_it noun_with_in_it pin_other noun_other score",
        [(a.clause.kind, a.clause.pin, a.noun, b.clause.pin, b.noun, score)
         for a, b, score in scored])
    if not reasons:
        write_packet(out, chosen, mixed_in)
    finish("split 4 used, no reader packet" if reasons
           else "reader packet written, no claim until it is scored", reasons)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
