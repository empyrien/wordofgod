# What changes when a passage is used again for someone else?

Method for [recast.py](recast.py). Written before any run. The corpus was not in the folder, so **there are no findings here**. The invented checks inside the script were traced by hand only.

## Short answer

**A partial grammar can be tested. One example cannot supply it.** The Tablet of Wisdom repeated in BH00653 shows that a passage can be recited again. It cannot show what usually changes. For that we need many reused passages, a comparison with ordinary words, and passages kept back for a final test.

Two limits apply from the start:

* We can see that words are **absent from one text**. Calling them *omitted* requires knowing which text came first. The script does so only where the catalogue years do not overlap.
* “Specific address is preserved” can mean two things. The same call may be kept word for word, or a different call may be equally specific. These are counted separately. A name kept unchanged in a letter to someone else may point to quotation.

## What was known beforehand

* The three records in the request: BH00223, BH00653 ¶¶11–14 and BH00475 ¶11. I have not read them here. From general published knowledge, the Tablet of Wisdom was addressed to Nabíl-i-Akbar, whose given name was Muḥammad. Both names are on the list below as common names.
* The notes in this folder. [map.md](../landscape/map.md) mentions parallel Tablets or changes of address in series 30, 42 and 213.

Those three records, and the related BB00461, BB00674 and BB00675 from [units.md](../ordered-pieces/units.md), are excluded from every test. So is any group of passages that touches their families. BB00373 is skipped because units.md skips it.

**Before the first run:** the notes do not give record numbers for series 30, 42 and 213. Please add them to `KNOWN` at the top of the script. Otherwise known cases could enter the test.

## What is tracked

The lists were fixed from general grammar, without consulting a source passage.

| Kind | Examples |
|---|---|
| Call | يا, ايها, and Persian اي, with the term that follows |
| Second person | انت, لك, كتابك, كتابكم; Persian تو, شما |
| Address to God | The same forms after الهي, يا رب and similar |
| Name outside a call | A listed personal name in the running text |
| Filler | The 200 words found in the most text families |
| Other words | Everything else |

A second-person form belongs to the latest call in its paragraph. If there is none, it is marked unresolved and stays out of the main test.

Each call has a grade: **N** named, **D** one person described (“O thou who gazest”) or a name not on the list, **P** a group. Calls to God, to things and with ambiguous epithets are kept apart.

## Finding reused passages

The search compares texts by the same author in different catalogue families. It looks for six-word sequences found in two to eight families. A passage needs eight of these in order and at least 40 identical words. Gaps of up to 12 words are scored as local changes. Longer gaps are set aside and counted.

Vowel signs, hamza, letter variants, word spacing and, in most cases, an added “and” do not count as changes. Other spelling differences do, for every kind of word alike. A passage is set aside if at least half its matching sequences also occur in another author’s texts, since both letters may be quoting a third source.

Passages that overlap, or that link the same two families, form one group. **Each group counts once**, through one passage chosen without looking at its changes. Catalogue recipients are marked same, different or unclear, and unclear cases are not tested.

## Four questions, fixed in advance

They are decided on Bahá’u’lláh’s texts in splits 3 and 4 only, using passages whose catalogue recipients differ. Splits 0–2 are for exploration. A group takes the split of its lowest-numbered family. Each question needs at least 20 groups, and question 2 needs 20 of each kind. Otherwise the answer is “could not test”.

| Question | Supported if |
|---|---|
| 1. Do calls and second-person words change more than the rest of the passage? | The excess is larger than for address to God, and p ≤ 0.01 when the changes are shifted along the passage |
| 2. Is this stronger when recipients differ? | It exceeds the excess for the same recipient, p ≤ 0.01 |
| 3. When a call is replaced, is its grade kept? | Agreement beats both comparisons below, each p ≤ 0.01 |
| 4. Do rules learned from splits 0–2 predict which words change in splits 3–4? | Ranking of at least 0.60 (0.50 is chance), and better than word frequency alone in both splits |

**A reliable grammar would need 1, 2 and 4.** Question 3 is the test of preserved specificity. It is separate and could succeed or fail alone.

Question 3 is the easiest to misread. Two letters to individuals will both tend to use individual calls, so agreement alone means little. The first comparison exchanges replacement calls between passages in the same language. The second draws calls from elsewhere in the same two letters. The same name respelled or extended is not counted as agreement.

## Controls

| Control | What it checks |
|---|---|
| Address to God | Should not follow the human recipient |
| Same recipient | Ordinary variation between copies and versions |
| Words of similar frequency | Whether rare words simply vary more |
| Shifted changes | Changes come in clusters, and so do calls |
| Planted copies | Sixty real windows, edited on the address or anywhere. The first set should be detected, the second should not. |
| Known repetition | Whether the search finds BH00223 in BH00653 ¶¶11–14 |
| Near copies; recitation cues | The main result without each |

If the planted or known example is missed, a negative answer says little.

## The result in terms of language

Arabic, Persian and mixed or unlabelled pairs are reported separately. For each, the files support sentences of this form, with the blanks filled from the counts:

> In __ Arabic passages used for different people, __ calls were kept, __ were replaced by a call of the same grade, __ by a different grade, and __ appear in one text only. Singular “thee” became plural __ times and third person __ times.

`number_agreement` asks whether a call that moves from one person to a group brings the pronouns with it. `gender_mark_on_kept_forms` counts places where the letters agree but the written vowel changes between masculine and feminine. Both are descriptive.

Do not compare the Arabic and Persian rates directly. Persian address is often carried by verb endings, which the script does not read.

## What a result would mean

* **Evidence:** shared wording in order, the places where it differs, and the rates in the controls.
* **Inference:** that the author made a change *for* the new recipient. Copyists, editors and different versions can also change a call. The catalogue may take a recipient’s name from that same call, so the two are not independent.
* **Analogy only:** that other passages behave like the Tablet of Wisdom, or that a pattern in Bahá’u’lláh holds for the Báb. The Báb’s texts are reported without a decision.

This is a study of composition and transmission. It produces no new reading.

## Limits

* Labels rest on spelling, not grammar. Imperatives and verb endings are missed. على and علي look the same.
* Persian يا usually means “or”. It counts as a call only at the start of a paragraph or before a listed term, so some Persian calls are lost.
* Names not on the list are graded D. This blurs N and D.
* A reused passage often begins with its call. If that call changed, the match starts after it. Such calls are counted under `calls_just_before_passage` and are not tested.
* Close paraphrase, translation and texts repeated in more than eight families are missed. The passages found are the more faithful ones, so change is probably underestimated.
* One person catalogued under two names can be counted as two people.
* Dates outside 1830–1929, including Hijri years, are ignored.
* Groups are treated as independent, though one letter may supply several.

## Running and reading

`python3 -B recast.py RAW OUT`

It reads `records.csv`, `forms.tsv` and `catalog.csv`. The other two files are not needed. It stops if its invented examples fail. Running time and memory have not been measured.

Read in this order:

1. `summary.json`: controls, settings and numbers of passages.
2. `explore.json` and `explore_sites.csv`: splits 0–2. Check a sample of labels against the source here.
3. `reserved.json` and `reserved_sites.csv`: the test and its `decision`. If a rule is changed after opening these, the result is exploratory.
4. `known.json`: the Tablet of Wisdom under the same rules, for comparison only.

`passages.csv` lists every passage found, without outcomes. OUT contains labels, counts and paragraph:word coordinates, and no source wording. A supported result would still need readers of Arabic and Persian to check the listed places.
