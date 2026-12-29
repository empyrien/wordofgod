# A book that can actually be read in two directions

**Two blind readers recovered an account of a pilgrimage and a lesson in grammar from the same page.** These are known secondary texts in Ibn al-Muqriʾ's *ʿUnwān al-sharaf*. This is a successful check of what our method can detect. We found no evidence of this particular layout in 34 sampled pages from two manuscripts of Bahá’u’lláh’s works.

[Try the two readings](vertical.html) by saving the file and opening it locally. [Princeton, Garrett 366Y](https://catalog.princeton.edu/catalog/9949412153506421) · [15a](https://iiif-cloud.princeton.edu/iiif/2/67%2F40%2F3b%2F67403be4a00040658b85a95de0f9fd32%2Fintermediate_file/full/1780,/0/default.jpg) · [15b](https://iiif-cloud.princeton.edu/iiif/2/a1%2F18%2Fde%2Fa118de76f01145c1885766b6cf4c9329%2Fintermediate_file/full/1780,/0/default.jpg) · [Printed comparison, pp. 21–22](https://ar.wikisource.org/wiki/ملف:عنوان_الشرف_الوافي.pdf) · [A description of a different copy by Kinga Dévényi, pp. 122–127](https://www.cdmy.org/cmy/cmy30.pdf#page=122).

## A new word made of two old words

The horizontal text concerns Islamic law. On 15b look at the strip of reddish letters just inside the right edge. Count lines from the top of the main text.

| Line | Horizontal word | Keep | Contribution |
|---:|---|---|---|
| 6 | زاد | د | Last letter of a word for provisions |
| 7 | مدخل | خل | Last two letters of a word for entry or bearing |
| 8 | مكه | مكه | The whole place name |

The new verb is **دخل**. Together the three pieces read **دخل مكه**, “he entered Mecca.” The nearby word for provisions is part of a discussion of what a pilgrim needs. The vertical text gives an account of a particular traveller. Since both discuss the pilgrimage, the test needs more than a plausible expression about Mecca.

From lines 3–13 the first reader’s transcription gives **بما يحتاج اليه ثم دخل مكه في عساكره محرما ملبيا**. The ships earlier in the column carry what he needs. He enters Mecca with his troops, in the state of pilgrimage, reciting the pilgrim’s response. “What” is the object of need. The last two descriptions refer back to the man who entered. The word for his troops is itself split between lines 10 and 11.

Now follow the left interior strip of the same page, lines 1–10. **من ذلك كان زيد قايما رفعت زيدا لانه اسم كان**. The writer gives the example “Zayd was standing,” then explains why Zayd is nominative as the subject of *kāna*. The preceding page lists related verbs. The next lines turn to the case of the predicate. This passage has a different subject and a different argument.

## What was actually blind

Claude Code suggested this book after showing how a [test of phrase order](shape.md#how-to-fool-the-score) could give an identical result for two very different readings. We knew the book's spatial principle and the subjects of its columns. The [preselected pair of pages](vertical-plan.md) was withheld during development. Both sides have 17 lines. A lead transcription by Claude Code and a separate Codex transcription covered every line. They could see the horizontal writing. Before spelling changes, the two [transcriptions](data/vertical-letters.csv) agree exactly on 26 of 34 pieces for history and 31 of 34 for grammar. Counting a question mark as a disagreement, their [whole-string similarities](data/vertical-agreement.csv) are 91.3% and 96.2%.

We gave two fresh judges, one Claude Code session and one Codex reader, the same first transcription as eight strings without spaces or visual clues. For each column we compared top-to-bottom order with reversed lines, adjacent exchanges and a shuffle within each side. We asked for word divisions, a paraphrase, the relationships between words, the strongest sustained run and what continued across the middle. They could abstain. Neither received the key or the intended subjects. Familiarity from training is possible. These are AI judgments of the same samples, with no claim of independent human review.

Both [chose D and H](data/vertical-judges.csv), identifying the same subjects and continuations. Each example above has ten words crossing at least five boundaries between pieces. In history, the contrast between travelling on land and the accompanying ships continues from 15a into 15b. In grammar, the list of verbs leads to the example. The judges were asked about the middle of each string. The actual manuscript boundary falls after **في** in D and **نقول** in H. The midpoint of an unspaced string can be slightly different. We score continuity of sense, not guesses of a physical break.

### Ink against expectation

* On 15b line 2 the second reader gave لبحر and the lead gave البحر. The red ا on line 1 therefore appears twice in the lead's assembled word. Enlarging the image shows a **black** alif at the start of line 2. A fresh reading confirmed this. Neither the deletion of the extra alif nor the resolution of the dotless initial on 15a was used to score anything.
* On 15b line 7 the reserve reading gave حل. The upper mark is faint. The red group خل is supported by the horizontal word, the closer reading of the image and the printed version with ruled columns. The reserve also has a question mark in the word for troops. So the first reading has direct support, but the two separate initial transcriptions do not give an identical verb.
* On 15b line 12 the grammar column reads نصب in both original transcriptions and the close reading. The printed page 22 has نصبت. The final letter expected by a judge makes the verbs parallel. It was never counted. Even the word boundaries differ between witnesses. The printed version independently displays the two passages, but its relationship to this manuscript has not been established.

## What a language score gets wrong

The [original letter test](unspaced.md) gives a high score when successive letters resemble ordinary prose. The [comparison rule](vertical-language-plan.md) was written after the judges chose the two correct orders and before computing the following scores. Its reference remains the existing Arabic and Persian letter models from a different author. The input excludes punctuation and unreadable signs according to the original rule.

| Order | Against loose letters | Against whole pieces | New connections alone |
|---|---:|---:|---:|
| A · local shuffle | .00005 | .29765 | .23380 |
| B · reversed | .00005 | .42865 | .34770 |
| C · neighbours exchanged | .00015 | .78260 | .70875 |
| **D · history** | **.00005** | **.08195** | **.05885** |
| E · reversed | .00005 | .22530 | .39970 |
| F · neighbours exchanged | .00005 | .69150 | .66810 |
| G · local shuffle | .00005 | .84690 | .77580 |
| **H · grammar** | **.00005** | **.00005** | **.00010** |

The first comparison shuffles single letters, taking the less favourable of unrestricted and odd/even shuffles. **All six wrong orders** clear even .05/8 over the whole string. Three, A, E and F, also pass the separate start and end tests. Many internal **letters were already in the right order**. A tiny p against a weak comparison tells us little about the newly arranged text.

The second comparison shuffles runs intact. The third subtracts each run's own score from the total, separately for each language profile, before taking the larger residual. For fixed pieces the within-run terms are constant under shuffling. Thus subtracting them only changes the test rank if the choice between profiles matters. The reference is still measuring short letter combinations. All columns use 19,999 alternatives with ties included and a plus-one correction.

Both genuine readings rank first in their groups. None of the six alternatives reaches .025 in the last two comparisons. Only H satisfies that threshold, so the automatic method **failed its calibration requirement**. The reserve transcription gives the same decision. D has p = .07820 and .04435, H has .00005 and .00005. A failed score can miss even a passage clear to readers. This book cannot estimate that risk for other genres or works.

[Full and split letter scores](data/vertical-language.csv) · [Intact pieces by physical side](data/vertical-faces.csv) · [Every normalized join](data/vertical-joins.csv) · [Order key](data/vertical-key.csv). A review caught that swapping neighbours exchanges positions 17 and 18 across the page break. The [first implementation](data/vertical-pieces.csv) shuffled the first and last 17 positions separately. The figures above use physical side membership even in C and F. The results for D and H are identical.

## The manuscript test in the Writings

The [first screen](vertical-screen.md) counted four strips of coloured ink. Between each pair of adjacent strips there must be a relatively empty vertical band. The screen uses no words. The first test [passed six of eight pages](data/vertical-validation.csv) and failed its seven-page minimum. On 15b and 55a the crop had removed an edge strip. The [revised test](vertical-margins-plan.md) included 44 extra pixels on either side after scaling to a width of 1,000. It passed [16 of 16 fresh pages](data/vertical-margins.csv) in the same book. The old version [passed 14 of those 16](data/vertical-legacy.csv). The writer and book recur throughout. These counts are descriptive.

| Comparison volume | What the colour marks | Four strips |
|---|---|---:|
| [Columbia X893.7 B11](https://openn.library.upenn.edu/Data/0032/html/X893_7_B11.html), Kitáb-i-Aqdas | Persian translation alongside Arabic | 0/16 |
| [Columbia X893.7 B111](https://openn.library.upenn.edu/Data/0032/html/X893_7_B111.html), prayers, selections and the Íqán | Rubrics and other marks | 0/18 |

All [34 sides](data/vertical-compare.csv) were evaluable. None reached the threshold to attempt a vertical reading. Red writing is common on the first volume's pages, but it is spread across the width. These copies do not establish how an earlier witness was laid out. This check says nothing about other ways of indicating letters or about lost line breaks.

## Reproduce

[Source manifest with public URLs and file fingerprints](data/vertical-sources.csv). The printed comparison is optional for the computation. Put the unmodified files under their listed names in `IMAGES`. [RAW](README.md#replay) supplies the earlier reference. Use Python 3.12, Pillow 13.0.0 and NumPy 2.3.5. The first transcriptions and summaries of the masked readings are observations, not generated predictions.

```sh
set -eu
D=research/formula-readings
OUT=$(mktemp -d)
for s in pilot validation legacy expanded margins compare
do
    python3 -B "$D/vertical.py" "$IMAGES" "$OUT" "$s"
done
python3 -B "$D/vertical_read.py" "$D/data" "$OUT" "$OUT"
python3 -B "$D/vertical_language.py" "$RAW" "$D/data" "$OUT"
python3 -B "$D/vertical_reader.py" "$D/data" "$OUT/vertical.html"
cmp "$OUT/vertical.html" "$D/vertical.html"
for f in "$OUT"/vertical-*.csv
do
    cmp "$f" "$D/data/${f##*/}"
done
```
