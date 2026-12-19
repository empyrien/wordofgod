# What a mirror can recover

**The best check on a missing word was in the Báb's own writings.** We had read an Arabic sentence and part of a Persian sentence. They use different words to make the same four exchanges. At the point where the Persian excerpt ran out, we wrote down the next seven tokens. They disagreed with the inventory in one important place. The manuscripts give the predicted word. The long exchange itself did not recur in our search of Bahá’u’lláh.

## Why look for a double exchange?

In the [Báb's treatment of “All Food,” ¶71](https://portlandiator.github.io/PI_browser/?id=BB00247&paragraph=71&lang=original) the comparison of One and One with three points leads into an identification of First with Last and Outward with Inward. In the [answer to Shaykh Nāṣiru’d-Dín, ¶¶28–30](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=30&lang=original) a discussion of the alif and the thirty-one strokes leads to the seven as one soul. Heaven and earth, whole and part, first and last, inward and outward are brought into relation. On [Princeton MS 2, f. 62r, left page, lines 1–4](https://iiif-cloud.princeton.edu/iiif/2/2b%2Fb9%2Fee%2F2bb9eeadebdd4dd6a6bdca9468010641%2Fintermediate_file/full/full/0/default.jpg) we can see the turns themselves.

| Subject | First assertion | Reciprocal assertion |
| --- | --- | --- |
| Order | أولها هو آخرها | آخرها هو أولها |
| Appearance | باطنها هو ظاهرها | ظاهرها هو باطنها |

Each line is a small equation read both ways. The linking word هو stays in place. Changing the two sides preserves what is being asserted. The first line runs first → last → last → first. The second begins **inside**. This matters for the proposed direction rule.

The [paired search](crossed-plan.md) identified [five sites](both.csv) with both exchanges within 100 tokens in the inventory of the Báb, including two in one book. It yielded zero in the Bahá’u’lláh, ‘Abdu’l-Bahá, Qur’án and two earlier Arabic comparison panels. Each pair is tested on its own successive markers, up to 12 words between markers and a span of at most 40. This screen allows different forms and intervening words. The much stricter one-conjunction test is [separate](#the-shorter-transfer).

| PI location | First/Last | Outward/Inward | Which pair goes first? |
| --- | --- | --- | --- |
| [BB00001 ¶594](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=594&lang=original) | F L L F | O I I O | First/Last |
| [BB00005 ¶191](https://oceanoflights.org/file/Bab-BKW-12.pdf#page=44) | F L L F | O I I O | First/Last |
| [BB00005 ¶935](https://oceanoflights.org/file/Bab-BKW-12.pdf#page=222) | F L L F | I O O I | Inward/Outward |
| [BB00010 ¶94](https://portlandiator.github.io/PI_browser/?id=BB00010&paragraph=94&lang=original) | F L L F | I O O I | First/Last |
| [BB00067 ¶30](https://oceanoflights.org/bab-camb-21-065-077-ar/) | F L L F | I O O I | First/Last |

The order of pairs and the starting side of the second pair vary. The four occurrences of قدوس in the second Five Modes example belong to that passage's own repeated frame.

## A word fixed before reading the rest

The **Arabic** of [Five Modes ¶191, PDF 44](https://oceanoflights.org/file/Bab-BKW-12.pdf#page=44) places the paired terms in the same instant, using في حين. The **Persian** of [the Bayán, IV.1](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=591&lang=original), in the discussion of the Point and two stations, uses عین, identity. Here are the lexical positions, stripped of the link words and suffixes. The glosses are working aids. In particular دنو can suggest drawing near, and setting it opposite علو is a local reading.

| Positions | Arabic series | Persian series in the longer witness |
| --- | --- | --- |
| 1–4 | قريب · بعد · بعيد · قرب | قرب · بعد · بعد · قرب |
| 5–8 | أول · آخر · آخر · أول | اول · آخر · آخر · اول |
| 9–12 | ظاهر · باطن · باطن · ظاهر | ظاهر · باطن · باطن · ظاهر |
| 13–16 | عالي · دنو · دان · علو | علو · دنو · **دنو** · علو |

After seeing the first half of the last row, **علو او عین دنو او است**, the [written forecast](four-opposites-plan.md) at commit [74e40e8](https://github.com/empyrien/wordofgod/commit/74e40e8) was **و دنو او عین علو او است**. The inventory reads **و باطن او عین علو او است**. Even a spacing-insensitive comparison fails. The substitution matters because باطن repeats a word from the preceding pair. The forecast uses the local grammatical parallel and a known Arabic comparison. It would already be a good guess from the Persian alone.

| Witness | Word after the turn | Two middle reciprocals |
| --- | --- | --- |
| [INBA 24, p. 146, PDF 75, left, roughly lines 7–11](https://www.datocms-assets.com/74307/1663713293-inba_v024.pdf#page=75) | دنو | Both present |
| [INBA 62, p. 105, PDF 109, lines 12–14](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=109) | دنو | Second halves absent |
| [INBA 96, PDF 76, last lines](https://www.datocms-assets.com/74307/1659040815-inba_v096.pdf#page=76) | دنو | Second halves absent |
| [Published transcription, PDF 140–141](https://oceanoflights.org/file/Bab-BKW-01.pdf#page=141) | دنو | Second halves absent |

These are witnesses to **one passage**. They may descend from one another. Only the first of these four supports the entire 16-position construction. The versions differ in length, which makes it particularly important to avoid filling the other copies from the pattern. Assessing priority would require establishing their relationships and examining the exemplars. In the Arabic passage the separate forecast of في in place of PI من after أول agrees with the [printed text](https://oceanoflights.org/file/Bab-BKW-12.pdf#page=44). The sentence immediately after the exchanges actually discusses the coming together of opposites in creation. That interpretive context carries more weight than a count of permutations.

The [fixed detector](blocks.py) found the full series only in BB00005 ¶191. In the unaltered Persian inventory عینبعد is joined and the final reciprocal is broken. We kept the original count. In the Bahá’u’lláh panel even two consecutive exchanges in different families failed under this rule. An apparent broader match at ET05 v70 p. 103 uses unrelated words including عليه and دنيا. The simpler eight-token interleaved test also had no hits. See [all single exchanges](doublets.csv), [all longer runs](opposed-series.csv), [the eight-position test](once.csv) and [denominators by order](blocks.json). With one entire eligible run, a calculation assuming 24 equiprobable orders would be misleading.

## The shorter transfer

In the [*Kitáb-i-Íqán*](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-iqan/6) Bahá’u’lláh explicitly invokes the Point of the Bayán when comparing the sun of successive days. Compare the [Báb's commentary on the Haykal-i-Dín, ¶¶81, 84–86](https://oceanoflights.org/file/autogenerated/bab-japa-15_ar.pdf#page=9). The one who has appeared and the one who will appear are predicated of one another. The change of day and the distinction between a singular and dual pronoun are clues to **which aspect** the comparison concerns. This is a textual parallel. Other formulations of the sun analogy exist. Direct dependence on this particular copy remains open.

The [converse test](converse-plan.md) began with all seven BB and 22 BH instances of بالعكس with optional attached conjunction. These include everyday contrasts as well as theological ones. [The *Tablet of Vafá*](https://www.bahai.org/library/authoritative-texts/bahaullah/tablets-bahaullah/6), PI BH00354 ¶9, gives return in relation to beginning and then beginning in relation to return. In [BH11712 ¶12](https://portlandiator.github.io/PI_browser/?id=BH11712&paragraph=12&lang=original) the outward is addressed in the tongue of the inward and the converse is indicated. None supplied a new instruction for reading an arbitrary word list backwards. [Concordance](converse.csv)

The clearest explanation comes from [*Gems of Divine Mysteries*, §§44–46](https://www.bahai.org/library/authoritative-texts/bahaullah/gems-divine-mysteries/4). In [§44](https://www.bahai.org/r/709332735) the four unities of body, soul, light and spirit precede the exchange. In [§45](https://www.bahai.org/r/911372695) the very short forecast after باسم was آخرهم, correct. The preceding sentence and the published English made this highly constrained. Distinct offices and a shared reality are two ways of speaking about the same figures.

| Prediction | What appeared | Limit |
| --- | --- | --- |
| First/last with the same ending | أولهم آخرهم و آخرهم أولهم in *Gems* and [*Tabernacle of Unity* §2.45, Persian](https://www.bahai.org/r/715430530) · [English](https://www.bahai.org/library/authoritative-texts/bahaullah/tabernacle-unity/4) | The example in *Gems* was already known. The Persian passage explicitly qualifies the sense in which the figures are united. |
| **Their** outward / inward in *Gems* | Absent | Failed even though the very next discussion mentions both titles |
| Same shape elsewhere, permitting a different possessive | ظاهري باطني و باطني ظاهري in [BH05545 ¶3](https://oceanoflights.org/file/autogenerated/bahaullah-pub05-191_ar.pdf#page=1) and [BH11372](https://portlandiator.github.io/PI_browser/?id=BH11372&lang=original) | **My** outward calls to **my** inward. The two passages share a longer expression. |

[INBA 34, p. 317](https://www.datocms-assets.com/74307/1659036841-inba_v034.pdf#page=162) has a cramped beginning to the phrase. The second record is an inscription reported by Vahid Rafati, [*Kharman*, IV, p. 16, item 11](https://bahai-library.com/pdf/k/kharman_adab_honar/4/%DA%A9%DB%8C%D9%81%DB%8C%D8%AA%20%D9%86%D8%B2%D9%88%D9%84%20%D9%88%D8%AD%DB%8C%20%D9%88%20%D8%AB%D8%A8%D8%AA%20%D8%A7%D9%93%D8%AB%D8%A7%D8%B1%20%D9%85%D8%A8%D8%A7%D8%B1%DA%A9%D9%87%20-%20%D9%88%D8%AD%DB%8C%D8%AF%20%D8%B1%D8%A7%D9%94%D9%81%D8%AA%DB%8C%28%D8%AE%D9%88%D8%B4%D9%87%20%D9%87%D8%A74%29.pdf#page=7). See also [the plate, p. 17, lower left](http://bluefin.live/wp-content/uploads/2023/05/ganjiniy-i-khususiy-i-haj-amin.pdf#page=21). The published reading is much clearer than the small impression. We count one repeated wording and make no claim for the independence of the inscription.

The four strict BH hits amount to two wordings. In 1,108 eligible matched starts, 21 crossed at the looser level, 33 repeated, 50 met at a single pivot, and 1,004 did none of these. Repeated literal *one* in the preceding 40 words occurs at 17 starts, only one of them strict, the known example in *Gems*. For 100 words the count is 39, with the same one strict example. The other three strict sites have 1, 0 and 0 such markers. None of the four has a point or a technical marker in the preceding 40. These are overlapping positions in texts, not independent trials. The earlier Arabic controls include a literal reciprocal at ET01 v23 p. 34 with first and last in the other direction. [All starts](opposites.csv) · [Official parallels](official-opposites.csv) · [All word pairs](literal.csv) · [Pairs shared across authors](both-authors.csv) · [Definitions](crossed.py).

The part that transfers is the short exchange. For the four names together, Bahá’u’lláh does something different even in the very same work. See [The saying completed](saying.md).

## A subsequent historical check

The limits on historical parallels above apply to the initial comparison books. In the later [Shaykhi panel](school-sources.json), [Shaykh Aḥmad’s commentary on *al-Mashā‘ir*, ¶553](https://oceanoflights.org/shaykh-ahmad-al-ahsai-books-013-ar/) has the two reciprocal assertions together. Siyyid Kāẓim also gives both exchanges in two explanations of the letters of هو. [All three occurrences](school-double.csv) · [How the two letters can change roles](pronouns.md). This strengthens the case for studying an existing interpretive tradition and limits any claim of novelty for the double exchange.
