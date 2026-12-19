# Reading the recipient’s name from the tablet

Bahá’u’lláh usually calls the person he writes to by name: «یا علی», «ان یا حسین», Persian «ای رضا», or in the open code «یا محمّد قبل علی» (Muḥammad before ‘Alí, that is Muḥammad-‘Alí). The catalogue of the Partial Inventory gives a recipient for most of his tablets and leaves the field empty for 2,541. This study asks whether one rule, fixed before the test, reads the recipient’s name from the tablet’s own words, how often it agrees with the catalogue where the catalogue knows the answer, and what it says where the catalogue is silent.

**Result: on the held-out half the rule names the catalogue’s recipient exactly 79% of the time and shares a name 95% of the time. It makes a prediction for one tablet in four. Among the silent tablets it makes a prediction for only one in twenty. In the manuscripts a scribe’s heading names someone before 3 of the 22 silent tablets checked, and 1 of the 3 agrees with the prediction: too few to judge.**

- **Held-out test.** 847 predictions for 3,336 tablets (25.4%). 671 are exact (79.2%) and 806 share a name (95.2%). Dealt out at random among the same tablets, the catalogue’s names match 2.4% and 9.4% of the time (p = .0001, the lowest that 10,000 deals can give). Every figure fell inside the range written down before the test.
- **High confidence.** When the call gives two names, as in «یا علی قبل حیدر», 128 of 139 are exact (92.1%).
- **Most misses are the same person.** Of 30 misses that I read, 21 give one name of the catalogue’s two (رضا for Muḥammad-Riḍá) or a title (سمندر for Kázim Samandar). Three are short forms (حمید for ‘Abdu’l-Ḥamíd). Only a few call someone else.
- **Silent tablets.** 127 of 2,539 get a prediction (5.0%), against 25.4% in the held-out half. Only 8% of them call anyone by name at all, against 36%. This is the selection one would expect: the field is often empty because the text names nobody. How often these 127 are right is not measured.
- **Same person or only the same name? Not settled.** The attributed tablet that greets the most of the same people has the same Recipient in 8.1% of cases, against 1.3% by chance. That is real but too weak to use, so no such column was added.
- **Manuscript check.** 22 of the 127 have a photographed copy at afnanlibrary.org ([`manuscript-sample.csv`](manuscript-sample.csv)). A blind model reader found all 22, and a second read again every place with a heading. 18 have no heading. Three have a heading that names someone: one agrees with the prediction (Ḥasan) and two do not. One more heading reads «سمیع», which is not in the name table, where «اسمعیل» was predicted. Three named headings are too few to judge, as fixed beforehand. At the 12 controls, all 6 named headings agree with the catalogue.

The first stage, from the rule to the manuscript sample, was done and written by a language model, Claude Opus 5.5. The study was designed and the first stage reviewed by Claude Fable 5.2, which also wrote the rules of the manuscript check and the script that scores it. The two manuscript readers were Claude Opus 5.5. No person has checked any of it.

## What was fixed in advance

The [protocol](protocol.md) was written and hashed ([`frozen.sha256`](frozen.sha256)) after the development half (even numbers) had been studied, and before any text of the held-out half (odd numbers) or of a silent tablet was read.

**The rule** ([`clues.py`](clues.py), `predict`). Take the first place in the tablet where a person is called by name: «یا» or «ای», up to two titles such as جناب or آقا, then a name of the [name table](../recipient-names/names.json). Seventeen names are not read as a person, mostly names of God such as «یا محبوب» and «یا مالک». «X قبل Y» is X-Y, «X بعد Y» is Y-X, and «نبیل» in such a code is محمد, as in the [name-code study](../name-code/README.md). A second name that follows directly is joined: «یا علی اکبر». If this first call begins within the first 100 words, predict its names. Otherwise predict nothing.

**Scoring.** A prediction is *exact* if it equals the names that the [catalogue parser](../recipient-names/common.py) reads from the Recipient field, in order. It is *partial* if it shares one. The comparison deals the catalogue’s names out again among the tablets with a prediction, 10,000 times with a fixed seed. This gives common names such as محمد and علی the credit they would get by chance.

**What development showed.** Position matters. The first call in the first 15 words was exact 80% of the time, and the first call anywhere 69%. Repetition did not help. A name called twice was no more often right than one called once. Other cues were much weaker on the tablets with no early call. A later call was exact 47% of the time, «جناب» with a name 25%, and any name near the start 8%. Letters called one after another that spell a name are too rare to matter here. A root shared with the name gives a root and not a name.

## The held-out test

| | Predictions | Coverage | Exact | Partial | Exact by chance | Partial by chance |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 844 of 3,350 | 25.2% | 78.6% | 95.0% | 2.6% | 9.2% |
| **Held-out** | **847 of 3,336** | **25.4%** | **79.2%** | **95.2%** | **2.4%** | **9.4%** |
| Held-out, high confidence | 139 | 4.2% | 92.1% | 97.8% | 7.1% | 58.3% |

The protocol said the rule works if exact precision is at least 65% with p ≤ .001. It is 79.2% with p = .0001.

By cue ([`test.json`](test.json)): one name 543 of 708 exact (76.7%), a code with قبل or بعد 109 of 116 (94.0%), two names together 19 of 23. By language: Arabic 84.1% exact, Persian 84.3%, mixed 73.5%.

Examples of exact hits:

| Tablet | Catalogue | Words of the tablet |
| --- | --- | --- |
| [BH02983](https://portlandiator.github.io/PI_browser/?id=BH02983&paragraph=2&lang=original) | Haji Muhammad Ali | یا محمّد قبل علی قد حضر العبد الحاضر بکتابک |
| [BH02615](https://portlandiator.github.io/PI_browser/?id=BH02615&paragraph=2&lang=original) | Ali Naqi | یا علی قبل نقی علیک بهائی |
| [BH02345](https://portlandiator.github.io/PI_browser/?id=BH02345&paragraph=2&lang=original) | Habibullah | ای حبیب‌اللّه فارغ شو از کلّ ما‌سویه (O Ḥabíbu’lláh, be free of all but Him) |

### The misses

I read 30 misses drawn at random (seed 20261218) and gave each the first class that fits, in the order fixed in the protocol ([`misses.csv`](misses.csv)). 22 of the 30 share a name with the catalogue.

| Class | Misses | Example |
| --- | ---: | --- |
| More or fewer names of the same person | 21 | «یا رضا» for Muḥammad-Riḍá; «یا سمندر» for Kázim Samandar |
| Another form of the name | 3 | «یا حمید» for ‘Abdu’l-Ḥamíd; «یا فرج» for Faraju’lláh |
| Not a person | 2 | «یا جمال القدم», O Ancient Beauty; «ای مؤمن مهاجر», O believing emigrant |
| Parser | 1 | “Hakim Nasir”: the parser takes Ḥakím, physician, for a name |
| The recipient is called later | 1 | Mihdí at word 99, then «یا افنان» |
| A third party | 1 | «ان یا مهدی» in a tablet catalogued to Muḥammad Khán |
| Other | 1 | «یا اسمی جمال»: the rule does not skip «اسمی» (My Name) and reads the next call |

So the exact figure undercounts. Most misses look like the right person under another or a shorter name. The classes are my reading and carry no p-value.

## The silent tablets

[`predictions.csv`](predictions.csv) lists the 127 silent tablets with a prediction. It gives the predicted name, the cue, the paragraph and word, at most 12 words of the original, the word count, the language, the manuscripts as plain text (with any afnanlibrary.org link) and the link to the PI browser. 22 are high confidence.

| | Tablets | Prediction | Coverage | High confidence |
| --- | ---: | ---: | ---: | ---: |
| Held-out half | 3,336 | 847 | 25.4% | 4.2% |
| Silent tablets | 2,539 | 127 | 5.0% | 0.9% |

Two of the 2,541 silent tablets have no typed text. The protocol predicted lower coverage, but not this low.

**The selection problem.** The cataloguer may have left the field empty *because* the text names nobody. The figures fit this. Only 8.2% of the silent tablets call anyone by name with «یا» or «ای», against 36.4% in the held-out half. Silent tablets are also shorter (median 140 words against 175) and more often in Persian (402 against 152). The tablets that remain are the hard ones, and the rule’s precision on them may be lower than 79%. Nothing in this study measures it.

## Same person or only the same name?

A given name does not identify a person, and there were many men called ‘Alí. [`companion.py`](companion.py) borrows `greeted` from name-code’s [`companion.py`](../name-code/companion.py) and lists the people greeted with «یا» in each tablet, without the names of God. For each held-out tablet it then finds the attributed tablet that shares the most greeted names, at least two. Ties go to the shorter list, then to the lower number.

| | Tablets with a neighbour | Same Recipient | By chance | p |
| --- | ---: | ---: | ---: | ---: |
| Development (pool: development half) | 173 | 16 (9.2%) | 1.6% | .0001 |
| Held-out (pool: both halves) | 172 | 14 (8.1%) | 1.3% | .0001 |

The protocol required at least one hit in four before the method would be used. It falls well short, so `predictions.csv` has no columns for the nearest tablet. Twice as many neighbours (39 of 172) share the same given names. The hits all come from neighbours with two or three shared names. With four or more none of 54 was the same Recipient, probably because such long greeting lists come from letters to whole groups. The exact string is a strict test: “Jamal Burujirdi” and “Jamal Burujirdi et al” count as different. Without “et al” and brackets the hits rise only from 14 to 16.

## The manuscript check

The rules and three predictions were added to the [protocol](protocol.md) before any sampled page was opened. [`kit.py`](kit.py) added 12 controls to the 22 silent tablets: held-out tablets with a prediction, a known recipient and a viewer link, drawn with the fixed seed from 224. The 34 places were shuffled. A reader got only the link and the first 14 words of the typed text, with every name hidden ([`manuscript-kit.json`](manuscript-kit.json), [instructions](reader-instructions.md)). It was not told the purpose, the predictions or which places are controls.

- **Reader 1** read all 34 places in the Afnan Library’s viewer ([`reader-1.json`](reader-1.json)). It found 33. The one not found is a control, BH03301 in INBA 23.
- **Reader 2** read 18 places without seeing reader 1’s answers ([`manuscript-kit-2.json`](manuscript-kit-2.json), [`reader-2.json`](reader-2.json)). These are the 15 where reader 1 wrote anything but a plain “none”, and 3 without a heading drawn with the seed, so that the list was not all headings.
- **Scoring.** A heading is *named* if both readers have the same name of the name table in it. A named heading is a *hit* if it shares a name with the prediction, and a *miss* if not. [`check.py`](check.py) writes [`manuscript-results.csv`](manuscript-results.csv) and [`manuscript-results.json`](manuscript-results.json). It was written after the readings were in; the details settled then are listed in the last addendum of the protocol.

| | Places | Found | No heading | Named | Hit | Miss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Silent | 22 | 22 | 18 | 3 | 1 | 2 |
| Control | 12 | 11 | 3 | 6 | 6 | 0 |

One silent heading has a name that is not in the table, and two control headings give the name only as letters. They are counted neither as named nor as a hit.

The four silent tablets with a heading:

- **BH10695**, INBA 41. Both readers: «و هذا ما نزل لجناب حسن آقا علیه بهآء الله», “and this is what was revealed for Ḥasan Áqá”. Predicted حسن. A hit.
- **BH10417**, INBA 41. Both readers: «و هذا ما کتب لجناب سمیع … علیه بهآء الله», “and this is what was written for Samí‘ …”, with a sign after the name that neither could read. Predicted اسمعیل, from the typed text’s «یا اسمعیل». «سمیع» is not in the name table, so the heading has no name by the rule. It is neither a hit nor a miss. The reviewing model, which knew the prediction, looked at the page afterwards and could not settle whether the word is «سمیع» or «اسمعیل». A person should read it.
- **BH02977**, INBA 33. Reader 1: «زیارت نامهٔ جناب بصیر و جناب میرزا محمد علی و جناب اشرف علیهم بهآء الله», “prayer of visitation for Baṣír, Mírzá Muḥammad-‘Alí and Ashraf”. Reader 2 has the same but could not read the first name. Predicted هادی, from «علیک یا هادی الأنام», “upon thee, O guide of mankind”, which is not a person. A miss.
- **BH01510**, INBA 74. Reader 1: «سواد خط میرزا آقاجان که از حضرت اقدس ابهی به آقا محمد جواد مرقوم داشته اند». Reader 2: «… به ملّا محمّد جواد مرقوم گشته». That is a copy of the hand of Mírzá Áqá Ján, written from the presence of Bahá’u’lláh to Áqá or Mullá Muḥammad-Javád. Predicted جمال, from «ای جمال جود», not a person. A miss.

Against the predictions:

1. **Fewer than half of the silent places have a named heading.** Held: 3 of 22.
2. **At least half of the named silent headings are hits.** Too small to judge: 3 named headings, where four were needed. 1 is a hit and 2 are misses.
3. **At least four in five named control headings share a name with the catalogue.** Held: 6 of 6. Two more controls have the name in letters, «ع ل» where the catalogue has ‘Alí and «ع ب» where it has ‘Abdu’lláh. Three controls that were found have no heading.

**For whoever maintains the catalogue links** (from the readers’ notes):

- The viewer address inba_v065 does not exist. The volume is served as inba_v065a, with the same page numbers. This affects BH00113, BH02247, BH10248 and BH07695.
- In INBA 34 each scan holds two leaves. The text of BH06772 is on scan 163, leaf 319. The link’s page=321 does not exist, since the volume has 174 scans.
- Two control texts begin on the scan after the one linked: BH06837 (INBA 15, page=94, leaf 185) and BH05217 (INBA 23, page=26, leaf 14).
- BH03301 (INBA 23:215) was not found on page=123 to page=129. Those scans carry leaves 231 to 243.

## What was noticed afterwards

None of this was fixed in advance, and none of it carries a p-value.

- **Some predictions among the silent tablets are plainly not a person.** A scan of the conspicuous names in `predictions.csv` found «یا جمال القدم» twice, «یا جمال اللّه», «ای جمال جود», «ای هدهد سلیمان عشق» (O hoopoe of the Solomon of love, in a poem), «یا غلام اللّه», «یا ناظر یا دوست» and two «ای بدیع» in Persian verse or prose. That is about nine of 127, against two of 30 misses in the held-out half. It is one sign of the selection described above. These rows are left in the file as the frozen rule wrote them.
- **Headings in the text.** BH03791 opens with «نزل لشیخ عبدالحسین» (revealed for Shaykh ‘Abdu’l-Ḥusayn). A rule reading such headings might add correct names, but it has not been tested.
- **«یا اسمی X».** Bahá’u’lláh calls some people “My Name”, as in «یا اسمی جمال». The rule skips titles but not «اسمی». Adding it would be a change for a new test.
- Four of the 22 tablets in the manuscript sample are among these: BH00113 (the «ای هدهد» poem), BH00782 («یا جمال القدم»), BH01510 («ای جمال جود») and BH06772 («یا جمال اللّه»). They are left in the sample as it was drawn.

After the manuscript check:

- **Headings follow the catalogue.** A scribal note that names the person stands before 8 of the 11 controls that were found, and before 4 of the 22 silent tablets. This fits the idea that the catalogue’s Recipient field often follows the manuscript’s heading and is empty where the manuscript has none. It was not tested.
- **Both misses are predictions that are plainly not a person.** The first stage had flagged «جمال» and «هدهد» beforehand, but not «هادی».
- **BH02977.** The catalogue’s Title for it is “Ziyarat-Namih for the (later) martyrs of Zanjan”, which agrees with a heading that names three people. The readers did not see that title. The typed text also names the three, in brackets after «لأحبّائه»: «(جناب اشرف و بصیر و میرزا محمّد علی)». Reader 1 notes that the manuscript’s text has no such brackets. The rule reads only calls, so it did not take these names. For BH01510 the catalogue has no recipient and no title.
- **BH10417.** Both readers read the call in the manuscript as «یا سمیع», where the typed text has «یا اسمعیل». So the heading and the call agree in the manuscript as the readers read it. The typed text of BH10417 also ends with «و هذا ما نزل لجناب حسن آقا علیه بهآء اللّه», which is the heading of BH10695, the next text in INBA 41.
- **A heading typed at the end of the text before is rare.** After the last point, the reviewing model counted the typed texts of Bahá’u’lláh whose last 14 words hold a note of this kind («هذا ما نزل», «نزل لجناب», «جناب … علیه بهاء»). 33 of 11,659 do. The pattern was loose and the 33 were not read. So this is not a route to many recipients.

## Limits

- The catalogue is the only answer key, and the cataloguer may have read many names from the same calls. Agreement shows that the rule reads what the cataloguer read. It does not show that both are right.
- “Exact” depends on the parser and the name table. Titles such as Samandar or Afnán, and professions such as Ḥakím, count as names.
- The 17 names that are not read as a person were chosen on the development half.
- The silent tablets are not a random sample, so the held-out precision does not carry over to them.
- Only typed texts were read. Paragraph breaks and spelling are the editors’.
- The misses were classified and the silent predictions scanned by the same model that wrote the rule.
- The manuscripts were read by two language models. No person has read the pages.
- Three named headings are too few to say how often the rule is right on a silent tablet.
- The reviewing model wrote `check.py` after it had seen reader 1’s headings beside the key. The rule is the frozen one, but four details were settled then (see the protocol).
- The 22 silent tablets are every one with both a prediction and a viewer link. They are not a random draw of silent tablets, and they do not say how many of the silent tablets have a heading.

## What to check next

1. **BH10417.** A person reads the heading and the call in INBA 41 ([page=101](https://afnanlibrary.org/d/inba_v041/?page=101)): «سمیع» or «اسمعیل».
2. **A census of the headings.** 768 of the 2,541 silent tablets have a linked photographed copy at the Afnan Library (3,072 of the 9,120 with a recipient do). Copying the scribal note before each of the 768 would show how many name someone. The 22 read here were chosen because the rule made a prediction, so they do not give that share.
3. **The 105 other predictions** have no photographed copy linked and are untested.
4. **A second rule for a fresh test:** skip «اسمی», read headings such as «نزل ل…» and «لجناب …», and add جمال القدم and غلام اللّه to the names not read as a person. The silent tablets cannot be used to develop it.
5. **People, not names.** Greeting lists alone do not identify a person. Places, relatives and the people a tablet sends greetings to, together with dates, might.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 score.py COLLECTION dev
python3 companion.py COLLECTION dev
python3 score.py COLLECTION test
python3 companion.py COLLECTION test
python3 apply.py COLLECTION
python3 sample.py COLLECTION
python3 kit.py COLLECTION
python3 check.py
```

`score.py` writes [`dev.json`](dev.json), [`dev.csv`](dev.csv), [`test.json`](test.json), [`test.csv`](test.csv) and `misses-sample.csv`. [`misses.csv`](misses.csv) adds my classes to that sample. `companion.py` writes [`companion-dev.json`](companion-dev.json), [`companion-test.json`](companion-test.json) and the matching CSV files. `apply.py` writes [`predictions.csv`](predictions.csv) and [`silent.json`](silent.json), and `sample.py` writes [`manuscript-sample.csv`](manuscript-sample.csv). `kit.py` writes [`manuscript-kit.json`](manuscript-kit.json) and [`manuscript-key.json`](manuscript-key.json). `check.py` reads the key and the two readings and writes [`manuscript-results.csv`](manuscript-results.csv) and [`manuscript-results.json`](manuscript-results.json). [`manuscript-kit-2.json`](manuscript-kit-2.json) was made from reader 1’s answers, as the last addendum of the protocol describes. Each run gives the same output. The hash of `protocol.md` in `frozen.sha256` is of the text before its addenda. Every other file listed there still matches its hash.
