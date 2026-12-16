# Can the writing direction tell us where to stop?

In [epistle 18](epistles.md) the end of a phrase coincides with the turn from short oblique lines to longer writing at the left. The first two columns of the table below compare the proposed number with the visible text. **The number does not survive a change of transcription. A phrase at the turn in 18 is still visible in the photograph.** These are different observations.

The [plan and all the predicted words](https://github.com/empyrien/wordofgod/blob/1547417/research/order-clues/turn-forecasts.json) preceded this reading. I read the end of the slanted block and the start of the longer lines, using the pinned PI text to locate the seam, and [recorded both snippets](https://github.com/empyrien/wordofgod/blob/87117cf/research/order-clues/turn-readings.json) before measuring the word number. The starts and partial texts of these letters had already been used in the other studies. Subsequent [controls](turn-controls-plan.md) were designed with knowledge of the first measurements.

## The word forecast

The initial rule is that the short block ends at word **172** counting from the start of the body and joining any detached و to the next word. More generally, if its penultimate word is a multiple of 19, the last position should be 1 modulo 19.

| Plate | Word at the end of the initial reading | PI position | PI, separate و | Labíb, joined و | Agreement on location |
| --- | --- | ---: | ---: | ---: | --- |
| [4](https://d9263461.github.io/cl/Baha%27i/Others/DBNN/i/lotl004th-L.jpg) | دونهما | 172 | 192 | [168](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=25) | Disputed. There are intermediate lines at a third angle. |
| [10](https://d9263461.github.io/cl/Baha%27i/Others/DBNN/i/lotl010th-L.jpg) | بعد | 172 | 187 | [160](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=32) | All three locate the same turn. |
| [13](https://d9263461.github.io/cl/Baha%27i/Others/DBNN/i/lotl013th-L.jpg) | الجود | 173 | 186 | [160](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=36) | All three locate the same turn. |
| [18](https://d9263461.github.io/cl/Baha%27i/Others/DBNN/i/lotl018th-L.jpg) | الايزول | 172 | 185 | [172](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=42) | Discovery example. Excluded from tests. |

* The first readings give **2/17** exact, **3/17** within five. No. 13 ends with له الجود, putting the predicted له immediately before the end. There is no evidence of an extra word there. Both exact readings had medium confidence. The high-confidence readings give 0/7. Leaving out the two low-confidence choices in 8 and 15 gives 2/15. The first 17 positions are 213, 160, 181, 172, 194, 160, 209, 188, 209, 172, 193, 214, 173, 194, 120, 193 and 164.
* Joining و, **two** of 17 end at 1 modulo 19. The same count at periods 15 through 23 is 1, 4, 2, 1, **2**, 1, 0, 0, 0. **None of the 17** ends with the complete title of the reflected epistle, or even another plate’s last title word, throughout ±5. The [separate scan inside the bodies](eternity.json) does find repeated names away from this position.
* Plates 10 and 17 share من قبل ومن بعد at the turn. This phrase is common in the collection. A shift of four words forward also gives a four-word match somewhere in the set. [No. 19](https://d9263461.github.io/cl/Baha%27i/Others/DBNN/i/lotl019th-L.jpg) has a different layout. The extra case [20](https://d9263461.github.io/cl/Baha%27i/Others/DBNN/i/lotl020th-L.jpg) gave an initial estimate of 202 and two other readings of 182. Neither is within five of 172.

## Distinct transcriptions

The [Labíb comparison](labib-turns.json) used the PDF text layer. Its word divisions include joined nouns and articles and contractions such as هوالملک. The difference in count is larger than a single character. For instance, in 4 Labíb has له ما فی where PI has له فی, and in 10 the wording before عليم differs too. A different count need not mean a different composition. Spaces in these editions are editorial choices.

A particularly instructive example is [8](https://portlandiator.github.io/PI_browser/?id=BB00442&paragraph=7&lang=original). After وما فيهما the inventory goes directly to القدار المقدر السبوح. The [image](https://d9263461.github.io/cl/Baha%27i/Others/DBNN/i/lotl008th-L.jpg) appears to retain a short negative affirmation. [The print, p. 30](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=30) has four intervening units, الا اله الاّ هو, and reads المتقدّر after القدّار. The two editions nevertheless have **the same number of words at the marked seam**, 188 with و joined or 210 with it separate. Differences earlier in the text offset the four words. Never infer from an identical total that the words agree.

## Did other readers see the same breaks?

Two additional AI readings used the same model family, separate blank contexts, arbitrarily relabeled plates, image crops, the originals and an unnumbered normalized body. The target number, predictions and first reader’s choices were withheld. These readers share a training background and a transcription. No human palaeographer has validated the marks. Require a unique match of both sides in the PI text. One response for 1 split ومن into two tokens and one for 3 gave incompatible sides. [Reader excerpts and notes](turn-review-words.json) · [Locations](turn-readers.json)

* Among the 17 tested, **15** have an identical, unambiguously mappable reading by both additional readers. Of these, **nine** agree with the first reading. The other six are 4, 6, 7, 12, 15 and 16. In 4 the other readers both selected the start of the outermost long line at **250**. My initial mark was the first change of angle at 172. The plate really has more than two orientations. We leave the two possible definitions separate.
* Among the 15 where the two later readers agree, only **10** matches the numeric forecast. Counting the original wording of Labíb as an additional check loses that hit. The instability counsels against using 172 as a key.

## Control for space on the page

For each of 17 epistles hold fixed the amount of writing before the turn in letters. At each possible circular rotation of the same body, how many complete words would fit? Combine the 17 per-document probabilities independently to obtain the exact count distribution under this model. This approximates the constraint of writing in a limited area. It makes no allowance for variable letter widths and cannot reproduce the choice of layout by a calligrapher.

* On the first readings, **two** exact hits against 0.47 expected give an upper tail of .068. With spaces also included it is .090. Allowing half of the next word as extra capacity gives .040 and .051. A simple uniform shift over ±5 gives .023. These are different exploratory models, with assumptions that visibly affect the conclusion. The less selective check at ±5 words gives three against 3.21 expected under the letter budget, upper tail .753. For the 15 concordant later readings, one exact match against .36 expected gives .320. A ±5 tolerance on the mod-19 test spans eleven of the nineteen possible positions.
* The first readings repeat **five** end counts twice each. That many pairs agreeing anywhere is uncommon under the letter-budget model, 2,006 of 99,999 draws, p = .02007. This was noticed before the simulation. Repeating with separate و gives p = .436. The two later readers’ agreed set gives .292. Getting at least **two** at some position in 160–210 is common, p = .733. The apparent ties fail the independent reading and tokenization checks.

[Individual readings and suffixes](line-turns.json) · [Rotation and space controls](turn-capacity.json) · [Files, SHA-256 digests and coordinates](letters-sources.json)

## Reproduce

The scripts use the deposited predictions and reading tables. A rerun of the calculations does not repeat the act of reading a manuscript.

```sh
python3 turn_forecasts.py "$bb_bh" "$ab" "$prayers" turn-forecasts.json
python3 line_turns.py "$bb_bh" "$ab" "$prayers" line-turns.json
python3 turn_capacity.py "$bb_bh" "$ab" "$prayers" turn-capacity.json
python3 turn_readers.py "$bb_bh" "$ab" "$prayers" turn-readers.json
python3 labib_turns.py /path/to/labib.pdf labib-turns.json
```
