# Were the two epistles one text sent to two people?

Method for [parallels.py](parallels.py). It was written before any data file or result was available. The script has not been run or timed by its author. This page therefore reports no findings.

## Question

BH00383 ¶6 says of two epistles that they “are one” and should be gathered in one volume ([plan](../one-volume/plan.md)). One possible meaning is that they carry the same text, adapted for two recipients. That can be checked in the wording. Other meanings, such as a shared purpose or two parts of one work, cannot be settled by this test.

The prediction is specific. If the two are parallel texts, some epistle to Nabíl-i-Akbar and some epistle to a Muḥammad-‘Alí should share long, uncommon wording in the same order. The differences should fall where a person is addressed.

## What was known beforehand

* The passage and the two names, from plan.md. The name نبيل is in the word list for that reason.
* One-line summaries in map.md. Several mention parallel Tablets or changes with the address (series 21, 30, 42 and 213). They show that such texts exist. They were not used to set a threshold.
* The supplied description of the files and their totals. No text, recipient list or date was seen.

Catalogue titles, manuscripts, publications and notes are not read by the script. Recipient identifies the people. Date is copied to a table for later reading and plays no part in selection.

## Rule

**Units.** Each record is compared separately. Results are counted once per pair of catalogue families, using the best pair of records. Two records in one family are never compared. Bahá’u’lláh is compared with Bahá’u’lláh and the Báb with the Báb. Recipient tests use Bahá’u’lláh only.

**Spelling.** Matching ignores vowel marks, hamza and joiners, and unifies forms of alif, yāʾ, kāf and hāʾ. Agreement in the original written forms is reported afterwards for whole parallels and for target pairs with extended shared text.

**Rare wording.** A seed is five consecutive words found in two to eight families across the whole collection, all three authors included. It must occur once in each of the two records. Two records need twelve such seeds to be compared further.

**Alignment.** Seeds are extended to the longest exact match. The heaviest set of matches in the same order in both texts is kept. Gaps of up to 120 words are then searched for shared runs of three or more words, because common formulas cannot be seeds.

| Class | Requirement |
|---|---|
| Whole | At least 50 matched words, covering half of **both** texts |
| Contained | At least 50 matched words, covering half of the shorter text only |
| Passage | At least 50 matched words in a stretch broken only by local changes |
| Weak | Anything less |

“Whole” is the class that bears on the question. “Contained” is kept apart because a long letter may quote a Tablet sent to someone else.

**Changes of address.** A local change has at most twelve words on either side. It counts as a change of address in any of three cases:

1. The words after a call (يا, اي, ايها and similar) differ.
2. The same stem takes a different second-person ending, such as لك and لكم, or انت alternates with انتم, or تو with شما.
3. One listed personal name replaces another.

A call present in only one text is recorded separately and does not count.

**Example with invented text.** One letter reads “O Peter, hear what the river told the reeds at dawn.” Another reads “O Anna, hear what the river told the reeds at dawn.” The words after the call differ, so this is a change of address. If the only difference were “at dusk”, it would be a local change and nothing more. Both are far too short to qualify as parallel texts.

## Recipients

Catalogue names are compared after removing marks and titles.

* **Different:** no name in common, or only a common given name, with something further to distinguish each person.
* **Same:** an identical name.
* **Unclear or unknown:** reported separately and never counted as different.

For the target there are two lists for the first person. The strict list needs Nabíl-i-Akbar or a clear form of Qá’iní. The wide list accepts any Nabíl or Qá’iní, including other people of that name. The second person is any Muḥammad-‘Alí, including “Muḥammad before ‘Alí”. All candidates are listed, including those without usable text. BH00383 itself is excluded.

## How often in general

`summary.json` gives three measures, each with its denominator:

1. The share of Bahá’u’lláh families of 50 words or more, with a known recipient, that have a whole parallel to someone else. The five supplied splits show how much this varies.
2. Whole parallels per million pairs of families. The denominator removes only identical recipient names, so unclear pairs make this slightly low.
3. The share of real pairs of recipients linked by a whole parallel, grouped by how many pairs of texts they offer. This is the fairest base rate for two named people.

One text sent to ten people makes 45 pairs. The count of connected groups is given for this reason, and the address tests use one pair per group, chosen by catalogue number.

## Controls

| Control | What it checks |
|---|---|
| Planted twins | 40 real texts copied with new names after calls and 5, 15, 30 or 45% of words edited. Shows what the method misses. |
| Reordered copies | The same 40 texts cut into 12-word pieces and shuffled. These should not be classed as whole. |
| Reverse order | The best alignment in reverse order, reported for each pair. Stock phrases alone should favour neither direction strongly. |
| Unchanged words | The share of address words inside changes against the share in the unchanged text of the same pairs. |
| Same recipient | The same measures for parallels whose catalogue recipient is identical. |
| Shuffled recipients | 499 shuffles within language and length. Shows whether the catalogue names carry information about these pairs. |
| Matched draws | 1,999 pairs of random groups with the same numbers, languages and lengths as the target lists. |
| Thresholds | Nine combinations of length and coverage, all reported. |

Planted copies do not alter the count of families for real texts. Copies made by random editing are simpler than an author’s revision, so their recovery rate is probably optimistic.

## Decision, fixed in advance

The strict list is primary. The wide list is secondary.

* **Supported:** at least one whole target pair has a change of address, and no more than 1% of matched draws do as well in the number of whole pairs.
* **Shared text only:** extended wording is found but the rule above is not met.
* **Inconclusive:** nothing is found and fewer than 80% of planted twins at 15% editing are recovered.
* **None among available texts:** nothing is found, but some catalogued candidates lack usable text.
* **None found:** nothing is found and every candidate was compared.
* **Could not test:** one side has no usable text.

If whole parallels with different recipients turn out to be common, a target pair is weaker evidence that the letter meant those two. If changes of address are no more frequent for different recipients than for the same recipient, the address reading loses its support.

## What a result would mean

**Evidence:** shared rare wording in order, the places where it changes, and the frequencies in the controls.

**Inference:** that the changes were made for the recipients. The catalogue may take a recipient’s name from the text itself, so the two are not fully independent.

**Analogy only:** that because other Tablets are parallel, these two are. A general rate cannot identify them.

A supported pair would still need a reader of Arabic and Persian, a check that neither is later than BH00383, and outside evidence for the two recipients. Even then it would show that two suitable epistles share a text. It would not show that this is what “one” meant.

## Limits

* Two texts that both quote an outside source can look parallel. Quotations confined to two families cannot be recognized as such here. The median number of families per seed helps only when others quote it too.
* A text sent to more than eight people may be missed, because its wording is no longer rare under this rule.
* Refrains cannot serve as seeds. Heavily refrained texts may be underestimated.
* Close paraphrase and translation between Arabic and Persian are not detected.
* The address rules use spelling, not grammar. Some words ending in kāf or kam are misread. The same rule applies to changed and unchanged words.
* Names of prophets and Imams count as names.
* Statistical tests treat groups as independent, which is only approximately true.

## Running and output

`python3 -B parallels.py RAW OUT`

It reads `catalog.csv`, `records.csv`, `records.tsv`, `forms-index.tsv` and `forms.tsv`, and writes only to OUT. It stops with a message if token counts disagree or an identifier is missing. Random choices use a fixed seed.

Memory is limited by design. At 8.26 million tokens the word positions take about 33 MB, the seed table 66 MB and the pair filter 34 MB, before Python’s own overhead. The filter can only overcount, so it loses no qualifying pair. Stored seeds are capped at 12 million, and the script stops rather than truncating.

| File | Contents |
|---|---|
| `summary.json` | Settings, rates, controls and the decision |
| `target_records.csv` | Every candidate, its recipient and date, and whether it could be compared |
| `target_pairs.csv` | Target pairs with at least twelve shared seeds, weak ones included |
| `pairs.csv` | All whole, contained and passage pairs |
| `sites.csv` | Paragraph and word positions of address changes, plus every local change in target pairs with extended shared text |
| `thresholds.csv` | Counts at the nine thresholds |

Positions start at 1. A length of zero marks words present only in the other text. Paragraph numbers follow `forms.tsv` where its paragraph lengths agree with `records.tsv`. `summary.json` says how many reported records agree. No source wording is written to OUT.
