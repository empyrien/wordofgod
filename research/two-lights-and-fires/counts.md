# Seven-letter substitutions in the pinned originals

Across all **60,144** pairs of seven-letter words with one intervening token in the six corpus panels, the only forward **ي → ا** substitution at position six is the known text in **BB00002 ¶2189**. This whole-corpus result ignores cues. In the separate cue-based comparison, the known passage is also the only seven-letter substitution in a following window. Bahá’u’lláh has one contextually valid reference to seven letters, an epithet, and its sixteen following tokens contain zero seven-letter words. The other surface cue means **twenty-seven letters**. [Corpus totals and cue sensitivities](summary.json) · [Bahá’u’lláh’s two surface windows](bh-seven-windows.csv)

## Corpus and spelling rules

The six panels contain 12,454,092 normalized tokens. The scan uses the existing representative inventory records for BB and BH, the separately attributed AB originals, 299 Ocean of Lights DOCX editions for Shaykh Aḥmad and Siyyid Káẓim, and Arabic Qur’án JSON 3.1.2. A window stops at a paragraph or Qur’án verse boundary unless explicitly marked as the joined-paragraph sensitivity. Coordinates give the source paragraph or verse and the one-based normalized token position. Manuscript pages and vowel-sensitive quantities require a separate reading. [Inventory snapshot](../partial-inventory/snapshot.json) · [Representative records](../text-families/components.csv) · [School editions](../points-and-direction/school-sources.json) · [Qur’án JSON](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json)

The inherited normalizer applies NFKC, removes vowel and other combining marks including shadda, removes joining controls and taṭwīl, and regularizes alif and Persian forms of yāʾ and kāf. A target word is an entire normalized Arabic or Persian letter token. Articles and conjunctions stay in the word when it is printed joined, and each written letter counts once. The gap-two pair has exactly one intervening token. The two words must match elsewhere and differ at one index. No insertion, word joining, or article subtraction makes the target length. [Fixed rules](plan.md) · [Scanner](lights_scan.py)

The cue accepts either order and the normalized forms **حرف، أحرف، حروف** including an ending case alif. The literal count is given separately from the definite-article count and from bound conjunctions or prepositions. The ledger also distinguishes a detached token outside the cue, a detached token between its two lexical parts, and an attached prefix recovered on a written digit from the raw text. A cue with a detached word between its parts is an exploratory three-token candidate and stays outside the two-written-word counts. Digit forms 7, ٧ and ۷ are accepted, along with the corresponding decimal forms from three through ten. None occurs in a matching cue in these files. The enumerated Arabic and Persian spelling families are listed below. [All cue forms and contexts](cues.csv.gz)

| Number | Main Arabic spellings | Persian spellings |
| --- | --- | --- |
| 3 | ثلاث، ثلاثة، ثلث، ثلثة | سه |
| 4 | أربع، أربعة | چهار، چار |
| 5 | خمس، خمسة | پنج |
| 6 | ست، ستة | شش |
| 7 | سبع، سبعة | هفت |
| 8 | ثمان، ثماني، ثمانية، ثمنية | هشت |
| 9 | تسع، تسعة | نه |
| 10 | عشر، عشرة | ده |

The explicit spellings also include the common corresponding ه endings and selected written case-alif forms. Neighboring numeral words can turn an apparent simple number into a compound. Unvocalized **ثلث** can denote a third, Persian **نه** can be a negator, and a title can carry a number without setting up a local spelling exercise. The lexical ledger retains these forms. The contextual table below reviews every seven cue, and the broader comparison excludes identified compounds, misleading homographs and overlapping mentions. Its other-number denominators remain a screened spelling census, with representative contexts and identified false positives retained. [Cue reviews](cue-readings.csv) · [Cue and length matrix](length-matrix.csv.gz)

## Seven in context

| Panel | Bare | Article only | Bound preposition | Word-form candidates | Contextually valid | Valid after excluding the known |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bahá’u’lláh | 1 | 1 | 0 | 2 | 1 | 1 |
| The Báb | 18 | 218 | 1 | 237 | 236 | 235 |
| ‘Abdu’l-Bahá | 1 | 2 | 0 | 3 | 3 | 3 |
| Shaykh Aḥmad | 1 | 4 | 0 | 5 | 4 | 4 |
| Siyyid Káẓim | 2 | 1 | 0 | 3 | 2 | 2 |
| Qur’án | 0 | 0 | 0 | 0 | 0 | 0 |

No seven cue uses a bound conjunction or has detached material between the two cue words in these editions. A detached **و** precedes the letter noun in BB00032 ¶43. The other external detached **و** is part of the Persian numeral **بيست و هفت** in BH00002 ¶273. The Báb’s bound-preposition example is **بحروف السبعة** at BB00003 ¶79. His total includes 223 cues in the explicit **ذات حروف السبع** epithet pattern or its bare-number spelling, and many are in the same work. BB00237 ¶15 has two overlapping readings of the same phrase with seven on either side of the word for letters, counted once in the contextual result. Shaykh Aḥmad’s excluded window has the continuation **والعشرين** and a variant reading. Siyyid Káẓim’s excluded window means “from one to seven, letter by letter.” Two of Shaykh Aḥmad’s valid windows share their full printed context across SA063 and SA064. [BB00032 ¶43](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=43&lang=original) · [BB00003 ¶79](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=79&lang=original) · [BB00237 ¶15](https://portlandiator.github.io/PI_browser/?id=BB00237&paragraph=15&lang=original) · [SA058](https://oceanoflights.org/shaykh-ahmad-al-ahsai-books-058-ar/) · [SK022](https://oceanoflights.org/sayyid-kazim-rashti-022-ar/) · [Cue review ledger](cue-readings.csv)

| Bahá’u’lláh locus | Reading | Tokens after cue | Seven-letter words | Eligible gap-two pairs | Joined-paragraph sensitivity |
| --- | --- | ---: | ---: | ---: | --- |
| BH05909 ¶4, tokens 21–22 | The seven-letter epithet **لذات حروف السبع** | 16 | 0 | 0 | Identical window |
| BH00002 ¶273, tokens 103–104 | The compound **بيست و هفت حرف**, “twenty-seven letters” | 16 | 0 | 0 | Identical window |

Neither window is truncated. Even allowing any gap or any single substitution supplies no eligible pair in either case. Removing the epithet from the BH denominator leaves no seven-letter cue. The prediction receives no positive transfer evidence, and the valid BH cue gives no opportunity to compare two seven-letter words. [BH05909 ¶4](https://portlandiator.github.io/PI_browser/?id=BH05909&paragraph=4&lang=original) · [BH00002 ¶273](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=273&lang=original) · [Full BH windows](bh-seven-windows.csv)

The two target nouns occur at tokens 15 and 17 in BB00002 ¶2189 after the cue at tokens 9–10. The following window has fourteen tokens before the paragraph ends, so both are in range despite the truncation. Removing this known example leaves **245** contextually counted cue locations in the six panels. Their following windows have **51** possible seven-letter pairs at any distance, including **13** with one intervening token, all thirteen in the Báb panel. They yield zero forward position-six hits, zero hits in either direction at position six, zero yāʾ/alif exchanges at any position, and zero single-letter substitutions even at any distance. The previous sixteen tokens supply three one-letter pairs from one cue-location, all in BB00003 ¶2095. Their gaps are 1, 3 and 4 token steps, and none is a yāʾ/alif exchange. The changing forms **المتجلل، المتجال، المتجلم** stand in a repeated litany before the seven-letter epithet. [Discovery text](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=2189&lang=original) · [BB00003 ¶2095](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=2095&lang=original) · [All cue-local hits](cue-hits.csv.gz)

## Control irrespective of numerical cues

| Panel | Seven-letter pairs at gap two | Forward ي → ا, position six | Either direction, position six | Either direction, any position | Any one substitution |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bahá’u’lláh | 12,322 | 0 | 0 | 0 | 66 |
| The Báb | 5,963 | 1 | 1 | 3 | 108 |
| ‘Abdu’l-Bahá | 5,495 | 0 | 0 | 0 | 99 |
| Shaykh Aḥmad | 14,568 | 0 | 0 | 1 | 183 |
| Siyyid Káẓim | 21,599 | 0 | 1 | 1 | 336 |
| Qur’án | 197 | 0 | 0 | 0 | 1 |
| **Total** | **60,144** | **1** | **2** | **5** | **793** |

The precise reverse-position analogue is **وجوديان / وجوديين** in SK125 ¶72, an adjective with nominative and oblique dual endings in variant wording. The Báb’s other two exchanges are **لااسبحك / لايسبحك** and **لاامجدك / لايمجدك** in BB00131 ¶14. They change the person of the verb at position three in this tokenization. Shaykh Aḥmad’s **استطيعه / يستطيعه** is another person shift, at position one. The Qur’án has a single one-letter hit at this length and spacing, **اولياءه / اولياؤه**, with case and hamza seating instead of a yāʾ/alif exchange. [SK125 ¶72](https://oceanoflights.org/sayyid-kazim-rashti-125-ar/) · [BB00131 ¶14](https://portlandiator.github.io/PI_browser/?id=BB00131&paragraph=14&lang=original) · [SA003 ¶183](https://oceanoflights.org/shaykh-ahmad-al-ahsai-books-003-ar/) · [Qur’án 8:34](https://quran.com/8/34) · [All paragraph hits](paragraph-hits.csv.gz)

A deterministic sample takes up to three pairs in each panel for each exchange class, with the rare yāʾ/alif exchanges all included. The 21 examples contain 13 pairs of distinct words, five inflections or changes of grammatical person or case, and three changes of a bound prefix. In the BH sample **والجلال / والجمال**, **الاذكار / الافكار** and **الايمان / الايقان** are distinct terms paired in prose. The inspected sample shows multiple grammatical and lexical sources for this character pattern. It does not estimate their proportions among all 793 hits. [Deterministic sample](control-sample.csv) · [Sample readings](sample-readings.csv)

### The two printed noun forms

| Panel | النيرين | النيران | Paired within 48 positions |
| --- | ---: | ---: | ---: |
| Bahá’u’lláh | 6 | 51 | 0 |
| The Báb | 11 | 31 | 1 |
| ‘Abdu’l-Bahá | 1 | 38 | 0 |
| Shaykh Aḥmad | 5 | 101 | 0 |
| Siyyid Káẓim | 2 | 55 | 0 |
| Qur’án | 0 | 0 | 0 |

These totals include the definite written forms and the specified ordinary attached conjunctions and prepositions. The occurrence ledger preserves each prefix. The only unordered proximity within 48 inclusive positions is the known, unprefixed forward pair. Allowing the count to run across paragraphs within a record adds zero. These are spelling counts, and **النيران** can also be the nominative dual of the adjective for “luminous,” as in **النوران النيران** in BB00153 ¶2. That reading is distinct from “fires” after **حرّ** in the motivating sentence. [All individual noun spellings](noun-occurrences.csv) · [Noun proximities](noun-proximity.csv) · [BB00153 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00153&paragraph=2&lang=original)

### The selected excerpt and the full paragraph

Within the chosen eleven-token excerpt from باب to النيران, N = 7 is the only length with even one available pair at gap two. It supplies the only one-letter substitution at any distance as well as at gap two, and its single change is **ي → ا** at the penultimate position. At other lengths there are available pairs at unrestricted distance for N = 2, 3, 4 and 6, all with more than one change. Lengths 1, 5, and 8 through 10 have no available pair, and the longest words are seven letters. This compares measured possibilities within the observed excerpt and supplies no independent recurrence. [Per-length excerpt control](sentence-controls.csv)

In the [full 24-token paragraph](full-paragraph.csv) there are 42 same-length pairs at any spacing. Six have one intervening token. The two nouns remain the only seven-letter pair and the only single substitution at any length or spacing.

## All stated lengths and both sides of the cue

| Stated length | Surface cues | Screened cues beyond known | Stated-length pairs before, hits / available | Stated-length pairs after, hits / available |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 74 | 70 | 20/330 | 22/371 |
| 4 | 57 | 55 | 1/371 | 2/333 |
| 5 | 25 | 22 | 0/90 | 1/116 |
| 6 | 12 | 8 | 0/9 | 0/30 |
| 7 | 250 | 245 | 3/40 | 0/51 |
| 8 | 60 | 49 | 0/3 | 0/40 |
| 9 | 24 | 15 | 0/0 | 0/0 |
| 10 | 73 | 27 | 0/0 | 0/0 |

The length matrix uses the same windows to compare the stated size with each of the other seven sizes, and records both eligible pairs and cues containing at least one match. Zero rows with no cues are omitted. Pooled over the 491 screened cues beyond the known passage, matches of the stated size are **24/843** before and **25/941** after. At the other sizes there are **189/5,863** before and **145/5,737** after. Requiring a full sixteen tokens on both sides leaves 337 cues and gives stated-size matches of **24/804** before and **20/775** after. These descriptive counts pool different lengths and reuse words and passages. The length-conditioned matrix retains the comparisons by cue length and candidate length. [Complete length matrix](length-matrix.csv.gz) · [All individual hits](cue-hits.csv.gz)

Short common words can account for several hits in one window. A statement about three letters in SA004 is followed by **ولا حول ولا قوة الا بالله**, which creates two **ولا / الا** matches. The three-letter **بلا / ولا** pair recurs in the same wording after parallel passages of Siyyid Káẓim. SK039 instead treats actual four-letter strings, with **اااا / اااب** in a discussion of permutations of letters. Exact normalized local repetition and matched one-sided contexts are flagged, along with manually recognized shared phrases such as the quotation about the three letters of wāw. The flags are conservative and leave some inherited formulas or spelling variants ungrouped. The data are descriptive and support no claim of a general association or statistical replication. [SA004](https://oceanoflights.org/shaykh-ahmad-al-ahsai-books-004-ar/) · [SK039](https://oceanoflights.org/sayyid-kazim-rashti-039-ar/) · [Cue repetition flags](cues.csv.gz) · [Manual reading notes](cue-readings.csv)

## Reproduction

Run from this directory with Python 3.12 in a complete checkout, using the pinned inventory, school DOCX directory and Arabic Qur’án JSON. The verifier checks cue spellings and boundary cases, reruns the census into a temporary directory, and compares all eleven outputs byte for byte. Gzip files have a fixed modification time.

```sh
python3.12 -B verify.py PI_COLLECTION SCHOOL_DOCX QURAN_JSON
```

[Scanner](lights_scan.py) · [Verifier](verify.py)
