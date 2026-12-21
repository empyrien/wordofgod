# Can shapes order the names?

We can check what three and four mean when the author actually spells out the names. The earlier [weekday study](../weekday/days.md) supplies the control, the Báb’s [Book of Names, ¶¶1764–1767](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1764&lang=original). Triangle before square and ‘Alí before Muḥammad have the same written lengths, three then four. Saiedi also discusses the Báb’s use of the triangle and square and translates the language in ¶3096 in [Gate of the Heart, pp. 108–109](https://chupin.ru/library/NaderSaiedi/Gate_of_the_Heart.pdf#page=114). Other project work on these passages preceded our reading, including the local study *What the triangle and square can and cannot supply* (research/quotation-sources, commit 700e1fa). We treat those examples as replications.

## What a reversal does

For [BB00032 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=8&lang=original) we [predicted محمد علي](transfer-plan.md) from the reversed order after seeing the clue and title. See [INBA 69 p. 123](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=125) and [p. 129](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=131). Compare [INBA 14 p. 8](https://www.datocms-assets.com/74307/1659038144-inba_v014.pdf#page=5) and [p. 14](https://www.datocms-assets.com/74307/1659038144-inba_v014.pdf#page=8). Paragraph 19 discusses **both** علي و محمد and محمد و علي. The possible recipient Mírzá Muḥammad-‘Alí Nahrí in [Muḥammad-Ḥusaynī’s study, p. 806](https://bahai-library.com/bahailib/377.pdf#page=819) appears to be inferred from the same clue. We lack an independent rubric choosing the name. The related records BB00145 and BB00564 do not supply a second identified case under the same rule.

The [finite name set](../blind/predict.py) gives 182 possible four-then-three pairs. Adding 202 leaves محمد علي and نبيل علي. Requiring the exact reverse of the weekday spelling leaves one. Those extra restrictions do almost all the work. They are assumptions.

## All the ordered calls

The [plan](geometric-plan.md), [masked locations](masked.json) and [frozen calls](shape-calls.md) specify literal before or after between a triangle and square term, no more than eight intervening words. All six additional calls predicted علي محمد. Each required the actual paired words within the paragraph or three on either side, or a separate catalogue identification. They returned **zero local word confirmations**.

| Source | What one can check |
| --- | --- |
| [BB00084 ¶5](https://portlandiator.github.io/PI_browser/?id=BB00084&paragraph=5&lang=original) | Ordered terms with no qualifying name pair nearby. |
| [BB00003 ¶3096](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3096&lang=original) | A self-designation in a testimony. A later comparison with Bahá’u’lláh is given below. |
| [BB00003 ¶4219](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4219&lang=original) | A sequence of designations. Substitutions with shorter flanks include seven and eight letters. |
| [BB00416 ¶4](https://portlandiator.github.io/PI_browser/?id=BB00416&paragraph=4&lang=original) | No exact pair nearby. |
| [BB00014 ¶120](https://www.datocms-assets.com/74307/1659043373-inba_v040.pdf#page=113) | The square appears after the triangle in descent and is reversed in ascent. The text names guardianship and prophethood. It does not spell the predicted ordered pair out here. |
| [BH09581 ¶2](https://portlandiator.github.io/PI_browser/?id=BH09581&paragraph=2&lang=original) | The phrase ثای تثلیث قبل تربیع and the word for fruit give an additional indication of the Báb. This still fails the literal word test. |

There were 35 paragraphs with 42 possible pairs. Besides the eight directional examples, 24 were close without the direction term and ten more distant. Two close candidates give the opposite order in a name search. At BB00022 ¶37 the neighbouring ¶34 says محمد و علي. BB00014 ¶82 gives محمدا و عليا as the start of a **seven-name list**. The known weekday passage appears twice in the search when the additional close pair is counted. Neither a thematic connection nor two mentions in one passage are independent forecasts. [All 42 searches](scores.json) · [Rules](shapes.py) · [Name search](score.py)

**Competing syntax.** [BH00076 ¶31](https://portlandiator.github.io/PI_browser/?id=BH00076&paragraph=31&lang=original) has square in the form of triangle, independently read as Ḥusayn-‘Alí in [a study of Sūriy-i-Aṣḥáb, p. 93](https://oceanoflights.org/file/Publications-02_20.pdf#page=93). The simple printed-order expansion to Muḥammad-‘Alí fails this check. The [head noun comparison](anchors-plan.md) could distinguish two *other* readings only at [BH00335 ¶11](https://www.bahai.org/r/998154401), with هيئة before هيكل. There is no separate explicit expansion there. The similar pairs in BH01363 ¶6 and BH00784 ¶3 do not distinguish the two rules. BB00014 ¶¶82, 84, 120 and BH00132 ¶10 were the four direction candidates in the wider screening. No further independent ordered expansion tied to descent or ascent resulted.

**Commentary collection.** Seven paragraphs, sixteen pairs, twelve close, none with the required before or after. The nearby name matches all occur around the already known discussion in AB00046 ¶7. [AB00017 ¶24](https://www.bahai.org/r/535349988) does not give a separate choice of the spellings for the two shape terms. [Search](ab-shapes.json) · [Scores](ab-scores.json)

## A comparison between the two authors

We removed the span from the first shape term through the second and looked for a replacement of one to eight tokens. When حروف or ذات حروف immediately preceded it we tested those longer spans too. The [34 defined spans](gaps.json) produced no alternative with all three words on **both** sides fixed. At two words on each side, six queries produced 43 alternative strings. The positive comparison is a sensitivity finding.

| Source | Left | Variable expression | Right |
| --- | --- | --- | --- |
| [Báb, BB00003 ¶3096, D 378, right lines 5–6](https://bayanic.com/lib/scan/sacred/Point/Asma/three/ASMA-D-378.jpg) | و ان | ذات حروف المثلث قبل المربع | مظهر نفسه |
| [Bahá’u’lláh, BH01816 ¶1, INBA 36 p. 103](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=104) | و ان | عليا قبل محمد | مظهر نفسه |
| [BH02737 ¶2](https://portlandiator.github.io/PI_browser/?id=BH02737&paragraph=2&lang=original) | و ان | عليا قبل نبيل | مظهر نفسه |

The first expression identifies a bearer of letters of triangle before square. The second and third name ‘Alí before Muḥammad or Nabíl. The final ا in عليا is grammatical. The parallel gives a concrete textual reason to connect the forms. Eighteen alternatives fit the two-sided surface frame alone, including unrelated uses.

Requiring لا اله الا هو, up to two words beginning with ال, then و ان or وان, a one-to-eight-word subject and مظهر نفسه left just the three cases above and three instances of عليا alone (BH04755, BH00784, BH00227). That restriction was designed after seeing the motivating passage. For the new prediction with مظهر امره, none of three matches supplied عليا قبل محمد. One gave عليا and two gave عليا قبل نبيل مظهر ذاته و. The latter two are the [very close pair](alternatives.md) and also show the risk of letting a mechanical match run into the next predicate. [Plan](testimony-plan.md) · [Evidence](testimony.json)

Another prediction for [BB00666 ¶5](https://portlandiator.github.io/PI_browser/?id=BB00666&paragraph=5&lang=original) was the eight-letter title باب الباب. The work mentions seven then eight, without confirming that title. The alternative بهاء الله appears in the opening. It cannot count as an equation. In 29 eight-letter marker hits the primary screen found no local equation with the proposed title. The actual title was caught in BB00047 ¶52 and BH02278 ¶4 under the two spelling forms. The search found no overlap between them and the marker. No separate eight-letter identification is claimed.

## The thāʾ and the fruit

We checked [INBA 38 p. 56](https://www.datocms-assets.com/74307/1659043383-inba_v038.pdf#page=58) and [INBA 36 p. 329](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=330) for BH09581. The wording associates thāʾ with three before four and later mentions fruit. The headings differ. [Rafatí, Yádnámih, pp. 223–225](https://bahai-library.com/bahailib/326.pdf#page=231) already groups this with language pointing to the Báb. Compare [the Báb’s signature and the note on the initial of *Thamarih*](https://www.bahai.org/library/authoritative-texts/the-bab/selections-writings-bab/10#394248174). This is support for an identification, not a new interpretation of thāʾ.

The narrow detector found thāʾ in 52 Báb and 6 Bahá’u’lláh paragraphs. One in each set also contained the narrow fruit marker, BB00204 and BH09581. Only the latter had both shapes. The wider search across whole works finds five BB and two BH records with both markers, more if longer derivatives of ثمر are admitted. In [BH00181 ¶22](https://portlandiator.github.io/PI_browser/?id=BH00181&paragraph=22&lang=original), compare [Princeton MS 22](https://iiif-cloud.princeton.edu/iiif/2/3e%2F58%2F88%2F3e5888f003904dd2bb9b3d31bb4f7348%2Fintermediate_file/full/1270,/0/default.jpg). The nearby Primal Point supports the proposed association for حمامة الثاء. We did not find an explicit gloss of that very phrase. [Second-source plan](independent-plan.md) · [Rival plan](rivals-plan.md) · [Letter-by-letter counts](signals.json) · [Controls](controls.json)

### One exact continuation

The separate [three forecasts](parallel-plan.md) included one next word after the fragment «ان عليا قبـ» in a letter of the Báb. We called **محمد** after قبل, with نبيل recorded as the equal-valued rival. [BB00339 ¶7](https://portlandiator.github.io/PI_browser/?id=BB00339&paragraph=7&lang=original) and [Labíb’s edition, letter 16, p. 40](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=40) agree. The name ‘Alí was visible. Only **one** token was forecast. It is the only instance of the longer strict prefix in the BB partition.

In the 20 numbered *Kitáb al-Váḥid* records, the eighth [BB00442 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00442&paragraph=8&lang=original) and twelfth [BB00392 ¶4](https://portlandiator.github.io/PI_browser/?id=BB00392&paragraph=4&lang=original) have a three-before-four designation in the testimony. The twelfth also uses حجته as in the sixteenth. The ninth, [BB00437 ¶5](https://portlandiator.github.io/PI_browser/?id=BB00437&paragraph=5&lang=original), has الثاء الثمر in the pinned transcription, while [the printed p. 30](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=30) reads المثمر. It is unsafe to treat these as mechanically different signatures based on a digital reading alone. [All 20 records](parallel.json)

The harder [choice between the two names](alternatives.md) shows why this isolated success cannot identify a general decoding rule.
