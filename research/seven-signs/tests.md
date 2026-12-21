# Checking the possible identifications

[The drawing and historical sources](README.md) · [Fixed comparison](plan.md) · [Ordered names](lists.csv) · [All counts](totals.csv)

## How much does each condition determine?

The twelve personal names have multiplicities **4, 3, 2, 1, 1, 1**. They have 12! / (4! × 3! × 2!) = **1,663,200** different written orders before we use succession. Three categories of size 4, 3 and 5 have 27,720 orders. Imposing the specific category at every place leaves **5! / 2! = 60** arrangements of the two Ḥasans, Ḥusayn, Ja‘far and Músá. Imposing the order Ḥasan, Ḥusayn, Ja‘far, Músá, Ḥasan reduces it to one. That last information comes from succession or the older commentary. [Exact results](constraint.json).

We used [roster.py](roster.py) to project each sampled work on the six personal names. A, M, H, S, J and U denote ‘Alí, Muḥammad, Ḥasan, Ḥusayn, Ja‘far and Músá. The labels **A O O A M O O A M A O M** retain A and M, replacing all other names by O. The full names have to give **A H S A M J U A M A H M**. The ordinary sequence of fourteen people contains the test sequence after removing Fáṭimih and starting at the first ‘Alí. Extra words are allowed between these name tokens. We keep each position, including incidental prepositions normalized to علي. A spelled-out م ح م د counts as one.

| Collection | 12 consecutive name tokens inside one paragraph | 4 A, 3 M, 5 others | Right six multiplicities | Ordered labels | Exact names |
|---|---:|---:|---:|---:|---:|
| Shaykh Aḥmad | 9,576 | 93 | 4 | 0 | 0 |
| Siyyid Káẓim | 9,347 | 77 | 1 | 0 | 0 |
| The Báb | 476 | 93 | 27 | 11 | 11 |
| Bahá’u’lláh | 2 | 0 | 0 | 0 | 0 |
| ‘Abdu’l-Bahá | 6 | 0 | 0 | 0 | 0 |

Ordered labels and the full multiplicities are separate checks. The eleven matches are in eleven works and all span 150 or fewer tokens. Compare the direct succession in the [commentary on the Cow ¶59](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=59&lang=original) with the list of fourteen in [the commentary on Fáṭimih’s prayer ¶8](https://portlandiator.github.io/PI_browser/?id=BB00076&paragraph=8&lang=original). The latter is the very work containing [the reference to al-Ḥamd](../answerer/README.md). None of these lists independently names the three books as headings. **Only two windows qualify for the main comparison in Bahá’u’lláh**. This gives little information on whether a list would behave differently there.

Allowing crossings between paragraphs adds no exact hit under the same rules. If we skip a name after ابن, بن or بنت, the within-paragraph totals of exact matches become 2, 3, 18, 0 and 0 in table order. One further match over 176 tokens runs across paragraphs in BB00011 ¶¶154–156. This automatic removal can itself introduce errors. It is a diagnostic, and the repeated lists are not independent trials. The [earlier study of two sevens](../twenty-eight-relations/two-sevens-test.md) kept Fáṭimih as a seventh token category. That explains why the two searches need not count the same number of lists.

## Do the texts explicitly group the names?

[three_books.py](three_books.py) counts separate combinations of the three book names in at most 100 tokens of one work, in any order and including the word Furqán in the third category. Multiple overlapping combinations in one explanation count separately. Every attempted assignment must fit all six tokens into 100 positions and use each number occurrence only once. The [signed displacements](scriptures.csv) give the nearest joint fit, with negative offsets denoting a number before the corresponding book. Numerals in `markers` are offsets from the first book. They are the possible candidates individually. The joint test is stricter.

| Collection | Three-book combinations | 3, 4, 5 possible | 4, 4, 5 possible | 6, 2, 5 possible |
|---|---:|---:|---:|---:|
| Shaykh Aḥmad | 9 | 0 | 0 | 0 |
| Siyyid Káẓim | 78 | 8 | 2 | 0 |
| The Báb | 12 | 1 | 0 | 0 |
| Bahá’u’lláh | 81 | 0 | 0 | 0 |
| ‘Abdu’l-Bahá | 79 | 0 | 0 | 0 |

In BB00105 ¶13 each number comes exactly two tokens before its scripture, with the preposition between. All eight other apparent combinations come from **one earlier work**, SK062. In its question and poem, the word for three belongs to a reference to **thirteen**. In its later explanation the other possible threes fall well beyond the Torah. The explicit statements at ¶15 and ¶¶25–26 actually say **four, four, five**. A window containing all the counts can produce a false impression of agreement.

The [name search](counts.csv) kept 1,025 broad candidates for a three or four near a spelling of either name, including common prepositions. Of these 113 have close naming language. Only **two passages** put both a candidate for three Muḥammads and one for four ‘Alís within a single 100-word stretch of the same paragraph. Neither makes the proposed claim.

* [SK071 ¶23](https://oceanoflights.org/sayyid-kazim-rashti-071-ar/) refers to three relationships, seven names and fourteen appearances. The numeral for four is part of fourteen.
* [SK139 ¶26](https://oceanoflights.org/sayyid-kazim-rashti-139-ar/) gives a different, instructive reckoning. The same discussion gives three family roles, four with the grandfather, seven distinct personal names, twelve by **3 × 4**, and fourteen by **2 × 7**. The last two distinct names occur here as Músá then Ja‘far, the reverse of SK071. The three and four in the multiplication are close to Muḥammad and ‘Alí in print. They do not count them.

[The Báb, BB00344 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00344&paragraph=3&lang=original) does identify a three in another setting. He describes the twelve letters of the profession of unity, its three fundamental letters and the triad Muḥammad, ‘Alí and Fáṭimih. This example predates our question in [the register](../semantics/README.md). In BB00105 ¶14, on the other side of the figure, three ranks of time are explicitly discussed, **sarmad, dahr, zamān**. [BB00383 ¶5](https://portlandiator.github.io/PI_browser/?id=BB00383&paragraph=5&lang=original) also has these. They clarify the language of the next verse without independently identifying the three associated with the Torah.

## Did the figure reappear?

[References](references.csv) comprise 16 word pairs involving wāw and inversion, 300 broad windows around seal, star or related language and five supplementary windows around three ranks and repeated time vocabulary. This last screen followed the reading of ¶14. It looks for three time terms without requiring three different ones. Some references overlap. Most windows are not descriptions of drawings.

The later cases include [how to understand an inversion, BH01252 ¶¶5–6](https://portlandiator.github.io/PI_browser/?id=BH01252&paragraph=6&lang=original), [a seal and eight letters, BH00335 ¶11](https://portlandiator.github.io/PI_browser/?id=BH00335&paragraph=11&lang=original) and [a reference to sending a design, BH01048 ¶8](https://portlandiator.github.io/PI_browser/?id=BH01048&paragraph=8&lang=original). The last occurs in the attendant’s voice. The passage does not reproduce the seven signs. We found no corresponding explicit assignment of the three name groups to those scriptures in this material. The [eight letters raise their own question](../eight-bearers/plan.md).

An association in a lost image is outside the reach of the text search. Alternate spellings, divisions between paragraphs or long gaps can also conceal references. Conversely, titles and reported speech can yield accidental hits. No significance test or novelty claim follows from these counts.

## Check the work

The [source list](../the-four-birds/reproduction.md) gives the first two inputs. Python 3.12 and the standard library suffice. The first four document positions in each earlier edition are excluded. Inventory representatives and the separate ‘Abdu’l-Bahá panel are as in [the preceding comparison](../third-word/coverage.json). The searches preserve digits here. [Data dimensions](screens.json) · [Test code](verify.py).

```sh
python3 -B verify.py INVENTORY_DIRECTORY EARLIER_DOCX_DIRECTORY
```

This reruns both analyses in a temporary directory, checks the list positions, totals, proximity tests and the two apparent overlaps and compares all eight outputs byte by byte. It cannot validate a manuscript reading. The sign-by-sign assignments are encoded manually with their source paragraphs.
