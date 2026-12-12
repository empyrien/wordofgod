# A search for language carried by recurring words

**[The six prayers](six.md).** A sequence of nineteen letters in the Báb’s third prayer spells the names heading all six. The Princeton copy lets us compare the two halves of every petition. The comparison explains why the digital text initially gave uneven repetitions.

**[Three visitations](visits.md).** In a visitation by Bahá’u’lláh for the Báb, the end of each invocation advances the alphabet by a letter. Two prayers of the Báb sustain related rhymes. We checked how much wording they share and where different copies change the sequence.

These results concern composition. Neither provides an independent new message. Here are the searches that produced them.

## Words in different parts of one work

To find dispersed words without guessing a sentence, ask a work to provide its own comparison. Select a fixed marker, for instance **الدعاء**, and list the words immediately before it. Separately choose another marker and read one letter at a time. Can the letters spell the entire list, or a long section of it, in order?

We [fixed the conditions](inside-plan.md) after finding the example in the six prayers. The source and target words may not share any word position. The marker may consist of one, two or three words and the selected words may come immediately before or after it. The comparison can also use the first two or final two word positions of consecutive paragraphs, one position throughout. Require at least three consecutive complete words of at least two letters each, fourteen letters in all, with seven distinct characters. No dictionary, transposition or guessed word break is needed. This is a discovery procedure. A passage with no repeated marker or a new phrase whose words do not recur in a list could be missed entirely.

| Inventory group | Records examined | With a usable letter stream | Letter starts | Whole-word list starts | Matches |
|---|---:|---:|---:|---:|---:|
| Báb | 651 | 538 | 16,043,517 | 3,186,580 | 19 |
| Bahá’u’lláh | 11,661 | 6,112 | 9,266,317 | 2,733,187 | 0 |

Every match is in BB00038. One gives all six names, nine give the final five and nine give the final four. They overlap. The six headings supply word positions **138, 811, 1444, 2042, 3248, 5086**. The thirty-four words carrying the letters all occur between positions **1460 and 1739**. One marker in this series is printed as اسالك after normalization. Repeated letters were collapsed. [All positions](inside.json)

The result for Bahá’u’lláh applies to this precise search. Almost half the BH records were too short or lacked a suitable stream. The millions of starting positions reuse much of the same text. They do not represent independent trials.

## How we first found the two cases

The [first search](plan.md) used all BB records and BH records whose IDs end in 0–6. At each recurring marker take the previous or following word. Also try paragraph starts and ends. Extract first letters, last letters, second letters, or first letters after removing initial ال. Require a match to three or more consecutive whole words somewhere in a single development paragraph, with at least fourteen letters and seven different characters. This reference can include the source itself. The algorithm saves a longest hit for each start, with a single pointer in case of ties.

The [second search](reserve-plan.md) applied the procedure to BH IDs ending in 7–9 using the same development dictionary. It also tried two ways of reading repeated letters, first reducing each run to a single letter and then breaking at every singleton. The reserve had already been used for a [different question about addresses](../parallel-composition/README.md). These are searches on an existing corpus.

| Sample and reading | Candidate starts | Overlapping hits |
|---|---:|---:|
| Development, original | 14,372,856 | 1,767 |
| Development, collapse runs | 8,590,641 | 1,821 |
| Development, require runs of at least two | 8,590,641 | 0 |
| Reserved BH, original | 1,404,600 | 0 |
| Reserved BH, collapse runs | 1,044,149 | 0 |
| Reserved BH, require runs of at least two | 1,044,149 | 0 |

Each of the first two rows covers 32 distinct records with at least one match. Fifteen hits in each row come from BH01570, the only BH text with a match. Most readings reproduce alphabetic order. The remaining examples include [a Qur’ánic phrase in BB00010](https://portlandiator.github.io/PI_browser/?id=BB00010&lang=original), the [six names in BB00032](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=71&lang=original), and opening formulas in [BB00256](https://portlandiator.github.io/PI_browser/?id=BB00256&lang=original) and [BB00070](https://portlandiator.github.io/PI_browser/?id=BB00070&lang=original). Collapsing runs also found the six names in BB00038. We did not supply them as a target. The program matched them to BB00032, paragraph 71, word 35.

[Development readings](development.json) · [Repeated-letter readings](repetitions.json) · [Reserved records](reserve.json) · [The comparison of visitations](visits.md) · [The manuscript of the six prayers](six.md)

## Reproduction

Use the [pinned collection](../partial-inventory/snapshot.json) and Python 3.9 or later. From the repository root run the commands below. They verify the stored output rather than replacing it. The direct search also checks a synthetic example. The comparison of dispersed words must recover BB00038. The manuscript checks require visual inspection. The code records the manual readings separately from machine-derived results.

```sh
collection=../PI_browser/data/collection
for script in read reserve visits rhyme six inside
do
  python3 -B "research/letter-streams/$script.py" "$collection" || exit 1
done
```

[Original search](read.py) · [Repetition and reserve](reserve.py) · [Section alignment](visits.py) · [Rhyme clusters](rhyme.py) · [Six names](six.py) · [Dispersed words](inside.py)
