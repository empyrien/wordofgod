# Protocol: reading the recipient’s name from the tablet

Written on 18 December 2026, after the development half had been studied and before the held-out half or any tablet with an empty Recipient field was opened. Work and wording by a language model (Claude Opus 5.5). No person has checked it.

## The question

2,541 tablets of Bahá’u’lláh in the pinned Partial Inventory have an empty Recipient field. Can a rule fixed in advance read the recipient’s name from the tablet’s own words? How often is it right where the catalogue knows the answer? What does it say where the catalogue is silent?

## Tablets

- **Attributed.** Tablets of Bahá’u’lláh (BH) whose Recipient field gives at least one name of the [name table](../recipient-names/names.json) through the parser `recipient` of [`common.py`](../recipient-names/common.py). Recipients described through a relation (“wife of …”) give nothing and are left out. There are 6,686: 3,350 with an even number (**development half**) and 3,336 with an odd number (**held-out half**).
- **Silent.** Tablets of Bahá’u’lláh whose Recipient field is empty: 2,541.
- 2,434 tablets have a Recipient field that the parser cannot read. They belong to neither group.
- The catalogue’s names for a tablet are the parser’s output in order, for example (علي, اكبر) for “Mulla Ali Akbar”. They can include titles that the table holds, such as سمندر or افنان.

## What I looked at

- All texts, recipients and results of the development half, as often as I liked.
- For the held-out half and the silent tablets, only their numbers: how many there are. No text, no recipient of the held-out half, and no count of any cue in either.
- The code reads a tablet’s text only after it has checked the tablet’s group ([`clues.py`](clues.py), `tablets`).

## The rule

[`clues.py`](clues.py), `predict`. In words:

> Find the first place in the tablet where a person is called by name: «يا», «ويا», «فيا» or Persian «اي», then up to two titles (جناب, اقا, ميرزا, ملا, حاجي, شيخ, سيد and a few more), then a name of the table that is not on a short list of names of God and common words. If the name is followed by «قبل» or «بعد» and a second name, read it as the code of the [name-code study](../name-code/README.md): «X قبل Y» is X-Y, «X بعد Y» is Y-X, and «نبيل» in the code is محمد. If a second name follows directly, join it («يا علي اكبر»). If this first call begins within the first 100 words of the tablet, predict its one or two names. Otherwise make no prediction.

Details:

- Words are normalised as in the earlier studies, and two-word names are joined as the table writes them («عبد الحسين» is عبدالحسين, «ابا القاسم» is ابوالقاسم).
- «يا ايها» and «يا ايتها» are not a call by name.
- «علي قبل نبيل» is the Báb and gives no prediction.
- **The list of names not read as a person.** Twelve names were called at least 8 times in the development half and named the catalogue’s recipient less than one time in four: اسد امهالله حبيب خديجه سلطان طوبي عزيز عسكر مالك محبوب مقصود ورقه. Most are names of God («يا محبوب», «يا مالك»), or words such as «ورقه» (leaf) and «طوبي» (blessed). Five names of God were added without counting: غني غفار غفور ستار جبار.
- **High confidence.** The prediction has two given names, from a code or from two names together.

### What was tried on the development half

| Variant | Coverage | Exact | Partial |
| --- | ---: | ---: | ---: |
| First call anywhere in the tablet | 36.8% | 68.7% | 88.3% |
| First call within 15 words | 17.7% | 79.9% | 96.1% |
| First call within 50 words | 21.2% | 79.1% | 95.8% |
| **First call within 100 words (chosen)** | **25.2%** | **78.6%** | **95.0%** |
| First call within 200 words | 28.8% | 75.4% | 93.7% |
| The most often called name | 36.8% | 67.3% | 87.1% |
| First call, only if that name is called twice or more | 9.3% | 65.5% | 92.0% |
| Later call, for tablets with no call in the first 100 words | 388 tablets | 47.4% | 73.7% |
| «جناب» and a name in the first 100 words, for the same tablets | 83 tablets | 25.3% | 42.2% |
| Any name in the first 30 words, for the same tablets | 874 tablets | 7.6% | 18.4% |

Early variants used a longer exclusion list made by hand; the figures above use the final list. Repetition lowered precision, so no repetition condition is in the rule. Joining a second name that follows directly gives 30 exact hits among 38 such first calls; the first name alone would give 4. Persian «اي» was right as often as «يا» (81 of 113 and 767 of 1,121 exact, anywhere in the tablet).

Two other cues of earlier studies were not used. Letters called one after another that spell a name are found in about ten tablets in the whole collection ([name-code](../name-code/README.md)), too few to matter. An opening word from the root of the recipient’s name ([recipient-names, second addendum](../recipient-names/protocol.md)) gives a root, not a name: حمد fits محمد, احمد, محمود and حميد.

### Development result ([`dev.json`](dev.json), [`dev.csv`](dev.csv))

| | Predictions | Coverage | Exact | Partial | Exact by shuffle | Partial by shuffle |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 844 of 3,350 | 25.2% | 78.6% | 95.0% | 2.6% | 9.2% |
| High confidence | 130 | 3.9% | 95.4% | 99.2% | 9.4% | 56.9% |

## Scoring

- **Exact:** the prediction equals the catalogue’s names, in order.
- **Partial:** the prediction shares at least one name with them.
- **Precision** is counted among the predictions, **coverage** as the share of all tablets of the group with a prediction.
- **Shuffle.** The catalogue’s names are dealt out again at random among the tablets with a prediction, 10,000 times, seed 20261218. This keeps the predictions and the mix of names, so a common name such as محمد or علي gets the credit it would get by chance. p = (1 + deals with at least as many hits) / 10,001. Done for exact and partial, for all predictions and for the high-confidence ones.

## Predictions for the held-out half

| | Coverage | Exact | Partial |
| --- | --- | --- | --- |
| All | 22–28% | 72–84% | at least 92% |
| High confidence | 3–5% | at least 88% | at least 97% |

Shuffled exact precision about 3%, p < .001 for exact and partial.

- **The rule works** if exact precision is at least 65% and p ≤ .001 for exact.
- **The rule fails** if exact precision is below 50%, or p > .01.
- Anything between is reported as weaker than in development.

## Misses

[`score.py`](score.py) draws 30 of the held-out predictions that are not exact, seed 20261218, into `misses-sample.csv`. I read each one in the text and give it the first class that fits, in this order:

1. **Parser.** The catalogue field was read wrongly by the parser.
2. **Not a person.** The called word is not a person here.
3. **Form of the name.** The same name in another form: رحيم for عبدالرحيم, قاسم for ابوالقاسم.
4. **More or fewer names.** The prediction is part of the catalogue’s names or the other way round, with nothing against it being the same person (a second name, a title, a family name).
5. **The recipient is called later.** Someone else is called first, and the catalogue’s person is called later in the tablet.
6. **A third party.** Someone else is called and the catalogue’s person is not called by name.
7. **Other or cannot tell.**

The classes are my reading and carry no p-value.

## Step 6: the silent tablets

Only after the held-out test, [`apply.py`](apply.py) applies the rule unchanged to the 2,541 silent tablets and writes `predictions.csv`: number, predicted name, cue, paragraph, word, a snippet of at most 12 original words, word count, language, the Manuscripts field as plain text (afnanlibrary.org viewer links kept) and the PI browser link.

**Prediction:** coverage lower than in the held-out half. The cataloguer may have left the field empty *because* the text names nobody, so the silent tablets are not a random sample. Their precision is not measured by this study.

## Step 7: same person, or only the same name?

A given name does not identify a person. [`companion.py`](companion.py) uses the idea of name-code’s [`companion.py`](../name-code/companion.py): the people greeted with «يا» in a tablet. It borrows that script’s function `greeted` without running the script, and removes the names of the exclusion list above.

- **Targets.** Held-out tablets with at least two greeted names.
- **Pool.** Every attributed tablet of both halves with at least two greeted names. Tablets with the same first 30 words as the target are the same text and are skipped.
- **Nearest.** The pool tablet sharing the most greeted names, at least two. Ties: the shorter greeting list, then the lower number.
- **Hit.** The nearest tablet has the same full Recipient string, after trimming spaces.
- **Shuffle.** The nearest tablets’ Recipient strings dealt out again among the targets, 10,000 times, seed 20261218.
- **Works** if at least 30 targets have a nearest tablet, p ≤ .01, hits are at least twice the shuffled mean, **and** at least one in four nearest tablets has the same Recipient. Below one in four a column with the nearest tablet would mislead more than help.
- **Development result** (targets and pool from the development half only, [`companion-dev.json`](companion-dev.json)): 173 targets with a nearest tablet, 16 hits (9.2%), shuffled 1.6%, p = .0001. By the criterion this does **not** work.
- **Prediction for the held-out half:** 5–15% hits. I expect it not to work.

If it works, `apply.py` adds the nearest tablet, its Recipient and the number of shared greeted names to `predictions.csv`. If not, the columns are left out. `apply.py` reads the decision from `companion-test.json`.

Reported beside it, without bearing on the decision: the same given names, and the same Recipient after removing “et al” and anything in brackets.

## Step 8: a sample for a later check in the manuscripts

[`sample.py`](sample.py) takes the silent tablets with a prediction and an afnanlibrary.org viewer link in the Manuscripts field, and draws 30 of them, seed 20261218 (all if fewer), into `manuscript-sample.csv`: number, predicted name, viewer URL, shelfmark. Its hash is added to [`frozen.sha256`](frozen.sha256). No page is opened. Another reader will copy the scribal headings later without seeing the predictions.

## Order of work

1. Freeze this protocol and the scripts in `frozen.sha256`.
2. `python3 score.py COLLECTION test` once, and `python3 companion.py COLLECTION test` once.
3. Read the 30 misses and classify them.
4. `python3 apply.py COLLECTION`, then `python3 sample.py COLLECTION`, and add the sample’s hash.

Later changes go in dated addenda below. Nothing above is rewritten.

## Addendum, 18 December 2026, after the held-out test

Nothing above was changed after the held-out half was opened. One note on the freeze itself: the protocol was first hashed with two rows of the development table taken from an earlier exclusion list. I corrected those two rows and the sentence on joined names, and hashed again, before any held-out text was read. The hashes in `frozen.sha256` are of the corrected version.

**What was run, once each:** `score.py COLLECTION test`, `companion.py COLLECTION test`, `apply.py COLLECTION`, `sample.py COLLECTION`.

- **Held-out half:** 847 predictions of 3,336 tablets (25.4%). Exact 79.2%, partial 95.2%. Shuffled 2.4% and 9.4%, p = .0001 for both, the smallest value 10,000 deals can give. High confidence: 139 (4.2%), exact 92.1%, partial 97.8%. All figures fall inside the predicted ranges. By the criterion the rule **works**.
- **Misses:** of the 30 drawn, 21 are “more or fewer names”, 3 “form of the name”, 2 “not a person”, 1 each “parser”, “recipient called later”, “third party” and “other” ([`misses.csv`](misses.csv)).
- **Companion test:** 172 targets with a nearest tablet, 14 with the same Recipient (8.1%), shuffled 1.3%, p = .0001. Below one in four, so by the criterion it **does not work**, and `predictions.csv` has no companion columns.
- **Silent tablets:** 2 of the 2,541 have no words in the typed text, so 2,539 were read. 127 have a prediction (5.0%), 22 of them high confidence.
- **Sample:** only 22 tablets with a prediction have an afnanlibrary.org link, so the sample is all 22. Its hash is the last line of `frozen.sha256`.

## Addendum, 18 December 2026: the manuscript check, written before any sampled page was opened

This addendum was written by a second model, Claude Fable 5.2, which designed the study and reviewed the first stage. It had seen the results above, `predictions.csv` and `manuscript-sample.csv`. It had opened one page of the Afnan Library’s viewer, INBA 41, page 50 of the file, to see that the viewer loads. That page is not in the sample.

**Places.** [`kit.py`](kit.py) takes the 22 silent tablets of `manuscript-sample.csv` and adds 12 controls: held-out tablets with a prediction, a known recipient and a viewer link, drawn with the same seed from the 224 there are. The 34 places are shuffled and numbered. A reader is given `manuscript-kit.json`: the place number, the link and the first 14 words of the typed text, with every word of the name table and the words قبل, بعد and نبیل hidden. The reader is not told the purpose, the prediction or which places are controls ([instructions](reader-instructions.md)).

**Readers.** One reader reads all 34 places. A second reads every place where the first reports a heading, without seeing the first reading. Both are language models.

**Scoring.** A place is *found* if the reader’s first words agree with the typed opening. A *heading* is what the scribe wrote above or directly before the text and that is not in the typed text. A heading is *named* if both readers have the same name of the name table in it, or the same name code. A named heading is a *hit* if it shares a given name with the prediction and a *miss* if it shares none. For a control the heading is also compared with the catalogue’s names.

**Predictions.**

1. Fewer than half of the 22 silent places have a named heading. An earlier study found three in eleven.
2. Of the named headings at silent places, at least half are hits. With fewer than four named headings the check is too small to judge and is reported as such.
3. Of the named headings at controls, at least four in five share a name with the catalogue.

**Known beforehand.** By the first model’s own scan, about four of the 22 predictions are not a person’s name («هدهد», «جمال»). They stay in the sample and count as misses if a heading names someone.

## Addendum, 18 December 2026, after the manuscript check

Written by Claude Opus 5.5 from the record and a brief by Claude Fable 5.2, after both readings and the scoring. Nothing above was changed.

**What was run.** `kit.py COLLECTION` once, before any sampled page was opened. It wrote `manuscript-kit.json` and `manuscript-key.json`, whose hashes are in `frozen.sha256`.

- **Reader 1** (Claude Opus 5.5) was given only `manuscript-kit.json` and the [instructions](reader-instructions.md). It read all 34 places in the Afnan Library’s viewer ([`reader-1.json`](reader-1.json)) and found 33. The place not found is a control: BH03301, INBA 23, checked on the page linked and three pages either side.
- **Reader 2** (Claude Opus 5.5) read 18 places ([`manuscript-kit-2.json`](manuscript-kit-2.json), [`reader-2.json`](reader-2.json)). Like reader 1 it was blind, and it did not see reader 1’s answers.
- [`check.py`](check.py) compared both readings with the key and wrote [`manuscript-results.csv`](manuscript-results.csv) and [`manuscript-results.json`](manuscript-results.json).

**Deviations from the addendum above.**

- The addendum said that reader 2 reads every place where reader 1 reports a heading. Reader 2 was given the 15 places where reader 1 wrote anything other than a plain “none” in the heading field. Three of these are not headings: a number at the end of the line before (BH00782), illegible traces in the margin (BH00870) and a number in the margin (BH03167). Both readers have no heading at these three.
- Three places without a heading were added, drawn with seed 20261218, so that reader 2’s list would not consist of headings only. They are BH00113, BH02721 and BH00100.
- For reader 2 the four links to inba_v065 were changed to inba_v065a. Reader 1 found that the address inba_v065 does not exist and that the volume is filed under inba_v065a with the same page numbers.

**How `check.py` came about.** It was written by the reviewing model, Claude Fable 5.2, after both readings were in, and after it had looked at reader 1’s headings beside the key. It applies the rule frozen above. These details were settled only when it was written:

- The blessing «علیه بهاء الله» (and «علیهم», «علیها») is removed before names are looked up.
- Remarks in brackets, and anything after a dash, in a reader’s answer are ignored.
- A joined pair such as «غلامعلی» is split into two names of the table.
- A run of single letters that both readers have, such as «ع ل» or «ع ب», is reported apart as a *name code*. It counts neither as named nor as a hit.

**Outcome.**

| | Places | Found | No heading | Heading without a name | Name code | Named | Hit | Miss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Silent | 22 | 22 | 18 | 1 | 0 | 3 | 1 | 2 |
| Control | 12 | 11 | 3 | 0 | 2 | 6 | 6 | 0 |

The four silent places with a heading:

- **BH10695**, INBA 41. Both readers: «و هذا ما نزل لجناب حسن آقا علیه بهآء الله» (and this is what was revealed for Ḥasan Áqá), clear. Predicted حسن. **Hit.**
- **BH10417**, INBA 41. Reader 1: «و هذا ما کتب لجناب سمیع ؟ علیه بهآء الله»; reader 2: «… سمیع ا؟ …» (and this is what was written for Samí‘ …). Both read the name as «سمیع» followed by a sign they could not read. Predicted اسمعیل from the typed text’s «یا اسمعیل». «سمیع» is not a name of the table, so by the rule this is a heading without a name, neither hit nor miss. Both readers also read the call in the manuscript as «یا سمیع», where the typed text has «یا اسمعیل». The reviewing model, which knew the prediction, looked at the page afterwards and could not settle whether the word in the heading is «سمیع» or «اسمعیل». A person should read it.
- **BH02977**, INBA 33. Reader 1: «زیارت نامهٔ جناب بصیر و جناب میرزا محمد علی و جناب اشرف علیهم بهآء الله» (prayer of visitation for Baṣír, Mírzá Muḥammad-‘Alí and Ashraf); reader 2 the same with the first name unread. Predicted هادی from «علیک یا هادی الأنام» (upon thee, O guide of mankind), which is not a person. **Miss.**
- **BH01510**, INBA 74. Reader 1: «سواد خط میرزا آقاجان که از حضرت اقدس ابهی به آقا محمد جواد مرقوم داشته اند»; reader 2: «… به ملّا محمّد جواد مرقوم گشته» (copy of the hand of Mírzá Áqá Ján, written from the presence of Bahá’u’lláh to Áqá or Mullá Muḥammad-Javád). Predicted جمال from «ای جمال جود», not a person. **Miss.**

**Against the three predictions.**

1. **Held.** 3 of the 22 silent places have a named heading, fewer than half. With the heading without a name, 4 of 22 have a heading.
2. **Too small to judge.** There are 3 named headings, fewer than the four required. Of the three, 1 is a hit and 2 are misses. By the rule fixed above this is reported as too small, not as a pass or a fail.
3. **Held.** 6 of the 6 named control headings share a name with the catalogue, and with the prediction. Two more controls have the name in letters: «ع ل» where the catalogue has ‘Alí, «ع ب» where it has ‘Abdu’lláh. Three found controls have no heading.

As announced beforehand, «جمال» counts as a miss. The other miss, «هادی», had not been flagged.
