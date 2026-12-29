# Reading the Báb’s changed words across the whole commentary on Joseph

The Báb’s commentary on the Sura of Joseph, the *Qayyúmu’l-Asmá’*, repeats Qur’ánic sentences and changes a word here and there. [Frontier 5](../frontiers.md) asked whether those replacement words, read one after another in the order of the manuscript, spell out a sentence. It set a rule: keep the places where a Qur’ánic passage is repeated with exactly one word changed and nothing added or dropped, take the Báb’s word from each, and test the result on chapters nobody had looked at. An [earlier study](../changed-words/README.md) tried six such places. This one applies the rule to all 111 chapters.

**Result.** The replacement words do not form a sentence, and Bahá’u’lláh does not reuse the changed phrases.

- The rule was fixed on 57 chapters and then run once on the other 54. It gave 28 replacement words. Three of the 27 neighbouring pairs also stand side by side somewhere in the Qur’án or the commentary. Shuffled orders of the same words give 4.0 on average (p = 0.86).
- Three language-model readers were given the sequence, three shuffles of it and a comparison list, without labels. None picked the true order. Two found no list more connected than the others, and the third preferred the comparison list.
- None of the 55 changed phrases in the whole commentary occurs in 11,661 original-language texts of Bahá’u’lláh. Four of the Qur’án’s own versions of those phrases do.

- A second text of the commentary has the same changed word at 54 of the 55 places, and the Qur’án’s word at none.
- Photographs of INBA 3 were then read at 56 places by two model readers each, who were not told which wording came from where. They chose the same answer at 55. The typed transcription is right at 45 of the 56. In three places it has the Qur’án’s usual words where the scribe wrote the Báb’s changed ones.
- Where Bahá’u’lláh and ‘Abdu’l-Bahá quote the commentary, the quotations differ from INBA 3 at 16 places. The second text sides with the quotation at 11 of them.

The work leaves reference tables that later studies can use: every place where the commentary repeats four or more Qur’ánic words in a row, every place where Bahá’u’lláh’s writings repeat the commentary word for word, and the differences between two texts of the commentary.

## What was fixed in advance

The [protocol](protocol.md) was written after tuning on the odd-numbered chapters and chapter 14, and before any even-numbered chapter was aligned. Chapters 14 and 27 hold the two comparisons that Frontier 5 asked to keep in the development sample (Qur’án 48:23 and 17:42). The protocol fixes the spelling rule that makes the Qur’án’s ʿUthmání spelling comparable with the typed transcription, the alignment rule, the definition of a qualifying span, the three word sequences to score, both scores and the search in Bahá’u’lláh’s writings. [`frozen.sha256`](frozen.sha256) lists the hashes of the scripts as they stood before the held-out run. Two published scripts differ from those versions only in how the transcription’s location is passed to them: `text.py` and [`qa_parse.py`](../forty-two-verses/qa_parse.py). The published scripts reproduce the frozen alignment, sequence and scores byte for byte.

A span qualifies when a Qur’ánic passage is repeated with exactly one different word and

1. the alignment does not continue after a gap or a second difference within eight words;
2. the commentary’s side lies inside one typed verse;
3. the changed five-word phrase is not itself Qur’ánic wording from somewhere else;
4. the two words differ by more than spelling;
5. the changed phrase is not a stock phrase that the commentary uses three or more times.

## How much of the commentary is the Qur’án word for word

The typed transcription has 97,999 words after the detached *wa* is joined to the next word. Ninety-one per cent of them are word forms that occur in the Qur’án. Runs of at least four equal words holding at least thirteen letters cover 11,178 words (11.4%) in 1,873 segments.

| Segments | Number |
| --- | --- |
| Identical to the Qur’án | 1,683 |
| One word different | 171 |
| Two words different | 19 |

[`concordance.csv`](concordance.csv) lists every segment with its chapter, typed verse, Qur’ánic reference and both wordings. In 66 of the 111 chapters the sura that supplies most of the uniquely placed segments is the sura listed for that chapter in the [earlier chapter map](../verse-spans/map.csv). Most of the others are chapters with few such segments.

## The single changed words

| Of the 171 segments with one different word | Number |
| --- | --- |
| Qualify | 55 |
| Stock phrase of the commentary | 55 |
| Cross a verse end in the commentary | 28 |
| Alignment continues after a gap | 19 |
| Spelling or ending only | 14 |

The largest group set aside is a closing formula. The commentary ends verse after verse with words such as «الله قد كان بكلّ شيء عليماً», and 51 of the 55 stock phrases are this formula aligned with Qur’án 65:12, with *aḥáṭa* (“encompasseth”) changed to *kána* (“hath been”). [`changed-words.csv`](changed-words.csv) lists all 171 with the reason each was kept or set aside.

Several of the 55 qualifying changes are deliberate. Eight put a title that the commentary uses for its author or for the Hidden Imám in place of a word for God, His servant, His guidance, His light, His Messengers or the Prophet.

| Chapter | Qur’án | The Qur’án’s wording | The commentary’s wording |
| --- | --- | --- | --- |
| 7 | 25:1 | sent down the Criterion upon **His servant** | upon **Our Remembrance** (ذكرنا) |
| 29 | 4:171 | say not of **God** aught but the truth | of **Our servant** (عبدنا) |
| 39 | 2:120 | the **guidance** of God is the guidance | the **Remnant** of God (بقيّة الله) |
| 62 | 5:41 | O **Messenger**, let them not grieve thee | O **Beloved** (الحبيب) |
| 65 | 4:48 | God forgiveth not that partners be set up with **Him** | with **the Remembrance** (بالذكر) |
| 68 | 9:32 | God will perfect His **light** | His **Remembrance** (ذكره) |
| 90 | 16:35 | is aught laid upon the **Messengers** but the clear message | upon **the Remembrance** (الذكر) |
| 97 | 8:65 | O **Prophet**, rouse the believers to fight | O **Beloved** (الحبيب) |

Others move the address to the commentary’s own audience. In chapter 111 the people of Yathrib in Qur’án 33:13 become the people of the Euphrates, and in chapter 62 the People of the Book in 5:68 become the People of the Criterion. These are paraphrase in plain sight. They show what the Báb changes. They do not by themselves carry a second text.

## Do the replacement words read as a sentence?

The 28 replacement words from the 54 held-out chapters, in manuscript order:

> رؤياك · منكم · السموات · فاتبعوه · المحرّك · بالله · أحد · يعبدون · ما · بالله · الرسل · أن · الخلق · الحبيب · الفرقان · تبغي · ذكره · الصراط · الكتاب · فاطر · مغفرة · بالحقّ · الذكر · الله · قد · لهو · اتّكل · إن

Word for word: thy vision · of you · the heavens · so follow him · the mover · in God · one · they worship · what · in God · the Messengers · that · creation · the Beloved · the Criterion · thou seekest · His remembrance · the path · the Book · Maker · forgiveness · with the truth · the Remembrance · God · indeed · is surely · relied · if.

| Sequence | Words | Neighbouring pairs attested | Mean over 9,999 shuffles | p |
| --- | --- | --- | --- | --- |
| Primary: qualifying spans | 28 | 3 of 27 | 4.00 | 0.86 |
| Secondary: every one-word change | 99 | 29 of 98 | 30.22 | 0.71 |
| Comparison: the Qur’ánic words that were replaced | 28 | 6 of 27 | 4.65 | 0.28 |

A pair is attested when the two words stand side by side anywhere in the Qur’án or the commentary. A hidden sentence would raise the count for the true order above the shuffles. It is slightly below them.

Three language-model readers each received five unlabelled lists: the primary sequence, three shuffles of it and the comparison sequence. Each translated every list, said whether it states an action and its object, rated it from 0 (unconnected words) to 3 (a connected sentence), and named the most connected list. Two readers rated every list 0 or 1 and named none as more connected than the rest. The third gave 2 to one shuffle and to the comparison list, gave 1 to the true order, and chose the comparison list. No reader chose the true order. [Their answers](readers.md) are given in full. These are model readers. A test with people who read Arabic remains open, though the adjacency score gives it little to find.

Five of the 28 words passed the fixed rule through a conjunction, a prefix or a spelling it did not anticipate: *wa-má* for *má*, *wa-in* for *fa-in*, *an* for *bi-an*, *la-huwa* for *huwa*, and a hamza spelling of *ru’yáka*. They are reported as run. Removing them would shorten the sequence without connecting it.

## Does Bahá’u’lláh use the changed phrases?

For each of the 55 qualifying spans in all 111 chapters, the changed five-word phrase and the Qur’án’s own five words were searched in every eligible original-language text of the [Partial Inventory collection](../partial-inventory/README.md), commit `c6ce6b9`.

| Author | Texts searched | Changed phrases found | Qur’ánic originals found |
| --- | --- | --- | --- |
| Bahá’u’lláh | 11,661 | 0 of 55 | 4 of 55, in 5 texts |
| ‘Abdu’l-Bahá | 10,908 | 0 of 55 | 3 of 55, in 12 texts |
| The Báb, other works | 650 | 1 of 55 | 15 of 55, in 60 texts |

The one changed phrase found is the Báb’s own. His *Kitáb al-Rúḥ* repeats the commentary’s version of Qur’án 22:73, with “those whom they **worship** besides God” for “those upon whom ye **call**” ([BB00009, ¶412](https://portlandiator.github.io/PI_browser/?id=BB00009&paragraph=412&lang=original)). The search therefore finds a reused changed phrase when one exists. With no match in Bahá’u’lláh’s texts there are no replacement words for His writings to select, and the further sequence allowed for in the protocol does not exist.

## Where Bahá’u’lláh does quote the commentary

A second search asked a plainer question: where do Bahá’u’lláh’s writings repeat seven or more consecutive words of the commentary? Wording that is itself Qur’ánic was left out. The search found 158 runs in 111 texts. Most of the short ones are formulas of praise that both authors use, such as «الله يفعل ما يشاء ويحكم ما يريد». Thirty-six runs in 21 texts contain at least one word form that never occurs in the Qur’án. Twenty-four of those have ten or more words. They stand in ten texts and come from eight chapters.

| Chapter | Longest shared run | Opening of the longest run | Where it stands in Bahá’u’lláh’s writings |
| --- | --- | --- | --- |
| 4, typed verses 37–38 | 28 words | يَشرَبُ المآء في الكأسين هما قد كانا بإِذن … | [BH00135 Commentary on a verse from the Qayyumu'l-Asma, ¶2](https://portlandiator.github.io/PI_browser/?id=BH00135&paragraph=2&lang=original) |
| 24, typed verse 24 | 12 words | مِنَ الزّوال في حول المآء عَلَي المآء حول … | [BH00073 Tafsir-i-Hu, ¶49](https://portlandiator.github.io/PI_browser/?id=BH00073&paragraph=49&lang=original) |
| 28, typed verse 34 | 28 words | الإِبرة في الطّور الأَكبر ليموتنّ الطّوريّون في السّينآءِ … | [BH00006 Lawh-i-Sarraj, ¶31](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=31&lang=original) · [BH00127 Suriy-i-Qahir, ¶34](https://portlandiator.github.io/PI_browser/?id=BH00127&paragraph=34&lang=original) · [BH00670, ¶5](https://portlandiator.github.io/PI_browser/?id=BH00670&paragraph=5&lang=original) · [BH00705, ¶11](https://portlandiator.github.io/PI_browser/?id=BH00705&paragraph=11&lang=original) |
| 29, typed verse 19 | 10 words | تَاْللَّهِ الحقّ إِنِّي لحوريّة قد ولدتني البهآء في … | [BH00367 Suriy-i-Husayn, ¶16](https://portlandiator.github.io/PI_browser/?id=BH00367&paragraph=16&lang=original) · [BH06412, ¶3](https://portlandiator.github.io/PI_browser/?id=BH06412&paragraph=3&lang=original) |
| 54, typed verse 21 | 17 words | الغلام فهو من نار الشّجرة الخضرآء الموقدة من … | [BH00006 Lawh-i-Sarraj, ¶237](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=237&lang=original) |
| 57, typed verse 9 | 25 words | لقد خلق اللّه في حول ذلك الباب بحوراً … | [BH00004 Kitab-i-Badi', ¶438](https://portlandiator.github.io/PI_browser/?id=BH00004&paragraph=438&lang=original) · [BH00006 Lawh-i-Sarraj, ¶234](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=234&lang=original) · [BH00097, ¶21](https://portlandiator.github.io/PI_browser/?id=BH00097&paragraph=21&lang=original) |
| 58, typed verses 37–39 | 18 words | يَا سَيّدِ الأَكبر مَا أَنَا بشيءٍ إِلَّا قَدْ … | [BH00002 Kitab-i-Iqan (The Book of Certitude), ¶259](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=259&lang=original) · [BH00033, ¶3](https://portlandiator.github.io/PI_browser/?id=BH00033&paragraph=3&lang=original) |
| 93, typed verse 19 | 11 words | البهآء بالحقّ الأَكبر قد كنت فوق مطلع ياقوتة … | [BH00006 Lawh-i-Sarraj, ¶233](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=233&lang=original) |

Four more chapters share only shorter runs of that kind.

| Chapter | Longest shared run | Opening of the longest run | Where it stands in Bahá’u’lláh’s writings |
| --- | --- | --- | --- |
| 30, typed verse 39 | 8 words | الشّجرة المُخرجة في الباب عَلَي الأَرض بغير الحقّ … | [BH00367 Suriy-i-Husayn, ¶14](https://portlandiator.github.io/PI_browser/?id=BH00367&paragraph=14&lang=original) |
| 47, typed verses 11–20 | 9 words | لا إِله إِلَّا هو الفرد الواحد الأحد الصّمد … | [BH00026, ¶75](https://portlandiator.github.io/PI_browser/?id=BH00026&paragraph=75&lang=original) · [BH00593, ¶5](https://portlandiator.github.io/PI_browser/?id=BH00593&paragraph=5&lang=original) · [BH01334, ¶2](https://portlandiator.github.io/PI_browser/?id=BH01334&paragraph=2&lang=original) · [BH03657, ¶3](https://portlandiator.github.io/PI_browser/?id=BH03657&paragraph=3&lang=original) · [BH05979, ¶2](https://portlandiator.github.io/PI_browser/?id=BH05979&paragraph=2&lang=original) |
| 64, typed verse 7 | 8 words | لا إِله إِلَّا أَنت وحدك لا شريك لك … | [BH00769, ¶8](https://portlandiator.github.io/PI_browser/?id=BH00769&paragraph=8&lang=original) · [BH00775 Lawh-i-Hamd-i-Musha'sha', ¶4](https://portlandiator.github.io/PI_browser/?id=BH00775&paragraph=4&lang=original) · [BH06400, ¶2](https://portlandiator.github.io/PI_browser/?id=BH06400&paragraph=2&lang=original) |
| 80, typed verse 8 | 7 words | يا ملأ الأَنوار اسمعوا نِداء اللّه من … | [BH01126, ¶3](https://portlandiator.github.io/PI_browser/?id=BH01126&paragraph=3&lang=original) |

The rows for chapters 47 and 64 are doxologies (“no God is there but Him, the Single, the One, the Peerless, the Eternal” and “no God is there but Thee, alone, without partner”). Wording like this is common in devotional Arabic, so these rows show a shared formula and are not evidence that the commentary is being quoted. The two addresses that open “O peoples of the earth, hear my call” and “O concourse of lights, hear the call of God” each stand more than once in the commentary.

[`quotations.csv`](quotations.csv) lists every run for Bahá’u’lláh and ‘Abdu’l-Bahá. Three things stand out.

- The Tablet catalogued as a “Commentary on a verse from the Qayyúmu’l-Asmá’” (BH00135) quotes typed verses 37 and 38 of chapter 4 in full, which places the verse in the commentary. The Tablet of ‘Abdu’l-Bahá catalogued under the same description (AB00017) quotes the same two verses phrase by phrase. The catalogue gives neither Tablet a chapter reference.
- The longest quotations are from chapters 4, 28, 54, 57 and 58. Chapter 28 is the verse that warns of a needle’s eye of the mystery appearing on Sinai. Chapter 57 is the passage about the ark and the people of Bahá. Chapter 58 is the address to the Remnant of God that the *Kitáb-i-Íqán* quotes.
- The *Lawḥ-i-Sarráj* quotes the commentary most often, with seven runs from chapters 28, 54, 57 and 93. The *Kitáb-i-Badí‘* follows with four runs, all from chapter 57.

Several of these quotations were already on record. A [comparison of witnesses](../text-families/cross.csv) had linked the second text of the commentary to the quotations in chapters 4, 28, 57 and 58 through exact stretches of 21 words or more. The quotations from chapters 24, 29, 30, 54 and 93 were not in that list.

These are the passages where a reading rule that links the two authors has verbatim text on both sides. Any future cross-author test on the commentary can start from this list instead of from a search.

## How exactly do the quotations follow the commentary?

[`collate.py`](collate.py) lines up each quoting passage with the commentary, word against word. A passage is a paragraph that holds one of the runs above with at least one word form the Qur’án lacks. There are 30 of them, 25 in Bahá’u’lláh’s writings and five in ‘Abdu’l-Bahá’s, and together they cover 738 words of the commentary. Twenty passages follow the typed transcription of INBA 3 without any difference. The other ten differ from it at 16 places. [`quotation-variants.csv`](quotation-variants.csv) lists every difference in every passage.

| Chapter, typed verse | INBA 3 as typed | Quotation | Quoted in | Second text | INBA 3 in the photographs |
| --- | --- | --- | --- | --- | --- |
| 4, 37 | مرتفعين | المرتفعين | BH00135 | neither (مرتفعاً) | as typed |
| 4, 38 | لصاحبيه | لصاحبه | BH00135 | as the quotation | as typed |
| 28, 34 | بالحقّ هنالك | بالحقّ الأكبر هنالك | BH00006, BH00127, BH00670 | as the quotation | as typed |
| 28, 34 | سمّ من الإبرة | سمّ الإبرة | BH00006, BH00127, BH00670 | as the quotation | as typed |
| 28, 34 | على الحقّ بالحقّ | بالحقّ على الحقّ | BH00006, BH00670 | as the quotation | as typed |
| 29, 19 | على نفس | لنفس | BH06412 | as INBA 3 | as typed |
| 30, 39 | هذا | هذه | BH00367 | as the quotation | as the quotation |
| 54, 21 | لما قدّر | لما قد قدّر | BH00006 | as the quotation | as typed |
| 54, 21 | أبواه | ابويه | BH00006 | as the quotation | as typed |
| 57, 9 | في | من | BH00004 | as the quotation | as typed |
| 57, 9 | فوق | مافوق | BH00004 | as INBA 3 | as typed |
| 57, 9 | السّرّ | السّتر | BH00004 | as the quotation | not settled |
| 57, 10 | الأنفس في | في الأنفس | BH00004 | as the quotation | as typed |
| 57, 11 | فيومئذ | فسوف | BH00004 | as INBA 3 | as typed |
| 57, 11 | زمراً | رمزاً | BH00004 | as INBA 3 | as typed |
| 58, 39 | أفديت | فديت | AB00003, BH00002 | as the quotation | as typed |

The last two columns come from the two checks described in the next sections: a second text of the commentary, and a blind reading of the photographs of INBA 3 at each of these places.

At 14 of the 16 places the scribe of INBA 3 wrote what the transcription has. These are real differences between this copy and the quotations, and not typing errors. At nine of the 14 the second text agrees with the quotation. One difference disappears: in chapter 30 the manuscript has «هذه», as the *Súriy-i-Ḥusayn* quotes it. One was not settled. In chapter 57, verse 9, one reader saw «السرّ» with medium confidence and the other «السّتر» with low confidence.

The pattern suggests that the copy which Bahá’u’lláh’s quotations follow was closer to the second text than to INBA 3. It is not a test of that. The places are few, several stand in the same sentence, and most are small words. The printed or typed texts of the quotations have their own history too. An earlier study had found the first of these differences in [chapter 4](../text-families/witnesses.md).

A [later study](../quotation-copies/README.md) looked up these places in two photographed copies, Princeton 41 and the Bayanic scan. Both have the quotation’s wording at all eleven places where the second text does. The same study read the quoted passages of Princeton 41 in full and found other differences there, so that copy is not shown to be the one the quotations follow either.

## A second text of the commentary

Everything above rests on one typed transcription of one manuscript. The Partial Inventory collection holds its own original-language text of the commentary under BB00002. It is not a copy of the INBA 3 transcription, since its wording differs from it in every chapter. The collection does not say which manuscript or edition it follows. An [earlier comparison](../text-families/endings.md) found that it shares long doubled passages with Princeton 41 and the Bayanic scan that INBA 3 has once. [`second_text.py`](second_text.py) finds its 111 chapters by their headings and compares them with INBA 3 under the same spelling rule. This comparison was added after the held-out score. Nothing in it was fixed in advance.

| | Words |
| --- | --- |
| INBA 3 as typed | 97,999 |
| Second text | 96,587 |
| Words of INBA 3 that stand at the same place in the second text | 91,621 (93.5%) |
| Words that differ only in word division, a conjunction, alif, the article, spelling or an ending | 4,053 |
| A different word at the same place | 824 |
| Words in a stretch that is worded differently | 801 |
| Words that the second text lacks at that place | 700 |

The share of matched words runs from 86% in chapter 57 to 97% in chapter 34. Five chapters have a passage that stands at a different place in the second text. In chapter 30 the verse that the *Súriy-i-Ḥusayn* quotes is followed by three more typed verses in INBA 3 and is the last verse in the second text.

### The changed words are in both texts

The second text was read at each place where INBA 3 changes one word of a Qur’ánic phrase ([`second-text-changed-words.csv`](second-text-changed-words.csv)).

| One-word differences in INBA 3 | Number | Same word in the second text | The Qur’án’s word | Another word |
| --- | --- | --- | --- | --- |
| Qualifying | 55 | 54 | 0 | 1 |
| Set aside as spelling or ending only | 14 | 9 | 5 | 0 |
| Set aside for another reason | 102 | 100 | 0 | 2 |

At the one qualifying place that differs, chapter 66 on Qur’án 6:114, both texts depart from the Qur’án’s *abtaghí* (“shall I seek”). INBA 3 has *tabghí* and the second text *nabtaghí*. Twenty-seven of the 28 words of the held-out sequence are the same in the second text. The five places where the second text has the Qur’án’s word are all ones that the rule had already set aside as spelling. One is the slip in chapter 101 noted under Limits, where the second text reads *nazagha* with the Qur’án. The two other differences in the last row are the same word printed without a space before its neighbour. The photographs of INBA 3 have *tabghí*, as typed. The null result above therefore does not come from one typist’s slips.

### The census of changed words depends on the text

The comparison also runs the other way. INBA 3 has 1,683 runs that repeat the Qur’án exactly. The second text has the same wording at 1,604 of them and differs only in spelling, an ending or the article at 23. One run could not be placed. At the other 55 the second text differs by at least one word, so that INBA 3 has the Qur’án’s plain wording and the second text does not ([`second-text-runs.csv`](second-text-runs.csv)). Some of these are changes of the kind this study looks for. Fourteen of them were looked up in the photographs of INBA 3: ten of the twelve runs where one word differs (the other two differ only in the form of the same word), and four reworded runs where a word is added or replaced.

| Chapter | Qur’án | INBA 3 as typed | Second text | INBA 3 in the photographs |
| --- | --- | --- | --- | --- |
| 4 | 22:17 | witness over all things (شهيداً) | encompassing all things (محيطاً) | as typed |
| 40 | 14:9 | the story of those who (الّذين) | the story of the former peoples (الأوّلين) | as typed |
| 56 | 2:165 | besides God (من دون الله) | besides the Gate (من دون الباب) | neither: «من دون انداداً», with no noun |
| 70 | 9:31 | worship one God | worship God, one God | as typed |
| 81 | 2:104 | O ye who believe | O believers | as typed |
| 84 | 4:105 | the Book (الكتاب) | the verses (الآيات) | as typed |
| 90 | 6:108 | those who call, besides | those who call the Gate, besides | as typed |
| 92 | 22:5 | a drop (نطفة) | a point (نقطة) | as typed |
| 97 | 9:5 | the **sacred** months (الحرم) | the **known** months (المعلومات) | as the second text |
| 97 | 2:190 | fight in the path of **God** | in the path of **the Remembrance of God** (ذكر الله) | as the second text |
| 105 | 4:94 | what ye do (تعملون) | what ye know (تعلمون) | as typed |
| 107 | 5:3 | consecrated (أهلّ) | made lawful (أحلّ) | as typed |
| 108 | 41:37 | Him (إيّاه) | Us (إيّانا) | as typed |
| 110 | 20:14 | I am **God** (الله) | I am **the Truth** (الحقّ) | as the second text |

Both readers agreed at all fourteen places. In the two runs of chapter 97 and the one of chapter 110, the scribe of INBA 3 wrote the changed word, and the typed transcription has the Qur’án’s. In chapter 56 the scribe left out a word and the typist supplied it. In all four the typed text is the familiar verse. A typist who knows the Qur’án by heart could easily restore it without noticing, and a search for changed words run on such a transcription will miss some.

The rule was therefore run again on a copy of the transcription corrected at these four places, at the chapter 30 place above and at the slip in chapter 101 noted under Limits. One more span qualifies, the “known months” of chapter 97, which makes 56 in all. That chapter is in the development half. The 28 held-out words and their scores are unchanged. The other corrections do not produce a span that the rule accepts: the one in chapter 110 leaves too few equal words around it. The published tables keep the transcription as typed.

### The detached letters

Most chapters open with a group of detached letters after the verse of the Sura of Joseph. The typed transcription sets such a group apart in 106 chapters. The second text has the same letters in 82 of them ([`second-text-letters.csv`](second-text-letters.csv)).

In ten chapters (17, 19, 26, 34, 47, 75, 76, 84, 86 and 99) INBA 3 as typed adds a final alif that the second text lacks. In thirteen the letters differ, and in chapter 22 the second text has none. All 24 were looked up in the photographs.

| Chapter | INBA 3 as typed | Second text | INBA 3 in the photographs |
| --- | --- | --- | --- |
| 10 | المغ | المع | as typed |
| 13 | طهم | طهسم | طهسم, as the second text |
| 18 | كهيص | كهيعسن | neither: كهيعس |
| 22 | طظل | (none) | as typed |
| 32 | كهيعص | كهيعق | كهيعق, as the second text |
| 37 | فعسن | قعسن | as typed |
| 40 | طه | طمه | طمه, as the second text (one reader was close to undecided) |
| 42 | المرا | الرا | as typed |
| 44 | طمرا | طمس | as typed |
| 53 | كهم | كهسم | as typed |
| 55 | كهعغ | كهمغ | as typed |
| 70 | الم | المر | as typed |
| 87 | المرا | الر | as typed |
| 91 | المرا | الر | as typed |
| The ten with a final alif | | no alif | as typed in all ten |

Both readers gave the same letters in all 24 chapters. The final alif is the scribe’s own. Chapters 13, 18, 32 and 40 of the typed transcription need correcting.

This bears on a lead listed in [Frontier 3](../frontiers.md). An earlier count found three distinct openings of INBA 3 whose letters add up to a multiple of 171. [`opening_letters.py`](opening_letters.py) repeats that count with the same null models ([`opening-letters.json`](opening-letters.json)).

| Openings | Distinct strings | Multiples of 171 | Expected | p | Among *alif–lām–mīm* with a suffix | p |
| --- | --- | --- | --- | --- | --- | --- |
| INBA 3 as typed | 52 | 3 | 0.47 | .012 | 3 of 25 | .052 |
| Second text | 56 | 3 | 0.52 | .015 | 3 of 26 | .057 |
| INBA 3 corrected from the photographs | 53 | 3 | 0.49 | .013 | 3 of 25 | .052 |

The same three strings, المق, الميص and المعرا, appear each time. In the second text one of the two chapters with المعرا (chapter 17) has المعر instead. The lead survives a better reading of INBA 3 and a second text, and gets no stronger. The three counts share nearly all their letters, so they are not three pieces of evidence. The photographs were read only in the 24 chapters where the two texts differ. A slip that both texts share would not be found.

## What the photographs of INBA 3 have

The sections above report a [blind reading of the photographs](manuscript-check/results.csv) at 56 places. They are the 16 differences between quotations and INBA 3, 16 differences between the two texts of the commentary, and the 24 groups of detached letters. Each place was given to two language-model readers with both wordings, labelled A and B in random order. They were told to decide from the ink, and were not told which wording came from which text ([first wording list](manuscript-check/wording-instructions-1.md), [second list](manuscript-check/wording-instructions-2.md), [letters](manuscript-check/letters-instructions.md), [three places read in the rescan](manuscript-check/rescan-instructions.md)). A wording counts only where both chose it.

| Places | Number | As typed | As the other text | Neither | Readers differ |
| --- | --- | --- | --- | --- | --- |
| Quotation against INBA 3 | 16 | 14 | 1 | 0 | 1 |
| Second text against INBA 3 | 16 | 11 | 4 | 1 | 0 |
| Detached letters | 24 | 20 | 3 | 1 | 0 |

The places were chosen because two texts differ there, so eleven places out of 56 is not the transcription’s error rate. It shows what kind of error to expect.

Page 10 of the manuscript, which holds three of the places, is out of order in the standard facsimile. The [page concordance](../text-families/order.md) says where it is. Those three places were read in the library’s rescan. A place in chapter 57 was listed by mistake and is left out of the count.

## Limits

- The main run used one typed transcription of one manuscript, INBA 3. The transcription has slips. In chapter 101 it reads *nazaʿa* where Qur’án 12:100 has *nazagha*, and the photographs have *nazagha*. At the places listed above it has the Qur’án’s wording where the manuscript does not. Places where the typed transcription and the second text agree on the Qur’án’s wording were checked later in a [sample of 36](../restored-runs/README.md), and none departs from the Qur’án in the photographs.
- The [verse-mark study](../forty-two-verses/README.md) found that the manuscript lacks some of the typed verse marks. A span rule that depends on typed verse ends inherits that.
- The rule sees only runs with at least four equal words in a row on one side of a change, or two on each side. Looser paraphrase is invisible to it. The reworking of Qur’án 17:42 in chapter 27, where several words change, is an example.
- The readers were language models. Claude Opus 5.5 read the photographs, except that Claude Fable 5.2 was one of the two readers for the first wording list. Two readers of the same family may make the same mistake. A person who reads Arabic manuscripts should confirm the corrections.
- Five consecutive words is a strict test of reuse. A looser search might find echoes that this one misses. It would also find more formulas.
- The collection holds the texts its compilers could transcribe. A text absent from it was not searched.

## Rerun

The scripts need Python 3.9 or later and no packages. `inba3.txt` is the `textutil` export of the Afnan Library’s typed transcription of INBA 3 (SHA-256 `7d3ac420bb478e3b39873c6dc12775dc2e10483b033e9c26f6d737d093937189`). `quran.json` is quran-json 3.1.2 (SHA-256 `d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4`). `COLLECTION` is the `data/collection` folder of the PI Browser repository at the commit above.

```sh
python3 align.py inba3.txt quran.json dev.json --chapters dev
python3 align.py inba3.txt quran.json held.json --chapters held
python3 align.py inba3.txt quran.json all.json --chapters all
python3 extract.py inba3.txt held.json held_rows.json
python3 score.py inba3.txt quran.json held_rows.json held-out-score.json reader-lists.txt reader-key.json
python3 tables.py inba3.txt all.json .
python3 transfer.py inba3.txt quran.json COLLECTION ../partial-inventory transfer.json dev.json held.json
python3 quotes.py inba3.txt quran.json COLLECTION ../partial-inventory quotations.json
python3 collate.py inba3.txt COLLECTION ../partial-inventory quotations.json quotation-variants.csv quotation-variants.json
python3 second_text.py inba3.txt COLLECTION ../partial-inventory concordance.csv changed-words.csv quotation-variants.csv .
python3 manuscript-check/check.py manuscript-check/key.json manuscript-check/readings.json manuscript-check/results.csv manuscript-check/results.json
python3 opening_letters.py inba3.txt second-text-letters.csv manuscript-check/results.csv opening-letters.json
```
