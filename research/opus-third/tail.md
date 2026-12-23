# Two catalogue numbers supplied only one opening

**An apparently fluent result depended on a break between two texts.** In the primary run, two readers accepted the proposed sequence Q009 as one passage. Both recognized the Qur’anic quotation. I expected the result to survive removing one questionable stretch because the two *selected* sources did not include the suspect record. [That forecast](tail-plan.md) was wrong.

## What the reader saw

The left passage is from the Báb's Epistle to Mírzá Muḥammad Jaʿfar (BB00012 ¶40). The right one, on a circular talisman (BB00441 ¶8), is another quotation of the end of [Qur’án 59](https://quran.com/59/21-22). Below are matching words with orthography simplified. They are not a new quotation.

| Before verse 21 | Common part | What came next |
|---|---|---|
| ما اشاهد في ذلك المقام ليصعقن من عظمته ويقول | لو انزلنا هذا القرآن … نضربها للناس | لعلكم يتفكرو **فاذا عرفت** … in the indexed epistle |
| Previous selection ends العظيم | لو انزلنا هذا القرآن … نضربها للناس | لعلهم يتفكرون **هو الله** … in the talisman |
| The first opening | The common part | The second ending in **Q009** |

Continuing with **هو الله** follows the Qur’án itself. Recognizing those words cannot tell us whether the author of the introductory clause continued that far. In the epistle he turns to another subject. There is a real variant in the pronoun and verb at the end of the verse. It does not provide verse 22.

## Why the apparent support vanished

The rule requires support from at least two families for each move. A move is seven consecutive matching words **and** the adjacent eighth word. All the evidence below comes from scanning the 12,312 texts a second way, using [no passage graph](witness_steps.py). The counts are of families, not instances. Starts are one-based positions in the 33 matching words.

| Starts | Actual family labels, omitting the prefix BB | After excluding the suspect ending of 00045 |
|---|---|---|
| 1–9 | 00012, 00045 | **1** |
| 10–16 | 00012, 00014, 00045, 00441, 00506 | 4 |
| 17–18 | 00012, 00014, 00441, 00506 | 4 |
| 19–20 | 00014, 00441, 00506 | 3 |
| 21–26 | 00441, 00506 | 2 |

The first nine moves include introductory words before **لو**. Their only second support comes from BB00045 ¶55. On [INBA 98, pp. 47–48](https://www.datocms-assets.com/74307/1659040812-inba_v098.pdf#page=49) one work breaks off and another is already in progress on the next numbered page. The text from there is indexed both as the end of the Abú Lubayd commentary and in the middle of the epistle. It can be a second *copy* of the epistle, but it does not establish a second use of the opening in another work. The [Ocean of Lights edition](https://oceanoflights.org/file/Bab-INBA-098.pdf#page=28) already supplies a different ending and notes the restoration of four chapters on PDF p. 30. **The prior editorial repair is important.** The contribution here is measuring its consequence for the digital experiment.

The last six moves get two labels as well. That is not proof of two independent sources for a quotation from the same scripture. The screen cannot infer such dependence from catalogue numbers alone.

## Full sensitivity run

With [one cut](tail.py) in memory, BB00045 fell from 3,483 to 3,289 written words. Excluding 194 written words, 178 matching words, removed **one of seven** proposed joins (one of five eligible to read). Nothing replaced it. Six other proposals, 13 held examples, one known combination and all three false controls survived with every recorded field and trace identical. The overall passage count fell from 18,520 to 18,511. The first comparison [stopped on a control](tail-log.md). All four output files produced before that exception compared byte for byte equal in the repeat. Original scores are retained.

The independent search found BB00045 on 16 of 26 moves in Q009 and on **none** of the moves in the other six proposed passages. [All moves and positions](trial/tail/steps.csv) · [Changed and unchanged records](trial/tail/tail.json) · [Longest shared runs](trial/ja-words.json). The two selected records in the answer alone concealed the dependency. Future screens should check the sources of **each compulsory step**, especially before and after quoted material. No hidden sentence follows from this result.

From this directory, with locally verified inputs as in the primary study, run

```sh
python3 -B tail.py ../../.work/collection ../../.work/series1 ../../.work/replicate-cut
python3 -B witness_steps.py ../../.work/collection ../../.work/series1/k7 ../../.work/replicate-steps.csv
```

Both destinations must be new. The original transcriptions are left intact.
