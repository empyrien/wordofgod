# The written formulas and the corpus comparison

[Study plan](plan.md) · [Orthographic counts](orthography.csv) · [Ordered words](word-orders.csv) · [Corpus counts](survey.csv)

## What counts as a division?

Count alif with hamza or waṣla as alif. Ignore vowel marks, including shadda and superscript alif, for the base-letter count. Start a new component at every space and after an alif or wāw whenever another letter follows within the word. These letters join to a preceding letter where possible and do not join to the following one. The other letters here, lām and hā, can join in both directions. Thus **هو** is one component, and **وه** would be two. A lām followed by alif normally takes the specific lām-alif ligature **لا**. The alternate unit count explicitly counts each such pair as one unit. Components describe ordinary Arabic joining, so pen lifts, calligraphic flourishes, ink bridges and spaces added by the editor can alter what one physically sees.

| Expression | Words | Base letters | Distinct base letters | Lām-alifs | Units treating lām-alif as one | Connected components |
|---|---:|---:|---:|---:|---:|---:|
| لا إله إلا الله | 4 | 12 | 3 | 2 | 10 | 7 |
| الله لا إله إلا هو | 5 | 14 | 4 | 2 | 12 | 8 |

Within each word, the four-word expression divides **لا / ا / له / ا / لا / ا / لله** in reading order. The five-word expression divides **ا / لله / لا / ا / له / ا / لا / هو**. The inventories are five alifs, five lāms and two hās in the first, and the same five alifs and five lāms with three hās and one wāw in the second. The latter has twelve units only under the alternate ligature convention. Its first word and final **هو** also account for the difference in component count.

All 24 and 120 permutations of the respective word inventories remain possible from the word counts alone. Each formula uses distinct words. [Orthography.py](orthography.py) also enumerates every distinct arrangement of the base letters and inserts word breaks at the original lengths. These are combinatorial alternatives and can include nonwords.

| Expression | Letter orders at fixed word lengths | Same total number of components | Same component lengths at each word |
|---|---:|---:|---:|
| Four words | 16,632 | 7,056 | 126 |
| Five words | 1,009,008 | 282,240 | 3,360 |

Fixing the component lengths at every location still leaves many orders. Preserving the identities and sequence of the components themselves specifies the letters.

## How often the formulas occur

| Panel | Records or editions | Single cues | Cue pairs | Four words | Five words | Four / five with no cue within 300 tokens |
|---|---:|---:|---:|---:|---:|---:|
| Shaykh Aḥmad | 150 | 12 | 0 | 145 | 10 | 145 / 10 |
| Siyyid Káẓim | 149 | 32 | 8 | 390 | 11 | 387 / 11 |
| The Báb | 617 | 11 | 0 | 422 | 259 | 422 / 258 |
| The Báb, additional records | 34 | 0 | 0 | 5 | 1 | 5 / 1 |
| Bahá’u’lláh | 11,417 | 3 | 0 | 22 | 128 | 22 / 128 |
| Bahá’u’lláh, additional records | 244 | 1 | 0 | 3 | 3 | 3 / 3 |
| ‘Abdu’l-Bahá | 10,908 | 4 | 0 | 10 | 1 | 10 / 1 |

Every formula occurrence is wholly within one paragraph. None shares a paragraph with a two-cue span, and none is within 300 tokens of a two-cue span. Six four-word occurrences in the earlier editions share the paragraph of a single cue. The 300-token extension retains three, all in SK005 ¶320, where the discussion moves from the alifs of the basmala to the profession of unity. None of these three is within 100 tokens. No formula occurs in a span across exactly two consecutive paragraphs with a cue. The sole overlap at 100 tokens, BB00032 ¶¶66–68, spans three paragraphs. [All positions and counts](survey.csv) · [SK005](https://oceanoflights.org/sayyid-kazim-rashti-005-ar/)

## What the controls say

* In Siyyid Káẓim's SK006 ¶835 and SK090 ¶24, a group of seven letters of the alphabet is put **in correspondence with** the creed. The scheme divides 28 letters into four sets, the next corresponding to Muḥammad’s profession of prophethood. The two passages share wording. SK017 ¶31 similarly distributes 21 distinct letters of al-Fātiḥa among three professions, with the first seven corresponding to the profession of unity. These passages give no boundaries inside the written creed. [SK006](https://oceanoflights.org/sayyid-kazim-rashti-006-ar/) · [SK090](https://oceanoflights.org/sayyid-kazim-rashti-090-ar/) · [SK017](https://oceanoflights.org/sayyid-kazim-rashti-017-ar/)
* SK006 ¶1135 explicitly identifies **lām, alif and hā** as the three roots and calls the rest repetitions. It proposes discussing the difference between **لا إله إلا الله** and **لا إله إلا هو**, which opens with the negation. [SK006](https://oceanoflights.org/sayyid-kazim-rashti-006-ar/)
* The Báb gives twelve letters with three roots, alif, lām and hā, in BB00344 ¶3. BB00012 ¶127 and BB00007 ¶851 also give twelve. BB00008 ¶17 assigns the letters of the written creed to twelve successors. ‘Abdu’l-Bahá counts twelve letters for each of the professions of unity and prophethood in AB02020 ¶2. These accounts supply positive controls for counts in normal language. [BB00344 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00344&paragraph=3&lang=original) · [BB00012 ¶127](https://portlandiator.github.io/PI_browser/?id=BB00012&paragraph=127&lang=original) · [BB00007 ¶851](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=851&lang=original) · [BB00008 ¶17](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=17&lang=original) · [AB02020 ¶2](https://portlandiator.github.io/PI_browser/?id=AB02020&paragraph=2&lang=original)
* The named-letter diagnostic found 142 hā-before-wāw spans and 66 in the other order. Siyyid Káẓim explicitly puts wāw after hā in **هو** in SK006 ¶880 and treats it as generated by hā in SK102 ¶293. The Báb pairs outward hā and inward wāw in the Greatest Name in BB00506 ¶101, discussing eleven ranks, five roots and six branches in al-ʿAdīla. The four-word creed occurs in a separate argument in ¶103, within 100 normalized tokens. The scan has been read for the prayer’s name and the outward and inward letters. The passage gives neither a split hā nor an inverted wāw, and identifies no sign sequence. [SK006](https://oceanoflights.org/sayyid-kazim-rashti-006-ar/) · [SK102](https://oceanoflights.org/sayyid-kazim-rashti-102-ar/) · [BB00506 ¶101](https://portlandiator.github.io/PI_browser/?id=BB00506&paragraph=101&lang=original) · [Berlin, Ms. or. oct. 3655, f. 151v, lines 6–14](https://content.staatsbibliothek-berlin.de/dc/1737970457-0306/full/full/0/default.jpg) · [Earlier manuscript check](../one-and-he/README.md)
* The seven-division vocabulary yielded 50 generic candidates, seven of them within 300 tokens of a formula. None gives the full division of the creed into seven units. In the Báb’s text, later references to “the seven letters” near the creed commonly form the separate title **ذات حروف السبع**, as in BB00005 ¶21, or refer to other sets, such as the seven letters of **كن فيكون** in BB00003 ¶1766. The exact spaced sequence of seven proposed components did not occur in the digital panels. [Diagnostic locators](diagnostics.csv) · [BB00005 ¶21](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=21&lang=original) · [BB00003 ¶1766](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1766&lang=original)
* The one later proximity at 100 tokens pairs a description of the “form of the Greatest Name” in BB00032 ¶68 with a quotation of Qur’án 2:255 in ¶66. The instructions put the verse in the first circle and the form in the third. Their shared setting is a written design. The instruction gives no reading of the form as those five words. [BB00032 ¶66](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=66&lang=original) · [BB00032 ¶68](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=68&lang=original)
* BH01252 describes the written-out name wāw as wāw–alif–wāw and explains inversion in the adjoining paragraphs. Neither target is in those paragraphs or within 300 tokens of the detected cue. BB00105 ¶13 identifies the drawn hā with the Greatest Name and speaks of the three scriptures. Its Arabic text gives neither formula as a reading of the drawing. [BH01252 ¶¶4–6](https://portlandiator.github.io/PI_browser/?id=BH01252&paragraph=5&lang=original) · [BB00105 ¶13](https://portlandiator.github.io/PI_browser/?id=BB00105&paragraph=13&lang=original) · [The four copies of BB00105](../seven-signs/README.md)

## How the corpus was screened

[Survey.py](survey.py) first projects graphic vocabulary **without** the formulas. The motifs come from the wording of the earlier comparison in SK062. It searches for a qualified blind mīm, three rods or alifs, a ladder, four fingers, split hā, inverted wāw and five-pointed seal or star. A close reference to the form of the Greatest Name is a further cue. A pair requires two distinct categories, with separate hits and an inclusive span of at most 30 tokens within a paragraph or across two consecutive paragraphs. The separate list of qualified single cues includes all categories except rods and ladder, whose vocabulary is comparatively ambiguous. The eight pair candidates are all in the known poem in SK062 ¶¶18–21. Four physical copies of the Báb’s figure and the drawing absent from the BB00105 transcription are discussed in the separate [witness study](../seven-signs/README.md). [SK062](https://oceanoflights.org/sayyid-kazim-rashti-062-ar/)

The [diagnostics](diagnostics.csv) separately project named hā and wāw in both orders, the expressed counts, terms for joining or division and the explicit spelling of lām-alif. The ‹same› columns require cue and complete formula in one paragraph. ‹Adjacent› flags a combined span across exactly two consecutive paragraphs at any distance. The 100- and 300-token windows count both endpoints from the first token of the cue or expression through the last. A formula can therefore be in the same long paragraph and still fall outside 300 tokens. Normalization folds common Arabic and Persian letter variants, retains numerals as tokens, drops punctuation and treats attached **و** and **ف** as part of the first token of either formula. Contiguous normalized words constitute an occurrence, potentially split across adjacent paragraphs. A conjunction on the internal negation of the five-word expression is excluded. This guards against reading the terminal **الله** of one sentence as the opening of a different formula joined by “and.”

The [cue table](cues.csv) and [formula table](formulas.csv) give one-based paragraph and normalized token locations. A locator such as `13.97-13.103` gives paragraph and token at each end. Earlier-edition paragraphs correspond to DOCX document positions. The first four positions are omitted as in the prior comparisons. [Survey totals](survey.csv) count all occurrences, including repeated prayers, quotations and parallel records. An occurrence with no cue within 300 tokens has no **screened** graphic cue nearby. A lost drawing, terminology outside the patterns, an untranscribed work and a different spelling can escape this screen. Punctuation and normalized spelling can also create false matches.

## Reproduction

Run from this directory with Python 3.12 and the standard library. Use the [pinned Partial Inventory collection](../partial-inventory/snapshot.json) and the DOCX files from the [school source list](../points-and-direction/school-sources.json). The survey uses the previous representative and ‘Abdu’l-Bahá panels and reads the remaining eligible BB and BH records as two separate panels. This covers every BB and BH text-bearing record eligible in the pin. The panels with the added records do not supply independent witnesses by themselves.

```sh
python3 -B verify.py INVENTORY_DIRECTORY EARLIER_DOCX_DIRECTORY
```

The verification reruns enumeration and projection in a temporary directory, asserts the counting conventions, checks known textual controls and compares all six tables byte for byte.
