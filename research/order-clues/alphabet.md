# Did the Báb give twenty-two letters or twenty-eight?

In the eleventh epistle, the reader has just been challenged to produce a verse. A sentence about how God puts the letters together follows. Two different transcriptions give a different number. The best evidence for **twenty-eight** is a second passage by the Báb making the same argument.

[Initial questions and reading choices](alphabet-plan.md) · [All results and 21 number contexts](letter-census.json) · [Plate and edition references](letters-sources.json) · [Additional sources](alphabet-sources.json) · [A forecast from two neighboring words](name-readings.md)

## Three small differences

| Location | [Inventory, BB00446 ¶7](https://portlandiator.github.io/PI_browser/?id=BB00446&paragraph=7&lang=original) | [Labíb, PDF 33](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=33) |
| --- | --- | --- |
| After قل الحروف | بثانية وعشرين | ثمانية وعشرين |
| The action | قد ركبهما الله | قل ركبها الله |
| What follows عاجزون | قل ذلك قل ذلك | قل ذلك |

All readings here use normalized letters. Both transcriptions were known before the plan. The first inventory phrase looks like an ordinal or a corrupt reading. Calling it 22 in the screen records an alternative to check. It is insufficient evidence of a claim that the Arabic alphabet has 22 letters. Likewise the two instances of قل in print are in different places.

The [image of 11](https://d9263461.github.io/cl/Baha%27i/Others/DBNN/i/lotl011th-L.jpg) is hard to read at the lower turn, around 30% from the left and 78% from the top, rotated about 48 degrees counterclockwise. I would not use this reproduction to certify all the points or the pronoun. There is insufficient basis for three successes on the plate. Compare the [preceding paragraph](https://portlandiator.github.io/PI_browser/?id=BB00446&paragraph=6&lang=original) with [Qur’án 17:88](https://quran.com/17/88).

A particularly close parallel occurs in the Arabic *Seven Proofs*. See [BB00066 ¶14](https://portlandiator.github.io/PI_browser/?id=BB00066&paragraph=14&lang=original), [Arabic edition p. 7](https://oceanoflights.org/file/Bab-BKW-05-2.pdf#page=7) and the last lines of [this page](https://bayanic.com/lib/scan/sacred/Point/Saba/Saba09.jpg) and [its continuation](https://bayanic.com/lib/scan/sacred/Point/Saba/Saba10.jpg). Here the text expressly refers to the twenty-eight letters which everyone uses, then says of the letters وركبها and goes on to speak of human inability. This supports the sense and the singular suffix in the second column of readings. It cannot establish which imperative was written, or whether a phrase was repeated at another location.

## Does the writing enact the number?

We counted the letters in the actual passage, with the variants kept separate. Initial and final letters refer to distinct characters at the respective word edges. The [program](letter_census.py) gives the precise spelling policy. It joins a separately written conjunction to the next word, folds ة to ه for this alphabet, and counts a freestanding hamza only in the additional pass.

| Range | Different letters in PI | Different letters in the Labíb reading |
| --- | ---: | ---: |
| From قل الحروف through عاجزون | 19 | 19 |
| The part after وعشرين | 18 | 17 |
| The part after the verb about composition | 14 | 13 |
| First 28 words from قل الحروف | 21 | 21 |
| First 28 words after the verb | 20 | 19 |
| Whole corresponding paragraph | 24 | 24 |

The short clause in each reading has 17 words, 73 characters, eight different final letters and nine or ten different initials. Neither supplies the stated alphabet in order or even as a complete set. The two 19s are readings of nearly identical language. They are dependent and neither one was the proposed count. The manually delimited print comparison replaces the corresponding paragraph only. The [whole-edition comparison](name-readings.json) separately uses all of Labíb’s printed bodies.

In the rest of the PI search, 16 BB passages and one BH passage have a marker of 28 close to a reference to letters. Three more BB passages have 29. The candidate for 22 is the disputed one above. None of the 21 has the full alphabet within the next 28 words after the matched expression. A different use of the number occurs in [Bahá’u’lláh’s explanation of the Báb’s eleven lines](../constraints/commentary.md), where the first line gives the number 28 and the name وحيد. The value and the manner of extracting a name there are explicit.

## When does the last letter arrive?

In PI, six of the twenty bodies use the whole alphabet, numbers 3, 10, 11, 13, 14 and 19. The corresponding printed bodies have five, numbers 3, 12, 13, 14 and 19. Only four are common. The [print parser](name_readings.py) uses PDF text and can itself lose characters. Even across all words including headings, complete alphabets are frequent in larger records, 487 of 651 BB and 6,040 of 11,658 BH.

- In 11 the last new letter in PI appears with **136 words left**. Substituting the one paragraph still leaves the full set. In the whole print body, غ is missing. Compare the inventory’s الغيظوم with the printed العيظوم.
- In 3 and 10 completion occurs on the **penultimate** word in PI. No complete epistle needs the very last word. Counting every possible circular starting position within 3, 16 of 246 starts finish with five words or fewer left. For 10 the proportion is 32 of 227. These are descriptive comparisons after examining all twenty.
- In 10 the relevant string at the end is الصراد in PI and الفراد in print, losing the only ص. One character changes the result. This calls for checking the reading, without substituting the version that achieves alphabet coverage.

The [parallel at BH03888](https://www.bahai.org/r/274724792) is a productive direction for another reason. In a Persian description the scattered letters come together and a specific Arabic utterance appears. Here we can ask whether any specified operation on the preceding letters actually returns the named words.
