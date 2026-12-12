# What does the Báb actually ask the reader to count?

A [follow-up using other names](../name-fragments/README.md) compares what the number alone can identify with what a separate clue about the letters supplies.

[Results of the word-position tests](README.md) · [Source checks and coordinates](clues.json) · [Counting program](clues.py)

The passages below give operations on letters, words and groups. In the original-language records examined, we found no explicit instruction to treat **the value of the current word as a forward distance to the next word**. The distinction matters because the operations often have another stated purpose. English renderings here are short working glosses.

## The most informative example has two answers

In the [Book of Names, BB00003 ¶4391](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4391&lang=original), a passage on the Qur’án’s disconnected letters mentions both **المتكبر** and **صراط علي حق نمسكه**. The second is a traditional mnemonic, roughly “The path of ‘Alí is truth, to which we hold fast.” It is also documented in [Shi‘i commentary on the disconnected letters](https://shialibrary.com/book/mirat-anwar/chapter/545038) and an [explanation of the mnemonic](https://almerja.com/reading.php?idm=14414). We make no claim to have discovered the phrase.

The [Book of the Five Modes, ¶1530](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1530&lang=original) explicitly says to leave repeats out of the count and names **المتكبر** as the result. [Paragraph 1421](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1421&lang=original) specifies the alif and lám of the article. See also the [Tablet of Letters transcription](https://oceanoflights.org/bab-japa-11-16-fa/#:~:text=فانظر%20في%20حروف%20مقطعات) and the [earlier numerical study](../fourteen/table.md). These readings help interpret a difficult negative construction in the inventory’s Book of Names text.

| Reading | What stays the same | Eastern abjad total |
| --- | --- | ---: |
| ا ل م ص ر ك ه ي ع ط س ح ق ن | Fourteen different letters after removing repeats | 693 |
| المتكبر | The numerical total, including ال | 693 |
| صراط علي حق نمسكه | The exact fourteen letters, each used once, in a new order | 693 |

The name has seven written letters. It cannot be an anagram of the fourteen. The four-word phrase preserves much more information. Adding the letters alone cannot supply its order. Even among sets of exactly 14 distinct letters from the 28-letter alphabet, **269 different sets** total 693. The program counts them by adding one letter at a time to every attainable set size and total.

### How much does the extra information narrow a search?

After seeing the mnemonic, we searched all consecutive windows of four complete words with 14 normalized letters, within a paragraph. We imposed the known length and word count. The table counts occurrences, including repeated passages. This is a retrospective check with an answer already known.

| Restriction | Records attributed to the Báb, occurrences | Records attributed to Bahá’u’lláh, occurrences |
| --- | ---: | ---: |
| Four words, 14 letters, all valued | 192,718 | 538,047 |
| Also total 693 | 138 | 338 |
| Also use each letter at most once | 9 | 0 |
| Also match the exact disconnected-letter set | 9 | 0 |

Eight of those nine occurrences read **صراط علي حق نمسكه**. One reads **صراط علي حق منسكه** in [BB00677 ¶16](https://portlandiator.github.io/PI_browser/?id=BB00677&paragraph=16&lang=original). Exchanging the first two letters of the last word changes neither the sum nor the letter set. A further parallel [BB00373 ¶5](https://portlandiator.github.io/PI_browser/?id=BB00373&paragraph=5&lang=original) reads **تمسكه**. This replaces a nūn with a tāʾ, bringing the total to 1,043, so it does not pass the numerical screen. These are readings of transcriptions. Manuscript collation would be needed to decide between them.

In the Báb’s [sermon on gematria, ¶12](https://portlandiator.github.io/PI_browser/?id=BB00175&paragraph=12&lang=original), the mnemonic appears just three inventory paragraphs before the instruction about units. The proximity makes the passages worth reading together. The instructions do not say to convert the mnemonic into word positions.

## Why test these distances?

| Passage | What the passage supplies | What we chose to test |
| --- | --- | --- |
| [Sermon on gematria, BB00175 ¶15](https://portlandiator.github.io/PI_browser/?id=BB00175&paragraph=15&lang=original) · [Typed INBA 67, PDF p. 150](https://bahai-library.com/inba/_typed_pdf/INBA_typed_67.pdf#page=150) | **فاذا جمعت الاحرف خذ الاحاد … و اترك العشرات**. After summing the letters, take the units and leave the tens. The longer procedure includes other operations. | Keep the last digit of each word separately and take zero as ten. |
| [Persian Bayán VII.10, BB00001 ¶1277](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1277&lang=original) · [Arithmetic and page references](../value-pointers/README.md) | Repeated subtraction using اللهم, worth 106. The bare name مستغاث gives 2,001 = 19 × 106 − 13. With the article, المستغاث gives 2,032 = 19 × 106 + 18. | Take a positive remainder by 106. Here nineteen occurs in the multiplication, while 106 is the divisor. |
| [Book of the Five Modes, BB00005 ¶996](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=996&lang=original) | **فلتکتبن الحروف من الالف الی الغین ثم اطرح رباعا ثم خذ حرف الباقی**. Write the letters from alif to ghayn, perform a removal involving four, then take the remaining letter. The next words are uncertain. | Try a remainder by four. The [28-letter list](https://portlandiator.github.io/PI_browser/?id=BB00677&paragraph=24&lang=original) divides evenly by four, so repeatedly removing groups of four to exhaustion would leave no letter. The passage cannot resolve our zero convention. |
| [Letter on gematria and alchemy, BB00421 ¶1](https://oceanoflights.org/bab-inba-067-203-204-ar/) | **ثم اطرح السبعة واحكم على السبعة**, a subtraction of seven and a judgment involving seven, after paired products. | Try repeated reduction by seven. One subtraction does not establish repetition. |
| [Book of the Five Modes, ¶1530](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1530&lang=original) · [BB00506 ¶49](https://portlandiator.github.io/PI_browser/?id=BB00506&paragraph=49&lang=original) | Group 114 sūras into nineteen divisions. The wāw example gives six. | Try a remainder by nineteen. Dividing a collection into groups is a different operation from indexing by a word. |

The search included Arabic and Persian terms for numbers, letter values, subtraction, division, remainders and instructions to take or count. The [reproducible check](clues.py) confirms ten specific passages and performs the letter-set search over 28,125 BB paragraphs and 78,887 BH paragraphs. It cannot rule out another instruction expressed differently, preserved only in a manuscript or absent from this collection.
