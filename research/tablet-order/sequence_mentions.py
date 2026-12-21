"""Descriptive title and recognition-formula scan of pinned PI paragraphs."""

import sys
from collections import Counter, defaultdict
from itertools import chain, permutations

from materials import cache, family, save, stable, tokens

PLURAL = ("اشراقات", "طرازات", "تجليات")
SINGULAR = ("اشراق", "طراز", "تجلي", "معرفت")
BOOKS = {
    "BH00053": (54, 56, 58, 60, 62, 64, 66, 68, 72),
    "BH00308": (8, 10, 13, 17, 21, 24),
    "BH00668": (10, 12, 14, 15),
}
AUTHORS = ("BH", "BB", "AB")
TARGETS = ("ربه", "الله")
ADJACENT = {
    "recipient's earlier tablet": "لوح قبل خود",
    "prohibition of sword, corruption and contention": "منع سيف وفساد وجدال",
    "Lawḥ-i-Burhán": "لوح برهان",
    "love, fellowship and unity": "بمحبت والفت واتحاد كل",
}


# Manual readings of local contexts. All other two-term rows use common nouns.
TITLE_LISTS = {
    (
        "BH05904",
        5,
    ): "Supply the named and other Tablets with the Ḥaydar-‘Alí Tablet to the ambassador.",
    (
        "BH11577",
        13,
    ): "Approves the recipient’s intent to collect Tablets, among other works and topics.",
    ("AB00304", 6): "Consult for teachings on unity.",
    ("AB01911", 2): "Examples of Tablets giving teachings, counsel and admonitions.",
    ("AB00774", 10): "Reports translations and print publication.",
    ("AB02206", 2): "Instruction on supplying Tablets.",
    ("AB02275", 2): "Read the Tablets to understand the teachings.",
    ("AB03276", 3): "Circulate the translated Tablets among the friends.",
    ("AB00138", 7): "Consult the epistles for understanding.",
    ("AB00276", 11): "Consult the Tablets for the teachings.",
    ("AB03091", 3): "Copy and send texts for the public library.",
    ("AB00043", 10): "Act according to the named Tablets.",
    (
        "AB11671",
        1,
    ): "Conditional proposal to print translations with originals and send abroad.",
    ("AB02798", 2): "Read the Tablets and put their counsel into practice.",
    (
        "AB12228",
        2,
    ): "Prepare two calligraphic copies of a collection including these titles.",
    ("AB12265", 7): "Anticipates an effect from translation in Germany.",
    ("AB00397", 3): "Read these Tablets attentively and act on the teachings.",
    ("AB09050", 2): "Identifies named works.",
    ("AB00648", 4): "Identifies teachings with the named works.",
    ("AB02910", 1): "Names Tablets for a later stage of translation.",
    ("AB03380", 4): "Translate into Hindi and publish selected works.",
    ("AB00084", 7): "Refers to teachings in the Tablets.",
    ("AB00181", 3): "Consult their prohibitions of contention and war.",
    ("AB00181", 4): "Consult the texts on prohibitions of contention and war.",
    ("AB00181", 7): "Cites Tablets in a discussion of Aqdas and Bayán laws.",
    ("AB00546", 6): "Read translations at gatherings and explain them.",
    ("AB11829", 2): "Instruction concerning the named Tablets.",
    ("AB01509", 2): "Translate and send works to Lord Curzon.",
    ("AB01317", 2): "Suggests obtaining and translating works.",
    ("AB02538", 1): "Send the Tablets and a letter on unity to Lord Curzon.",
    ("AB04445", 3): "Show examples of Tablets to impartial readers.",
    ("AB10258", 3): "Translate and publish these or similar Tablets of counsel.",
}
REPEATED_PASSAGE = [("BH01752", 3), ("BH00588", 14)]
REPEATED_LIST = [("AB00181", 3), ("AB00181", 4)]


def forms(words):
    return {spelling: word for word in words for spelling in (word, "و" + word)}


def mentions(words, lookup):
    return [(i, lookup[w]) for i, w in enumerate(words, 1) if w in lookup]


def count(summary, hits):
    counts = Counter(word for _, word in hits)
    for word, n in counts.items():
        summary["paragraphs_with"][word] += 1
        summary["tokens"][word] += n
    summary["distinct_terms"][len(counts)] += 1


def windows():
    return {
        scope: dict(
            paragraphs_with=Counter(dict.fromkeys(SINGULAR, 0)),
            tokens=Counter(dict.fromkeys(SINGULAR, 0)),
            distinct_terms=Counter(dict.fromkeys(range(len(SINGULAR) + 1), 0)),
        )
        for scope in ("first_15_joined_words", "full")
    }


def count_windows(summary, hits):
    count(summary["first_15_joined_words"], [hit for hit in hits if hit[0] <= 15])
    count(summary["full"], hits)


def parallel_hits(words):
    for i in range(len(words) - 3):
        if words[i] not in ("من", "ومن", "فمن") or words[i + 1] != "عرف":
            continue
        if words[i + 2] != "نفسه":
            continue
        for j in range(i + 3, min(i + 9, len(words) - 1)):
            if words[j] not in ("عرف", "وعرف", "فعرف"):
                continue
            if words[j + 1] not in TARGETS:
                continue
            middle = words[i + 3 : j]
            exact = (
                words[i] in ("من", "ومن") and middle == ("فقد",) and words[j] == "عرف"
            )
            yield dict(
                kind="exact" if exact else "bounded_variant",
                joined_word=i + 1,
                target=words[j + 1],
                anchor=" ".join(words[i : j + 2]),
            )


def occurrences(words, phrase):
    term = tuple(phrase.split())
    return [
        i + 1
        for i in range(len(words) - len(term) + 1)
        if words[i : i + len(term)] == term
    ]


def opening_rows(source):
    rows = []
    coverage = windows()
    singular = forms(SINGULAR)
    for (pin, numbers), title in zip(BOOKS.items(), SINGULAR[:3], strict=True):
        for ordinal, paragraph in enumerate(numbers, 1):
            label = source[pin, paragraph]
            assert label[0] == title
            joined = label
            body_paragraph = paragraph
            if len(label) == 2:
                body_paragraph += 1
                joined += source[pin, body_paragraph]
            hits = mentions(joined, singular)
            count_windows(coverage, hits)
            rows.append(
                dict(
                    pin=pin,
                    section=ordinal,
                    label_paragraph=paragraph,
                    body_paragraph=body_paragraph,
                    body_hits=[hit for hit in hits if hit[0] > 2],
                    first_15_hits=[hit for hit in hits if hit[0] <= 15],
                    full_hits=hits,
                    joined_word_count=len(joined),
                )
            )
    assert len(rows) == 19
    return dict(rows=rows, coverage=coverage)


def main(core, ab):
    plural, singular = forms(PLURAL), forms(SINGULAR)
    headings = {
        (pin, p)
        for pin, numbers in BOOKS.items()
        for number in numbers
        for p in (number, number + 1)
    }
    first_opening_source = {}
    plural_rows, parallels = [], []
    raw, exact_unique = ({k: windows() for k in AUTHORS} for _ in range(2))
    bh_other_raw, bh_other_unique = windows(), windows()
    bh_other_seen = set()
    bh_other_paragraphs = 0
    cooccurrences = []
    paragraphs = Counter()
    documents = {k: set() for k in AUTHORS}
    seen = {k: set() for k in AUTHORS}
    for pin, paragraph, normalized in chain(cache(core), cache(ab, absource=True)):
        author = pin[:2]
        if author not in AUTHORS:
            continue
        words = tokens(normalized)
        if (pin, paragraph) in headings:
            first_opening_source[pin, paragraph] = words
        paragraphs[author] += 1
        documents[author].add(pin)
        singular_hits = mentions(words, singular)
        count_windows(raw[author], singular_hits)
        digest = stable(" ".join(words))
        if digest not in seen[author]:
            seen[author].add(digest)
            count_windows(exact_unique[author], singular_hits)
        if author == "BH" and pin not in BOOKS:
            bh_other_paragraphs += 1
            count_windows(bh_other_raw, singular_hits)
            if digest not in bh_other_seen:
                bh_other_seen.add(digest)
                count_windows(bh_other_unique, singular_hits)
        if {term for _, term in singular_hits} >= set(SINGULAR[:3]):
            cooccurrences.append(dict(pin=pin, paragraph=paragraph, hits=singular_hits))
        hits = mentions(words, plural)
        order = tuple(word for _, word in hits)
        if len(set(order)) >= 2:
            anchors = [" ".join(words[max(pos - 4, 0) : pos + 3]) for pos, _ in hits]
            plural_rows.append(
                dict(
                    pin=pin,
                    paragraph=paragraph,
                    family=family(pin),
                    digest=digest,
                    lexical_hits=hits,
                    title_context=TITLE_LISTS.get((pin, paragraph)),
                    nouns_or_titles="tablet_titles"
                    if (pin, paragraph) in TITLE_LISTS
                    else "common_nouns",
                    anchors=anchors,
                    complete_order=order
                    if len(set(order)) == len(order) == 3
                    else None,
                    adjacent_categories={
                        category: locations
                        for category, phrase in ADJACENT.items()
                        if (locations := occurrences(words, phrase))
                    },
                )
            )
        if author == "BH" and "نفسه" in words:
            parallels.extend(
                dict(
                    pin=pin,
                    paragraph=paragraph,
                    digest=digest,
                    preceding_anchor=" ".join(
                        words[max(0, hit["joined_word"] - 5) : hit["joined_word"] - 1]
                    ),
                    **hit,
                )
                for hit in parallel_hits(words)
            )
    save(
        "sequence-mentions.json",
        dict(
            method={
                "scope": "Pinned PI BH/BB and AB inputs. Descriptive, after the openings were seen.",
                "tokens": "Exact normalized joined words, allowing one prefixed و (including an originally standalone و joined by materials.tokens). No other affixes.",
                "openings": "The paragraph containing the label is counted including its two label words. Where it has only the label, the next paragraph is appended for the opening scan. The corpus scan retains original paragraphs.",
                "deduplication": "Exact equality of complete normalized joined paragraphs. Per-author for singular counts, across all authors for plural rows. Related families and contextual duplicate judgments are also reported.",
                "complete_order": "Exactly one of each plural token in the paragraph. Contextual title status is reviewed separately.",
                "parallel_variants": "من/ومن/فمن عرف نفسه followed within six intervening words by عرف/وعرف/فعرف ربه/الله. Exact allows an optional initial و. This bounded lexical scan omits looser paraphrases.",
            },
            corpus={
                author: dict(
                    paragraphs=paragraphs[author],
                    unique_paragraphs=len(seen[author]),
                    documents=len(documents[author]),
                    raw=raw[author],
                    exact_unique=exact_unique[author],
                )
                for author in AUTHORS
            },
            openings=opening_rows(first_opening_source),
            bh_excluding_three_opening_works=dict(
                paragraphs=bh_other_paragraphs,
                unique_paragraphs=len(bh_other_seen),
                raw=bh_other_raw,
                exact_unique=bh_other_unique,
            ),
            corpus_singular_all_three=cooccurrences,
            plural=plural_report(plural_rows),
            bh_recognition_parallels=parallels,
        ),
    )


def plural_report(rows):
    by_address = {(row["pin"], row["paragraph"]): row for row in rows}
    assert TITLE_LISTS.keys() <= by_address.keys()
    assert all(row["title_context"] for row in rows if row["complete_order"])
    exact_groups = defaultdict(list)
    family_groups = defaultdict(list)
    for row in rows:
        address = [row["pin"], row["paragraph"]]
        exact_groups[row["digest"]].append(address)
        family_groups[row["family"]].append(address)
    return dict(
        rows=rows,
        raw_counts={
            author: sum(row["pin"].startswith(author) for row in rows)
            for author in AUTHORS
        },
        title_context_counts={
            author: sum(
                row["pin"].startswith(author) and bool(row["title_context"])
                for row in rows
            )
            for author in AUTHORS
        },
        context_review={
            "distinct_passages": len(exact_groups) - 1,
            "distinct_after_also_collapsing_the_repeated_list": len(exact_groups) - 2,
            "variant_copies_of_same_prayer": REPEATED_PASSAGE,
            "same_five_title_list_repeated_in_one_document": REPEATED_LIST,
            "same_filtered_order_with_different_other_titles_in_same_document": [
                ("AB00181", 7)
            ],
            "scope": "No further copies or direct title-list quotations identified in the reviewed candidates. Shared topical references and congruent lists across documents alone do not establish a duplicate.",
            "directions": "Several lists direct the reader to consult, collect, copy, circulate, translate or publish a group of Tablets. No reviewed list gives a concatenation, numerical ratio or sequence-reading instruction.",
        },
        exact_unique_paragraphs=len(exact_groups),
        exact_duplicate_groups=[
            group for group in exact_groups.values() if len(group) > 1
        ],
        family_groups=dict(family_groups),
        complete_orders=[
            dict(
                order=order,
                raw=sum(row["complete_order"] == order for row in rows),
                after_repeated_list=sum(
                    row["complete_order"] == order
                    and (row["pin"], row["paragraph"]) != REPEATED_LIST[-1]
                    for row in rows
                ),
                distinct_document_families=len(
                    {row["family"] for row in rows if row["complete_order"] == order}
                ),
                consecutive=sum(
                    row["complete_order"] == order
                    and row["lexical_hits"][-1][0] - row["lexical_hits"][0][0] == 2
                    for row in rows
                ),
                exact_unique=len(
                    {row["digest"] for row in rows if row["complete_order"] == order}
                ),
            )
            for order in permutations(PLURAL)
        ],
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
