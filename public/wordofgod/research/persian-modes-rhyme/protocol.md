# Protocol: do Bahá’u’lláh’s Persian prayers and tablets end in letters of their own?

Written on 16 December 2026, before any paragraph ending of a Persian or mixed text was counted or read for this study.

## What I had seen before writing this

The [Arabic study](../baha-modes-rhyme/README.md) found that Bahá’u’lláh’s Arabic prayers end most often in ك (71% of prayers against 6% of tablets) and his Arabic tablets in ن (49% against 16%), with م second in both from epithets such as «الحكيم». Its limits named Persian as untested and guessed that address to God in Persian ends in «ـت» or «ـى» rather than «ـك». I have not printed or counted any ending of a Persian or mixed text, and I have not opened the stream files of the acrostic studies for this purpose.

From general knowledge of the language: Persian sentences end in a verb, which gives many endings in د (شد، نمايد، باشد، اند) and in ت (است). A prayer addressed to God in Persian uses the second person: «توئي»، «هستي»، «فرمودي» end in ي, and a possessive «ـت» (رحمتت) in ت. Many of his Persian prayers are said to close on Arabic formulas, which would give ك or م. I do not know which of these wins.

## Question

Does the kind of a text, judged from its opening, also carry a usual last letter in Bahá’u’lláh’s Persian? A reader of last letters in a Persian passage needs this baseline before any run of them is read as a message.

## Texts

- The pinned Partial Inventory collection, read with the [inventory reader](../partial-inventory/inventory.py). Words are normalized with the project’s `normalize` (which folds ی to ي, ک to ك, ۀ to ه), then ة to ه and ى to ي.
- **Sample A:** IDs beginning BH, catalogue language `Per`, not marked as an extract.
- **Sample B:** IDs beginning BH, catalogue language `mixed`, not marked as an extract.
- **Description only:** IDs beginning BB with language `Per` or `mixed` (53 texts listed, too few to test).
- Duplicates: within an author, a text whose first ten body words equal those of a text with a lower ID is left out.

## Kind of text, from the opening only

1. **Heading.** As in the Arabic study (with its addendum): up to two leading paragraphs of eight words or fewer whose first word is a heading word are dropped. The heading words are those of the Arabic study plus بنام and the Persian «هوالله» spellings already listed.
2. The first remaining paragraph is the **opening**. Its first words decide the kind:
   - **Prayer (P)** if it begins with any Arabic prayer opening of the Arabic study, or with الها; خداوندا; پروردگارا; الهي الهي; اي خدا; اي خداي; اي خداوند; اي پروردگار; اي رب; اي معبود; اي الهي; يا الهي; or قل/بگو followed by any of these.
   - **Praise (H)** if it begins with الحمد لله or حمد و ثنا / حمد مقدس / ستايش.
   - If it begins with a heading word, the first prayer or praise opening within its first 15 words decides P or H; if none, V.
   - **Tablet (V)**: every other opening.
3. The classification is made by script and written to a file before any ending is computed. A structure check that prints openings and no endings may lead to repairs of the classification only, recorded in an addendum below, as in the Arabic study.

## Measure

As in the Arabic study: the last letter of the last word of each paragraph after the heading; paragraphs of one word or of fewer than 15 letters are dropped. Modal letter (ties count for every tied letter), with at least 3 retained paragraphs; R, the share of adjacent paragraph pairs whose last letters agree, with at least 4.

## Planned tests

In each of samples A and B. Null: P and V labels permuted among P and V texts within strata of retained paragraph count (3, 4–5, 6–9, 10+), 20,000 permutations, seed 20261216. One-sided p = (count at least as extreme + 1) / 20,001. Six tests in all; each judged at **α = .05 / 6 = .0083**.

1. **Prayers end in ك** (carried over from the Arabic): share of P with ك among modal letters − share of V. Hit if larger than chance.
2. **Prayers end in ي** (Persian second person): share of P with ي among modal letters − share of V. Hit if larger than chance.
3. **Tablets end in د** (Persian verb): share of V with د among modal letters − share of P. Hit if larger than chance.

R by kind is described, not tested, since the Arabic test of it missed.

## Description, not tested

For each sample and kind, and for the Báb’s Persian and mixed texts: count of texts, distribution of modal letters, mean R, words per paragraph. After the tests, the most common last words of each kind, reported as noticed afterwards.

## What would count for and against

- Test 1 hitting in A would mean the Arabic baseline for prayers carries over into his Persian, through Arabic closing formulas or the Arabic pronoun.
- Test 2 hitting with test 1 missing would mean his Persian prayers need their own baseline, in ي.
- Test 3 hitting would mean his Persian tablets end on the verb, so a run of د in a Persian tablet is grammar and not a message.
- All three missing in A would mean kind does not predict the last letter in his Persian, and a reader of last letters there has no baseline by kind.
- Sample B is a replication on texts of both languages; a hit in A and a miss in B is reported as such.

## Addendum, written after the first structure check and before any ending was printed or counted

`measure.py --structure` (which computes no endings) gave, by sample and kind, A: 9 P, 41 H, 806 V; B: 43 P, 474 H, 3,666 V; C (the Báb): 3 P, 9 H, 41 V. I printed the first two words of the openings of each kind. No paragraph’s last word was printed.

1. **Persian prayers are rare.** Only 9 of 856 Persian texts open as prayers, and only 2 of them have three or more paragraphs. Tests 1 and 2 in sample A therefore have almost no power, and a miss there is no evidence against the prediction. Sample B, 43 prayers, carries the prayer tests. The tests themselves are unchanged.
2. **Repair: praise.** Many openings begin with «حمد» followed by an epithet, such as «حمد مالك», «حمد مقصود», «حمد محبوب», «حمد خدا», «حمد حضرت», or with «جوهر حمد» or «لله الحمد». These are praise and are now H. Rule: H if the first word is حمد, or the opening begins with جوهر حمد or لله الحمد.
3. **Repair: headings inside the opening.** «بنام خداوند …» opens 47 texts of sample B that stayed V because the heading was longer than eight words or ran into the text. بنام, بسمه, باسمه and هوالله are added to the words after which the first 15 words are searched for a prayer or praise opening, as هو and بسم already were.

The tests, the measure, the null and α are unchanged. [`frozen.sha256`](frozen.sha256) holds the hash of the protocol without this addendum.
