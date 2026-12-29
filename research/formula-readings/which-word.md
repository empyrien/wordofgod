# If the last word were missing, would we get “dawn”?

The [proposed calculation](whole-phrase.md) supplies a value. If we cover the final noun, it must give **1,002 + 87 − 643 − 132 = 314**. That is a big constraint. By itself, it leaves 80 different spellings in the Báb’s prepared inventory. Even five letters and a definite article leave three alternatives. Each uses exactly the same letters.

**The handwriting decides much more reliably than the number.** This is a retrospective test. We had seen the proposed reading and two passages using the words “before dawn” before defining the [language comparison](which-word-plan.md). The [handwriting controls](three-words-plan.md) were specified before measuring their similarity.

| Possible word | Ordinary sense | Occurrences in BB · works | Occurrences in BH · works | Shape in the same manuscript volume |
|---|---|---:|---:|---|
| الفجر | dawn | 31 · 16 | 130 · 124 | Small loop of ف, then ج, then final ر |
| الفرج | relief | 44 · 20 | 22 · 20 | ر breaks the join. The large bowl of ج is separate. |
| الجفر | jafr, here associated with letter knowledge | 6 · 5 | 1 · 1 | ج precedes the loop of ف. |

The three words belong to a real literary tradition. A riddle attributed to Shaykh Luṭf Allāh in al-ʿĀmilī’s *al-Kashkūl* asks what the letters of **جعفر** contain. Remove ع and rearrange the remaining three letters. The verse gives جفر and clues about light and relief after hardship. The printed Persian notes identify فجر and فرج. See [vol. 2, printed p. 118](https://najafdesertlibrary.com/index.php/book/الكشكول-2/v/2/p/118), [the light gloss](https://www.masaha.org/book/view/3395/page/46) and [the relief gloss on the next printed page](https://www.masaha.org/book/view/3395/page/300). Online pagination varies. These are three among several possibilities in the riddle. No direct connection from it to the Friday letter has been established.

## What the manuscript contributes

Each comparison location was chosen from the surrounding text, with the centers recorded before the three-way comparison. No gloss in dispute was used as a known word. Pixel coordinates are from the upper left of each linked image. Page references in the tables below mean digitization canvases.

| Full image | Reading determined by context | Location · center |
|---|---|---|
| [31 · f. 14r](https://content.staatsbibliothek-berlin.de/dc/1737970457-0031/full/full/0/default.jpg) | [BB00012 ¶36](https://portlandiator.github.io/PI_browser/?id=BB00012&paragraph=36&lang=original) · relief | line 5 · 1129, 830 |
| [80 · f. 38v](https://content.staatsbibliothek-berlin.de/dc/1737970457-0080/full/full/0/default.jpg) | [BB00012 ¶180](https://portlandiator.github.io/PI_browser/?id=BB00012&paragraph=180&lang=original) · jafr | line 18 · 579, 1745 |
| [172 · f. 84v](https://content.staatsbibliothek-berlin.de/dc/1737970457-0172/full/full/0/default.jpg) | [Q 97:5](https://quran.com/97/5) · dawn | line 12 · 266, 1341 |
| [202 · f. 99v](https://content.staatsbibliothek-berlin.de/dc/1737970457-0202/full/full/0/default.jpg) | [BB00045 ¶33](https://portlandiator.github.io/PI_browser/?id=BB00045&paragraph=33&lang=original) · relief | line 9 · 833, 1117 |
| [238 · f. 117v](https://content.staatsbibliothek-berlin.de/dc/1737970457-0238/full/full/0/default.jpg) | **Friday ending, disputed** | line 17 · 236, 1697 |
| [278 · f. 137v](https://content.staatsbibliothek-berlin.de/dc/1737970457-0278/full/full/0/default.jpg) | [BB00506 ¶11](https://portlandiator.github.io/PI_browser/?id=BB00506&paragraph=11&lang=original) · jafr | line 7 · 382, 967 |
| [323 · f. 160r](https://content.staatsbibliothek-berlin.de/dc/1737970457-0323/full/full/0/default.jpg) | [Q 17:78](https://quran.com/17/78) · dawn | line 16 · 1008, 1616 |

Four separate Claude Code sessions saw seven small 86 × 72 pixel windows in different orders, without their contexts. Two were asked to transcribe the center with no suggested words. Two had the three options and could abstain. Each reader identified the six controls and read **الفجر** in the ending. See [order and readings](data/three-readers.csv). Outcomes on these seven images are repeated model judgments. They do not increase the number of witnesses. The [other reader trial](data/whole-readers.csv) used the ending in context or isolation. Several earlier readers mistook part of the following verb for a dual ending, a risk not eliminated by a close crop.

A separate calculation compares dark pixels. It uses 56 × 62 pixel templates, fixed tolerance of 14 pixels in each direction and the mean of the two known examples of each word. In the scaling comparison each axis can also be 85% or 115% of its original size. Here are the mean correlations with the disputed word as the destination. The numbers measure similarity and have no interpretation as probabilities.

| Reference word | Fixed size | Allow scaling |
|---|---:|---:|
| الفجر | **.551** | **.616** |
| الفرج | .406 | .422 |
| الجفر | .309 | .354 |

Holding out each control page in turn, the method identified all six correctly in both columns. In the reverse direction at fixed size, five out of six were right. Page 323 was misread as relief. Both directions favored dawn for the question at hand. [All comparisons](data/three-pairs.csv) · [averages and exclusions](data/three-class.csv)

**A harder search.** In the [original whole-panel test](dawn-tests.md), an example from Q 97:5 pointed first to the disputed location anywhere on the text panel of 117v, even without scaling. The example from Q 17:78 pointed first to it on the correct line but seventh in the panel, or first allowing scaling. In reverse, the location in each verse ranked first. A further gloss on f. 84v ranked second or third against the disputed sighting. The gloss is a [separate textual problem](dawn-witness.md).

Other words were much less stable. عدّة ranked first, قبل ninth and twelfth, and اليوم 227th and 198th. With اليوم the best match on the line is 22 pixels to the right of the original estimate of the center. The search window stops at 14. We retained those losses. Other peaks may be genuine instances or motifs shared among words. This small same-volume test cannot establish performance on different hands. [Search regions and ranks](data/dawn-shape.csv)

## What survives in another work?

Use every normalized spelling actually observed in BB, then in BH, separately. Require each missing word to have the value left over when the other three words and the answer are given. The ink test asks for length and, if visible, the article. The neighboring word must be contiguous within an inventory paragraph. Only the first token of the two-word context is held fixed for the forward cases. For قبل we do the reverse.

| Missing word and supplied neighbor | BB · value → ink → both | BH · value → ink → both |
|---|---:|---:|
| After قبل · الفجر | 80 → 3 → **1** | 111 → 3 → **0** |
| Before الفجر · قبل | 171 → 5 → **1** | 146 → 5 → **0** |
| After عدّة · اليوم | 172 → 7 → **0** | 149 → 4 → **0** |
| After من · مراتب | 43 → 8 → **1** | 35 → 8 → **1** |

All the unique survivors are the corresponding words. But the first two rows use **the same pair twice** and both depend entirely on a single work, [BB00039 ¶16](https://portlandiator.github.io/PI_browser/?id=BB00039&paragraph=16&lang=original) and [¶31](https://portlandiator.github.io/PI_browser/?id=BB00039&paragraph=31&lang=original). Removing its entire family leaves **zero**. Allowing common prefixes on قبل does not help. In Bahá’u’lláh's inventory, mere adjacency after قبل at value 314 gives **اقرؤوا** and **قدري**. These may cross a clause boundary. Neither fits the visible letters. [All candidates](data/which-candidates.csv) · [constraints](data/which-counts.csv) · [positions](data/which-places.csv) · [family exclusion](data/which-removal.csv)

How much help does the neighbor typically give? At every occurrence of a word after قبل with a defined value, remove the family in question, then take the most frequent eligible candidate in the remaining works, breaking ties alphabetically by Unicode code point. A missing candidate is a miss. The word value is **supplied**, an advantage we would not have in an open reading.

| Held-out token events | Value alone | Neighbor alone | Both | Only one available · cases right |
|---|---:|---:|---:|---:|
| BB · 3,921 | 2,646 | 731 | **3,004** | 1,403 · 1,268 |
| BH · 10,518 | 7,781 | 1,802 | **8,859** | 2,255 · 2,065 |

Counting each distinct pair only once per family, the two clues together give 1,143 of 1,908 and 7,177 of 8,783. A lone dictionary candidate is often wrong because the correct phrase can be unattested elsewhere. The combination helps ordinary word recovery, but the particular proposed reading fails as a family-held recovery. The method still requires an independent way to supply the value and the order. [All four tests](data/which-validation.csv) · [neighbor frequencies](data/which-language.csv)

## Reproduce

Use the [prepared inventory](README.md#replay) as `RAW`. For the handwriting tests install NumPy and Pillow and put the original [Berlin 3655 images](https://content.staatsbibliothek-berlin.de/dc/1737970457-0238/full/full/0/default.jpg) in `IMAGES`. Use the unmodified JPEG links in the table and name the files 31.jpg, 80.jpg, 172.jpg, 202.jpg, 238.jpg, 278.jpg and 323.jpg. The comparison verifies their full hashes.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/which_word.py" "$RAW" "$O"
python3 -B "$D/dawn_shape.py" "$IMAGES" "$O"
python3 -B "$D/three_ink.py" "$IMAGES" "$O"
for f in which-candidates which-counts which-places which-removal which-language which-validation dawn-shape three-pairs three-class
do
    cmp "$D/data/$f.csv" "$O/$f.csv"
done
```

The reader tables are coded observations. Digests in them identify the exact UTF-8 prompts and the stripped text responses in the local run record. They are not outputs of the image code.
