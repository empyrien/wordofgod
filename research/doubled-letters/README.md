# Is a doubled letter counted once or twice?

**Reproduction note.** [Freeze the earlier source index](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/doubled-letters/replay.md) when rerunning the two searches. Otherwise the evidence links in newer files change which examples are treated as new. For the unresolved name calculation see [the later title comparison](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/aminah/README.md). The historical scores below are retained.

Before a number is computed for a word, a reader has to decide how to count a letter that is written once and pronounced twice. The mark for this is the shadda, as in محمّد, Muḥammad, or حقّ, truth. [Frontier 7](../frontiers.md) asks that the choice be fixed before any decoding rule is tried. The Báb names it himself twice. In the *Persian Bayán* VI.7 he gives للّه as 95, which [needs a third lām](../persian-bayan-vi-7.md). In BB00043 ¶4 he gives the number of «لله» “if the doubled Lám is not counted” as 65. This study asks which count the two authors use when they do not say.

**Result: the doubled letter counts once, as written. This holds at 25 of the 26 places where a stated number decides it. The planned test could not be run, because new stated numbers are rare.**

- **Not testable.** The search covered every text of both authors, around «عدد», «حساب», «اسم» and, in a second stage, «عدّة». Two blind readers read each vote, and they found only three stated numbers in new places. All three are Bahá’u’lláh’s, and all three count the doubled letter once: بهّاج 11, حبّ 10 and وهّاب 14. Five were needed for each author. None of the Báb’s votes in new places was read as stated by both readers.
- **Every number known to the project agrees, except one.** This includes the numbers collected by earlier studies and the stated votes of both stages. At 25 of 26 places the number fits the word with the doubled letter counted once. Examples are محمّد 92, عليّ 110, ربّ 202, حقّ 108, حيّ 18, ديّان 65, متكبّر 662, and the Báb’s «الله ربّ» 268. The one exception is للّه 95 of the *Persian Bayán*. That paragraph does not name the doubling. This is a description, since most of these places had been seen before.
- **The exception is a lost letter, not a doubled one.** This was noticed afterwards. 95 is the lām of “for” added to الله as written: 66, less the alif, plus 30. In writing, لله drops one of these letters, and the shadda marks the drop. Where a word’s own consonant is doubled, as in محمّد, حبّ or وهّاب, it is never counted twice.
- **The doubling is rarely discussed.** 222 places name a “doubled” or “repeated” letter. Two readers agree that 217 are not about counting. Most of these are Bahá’u’lláh’s Persian «مكرّر», “repeatedly”. He never discusses whether a doubled letter is counted. The Báb discusses it in BB00043 ¶4. Four of his other passages touch on it, and none of them sets a rule (see below).

For a test on a new passage, count the letters as written, with nothing added for a shadda. For «لله», state beforehand whether 65 or 95 is meant. Nothing here points to a hidden text.

## What was fixed in advance

The [protocol](protocol.md) was written before any search was run. Its hashes and those of [`doubled.py`](doubled.py) are in [`frozen.sha256`](frozen.sha256). A second stage was added to the protocol after stage 1 had been read, and it was frozen with [`stage2.py`](stage2.py) in [`frozen-stage2.sha256`](frozen-stage2.sha256) before it was run.

- **Sample.** Every paragraph of every original text in the pinned Partial Inventory collection. Paragraphs linked by earlier studies are kept apart as a “seen” sample, as in the [article rule](../article-rule/README.md).
- **Windows.** The ten words on each side of «عدد», «حساب» or «اسم», and in stage 2 also «عدّة».
- **Doubled words.** In stage 1, a word typed with a shadda. The shadda of the article before a sun letter does not count. In stage 2, a word counts if its stem carries a shadda in at least half of its occurrences in the whole collection (4,918 stems). This finds words that are typed without the mark in one place, as «الجواد» is in BB00090 ¶18. «الله» and «لله» are kept apart as a group of their own.
- **Votes.** A number in the window, in figures or words, equals the word counted once or counted twice, and the two values differ.
- **Readers.** Two blind model readers read each vote, two for stage 1 and two new ones for stage 2. They were not told the hypothesis or the two values. A vote counts as stated when both say so.
- **Test.** Among stated votes in new places, the share that counts once, against one half. A pass needs at least five stated votes for an author and p < .05.

## Stated numbers found by the search

| Place | Word | Number | Count | Sample | Readers |
| --- | --- | ---: | --- | --- | --- |
| [BH00983 ¶4](https://portlandiator.github.io/PI_browser/?id=BH00983&paragraph=4&lang=original) | بهّاج, “by the number of the name Bahháj, 11” | 11 | once (twice would be 16) | new | both stated |
| [BH01286 ¶7](https://portlandiator.github.io/PI_browser/?id=BH01286&paragraph=7&lang=original) | حبّ, “in accord with the number of ḥubb, 10” | 10 | once (12) | new | both stated |
| [BH01291 ¶9](https://portlandiator.github.io/PI_browser/?id=BH01291&paragraph=9&lang=original) | وهّاب, “by the number of Wahháb, 14”, also BH01944 ¶9 | 14 | once (19) | new | both stated |
| [BB00001 ¶809](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=809&lang=original) | حيّ, eighteen mosques “in the name of the Letters of the Living” | 18 | once (28) | new | one stated, one other |
| [BB00007 ¶852](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=852&lang=original) | محمّد, “the number of the name Muḥammad … ninety-two” | 92 | once (132) | seen | both stated |
| [BH00132 ¶26](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=26&lang=original) | بهّاج, eleven lines “by the number of Huw and the name Bahháj” | 11 | once (16) | seen | both stated |
| [BB00005 ¶1437](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1437&lang=original) | متكبّر, 662 | 662 | once (664) | seen | both stated |
| [BB00031 ¶52](https://portlandiator.github.io/PI_browser/?id=BB00031&paragraph=52&lang=original) | وهّاب, fourteen “is the secret of the name al-Wahháb” | 14 | once (19) | seen | both stated |
| [BB00067 ¶20](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=20&lang=original) | بهيّ, seventeen | 17 | once (27) | seen | one stated, one unclear |
| [BB00001 ¶1038](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1038&lang=original) | للّه, “ninety-five mithqáls of gold, the number of li-lláh” | 95 | twice (65 once) | الله group | both stated |
| [BH00109 ¶19](https://portlandiator.github.io/PI_browser/?id=BH00109&paragraph=19&lang=original) and 127 more | الله, the figure 66 written for the word in «اسم 66 الله» | 66 | once (96) | الله group | both stated |
| [BB00001 ¶920](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=920&lang=original) | الله, a phrase with the name to be recited 66 times | 66 | once (96) | الله group | one other, one unclear |

Six more votes were read as other by both readers of their stage: a count of 37 almonds, نوزده, “nineteen”, beside طيّ, “passing through”, and the camels and cattle of the alms beside كلّ, “every” ([`readings.csv`](readings.csv), [`stage2-readings.csv`](stage2-readings.csv)). In stage 2 the Báb’s “glorify the name of thy Lord seventy times” beside سبّح was also read as other, and so was بحدّ beside fourteen. The two stages found 11 and 18 votes, 7 of them new in stage 2 ([`votes.csv`](votes.csv), [`stage2-votes.csv`](stage2-votes.csv)). The windows hold numbers so often that chance alone gives one or two votes for each form ([`search.json`](search.json), [`stage2.json`](stage2.json)). A vote counts for something only when the text states the number.

## All numbers known to the project

[`census.py`](census.py) values each number that earlier studies collected for a word with a doubled consonant, both ways. The shadda is put on the consonant that is doubled in the standard vocalization, not taken from the typing. The sources are the [counted words](../counted-words/README.md), the [instructions to count letters](../letter-instructions/README.md), the [article rule](../article-rule/README.md) and the [number riddles](../number-riddles/README.md). Two places were noticed afterwards, in BB00090 ¶18 while reading one of the named places. There, “the number of the letters of al-wajh”, 14, is “the number of the names of God al-Jawwád and al-Wahháb”. Both count the doubled letter once. Twice would give 20 and 19.

| Place | Expression | Counted once | Counted twice | Fits |
| --- | --- | --- | --- | --- |
| BB00005 ¶1436 | حقّ = 108 | 108 | 208 | once |
| BB00005 ¶1437, ¶1421 | متكبّر = 662, with the article 693 | 662, 693 | 664, 695 | once |
| BB00012 ¶92 | عليّ = 110 | 110 | 120 | once |
| BB00067 ¶16 | ربّ = 202 | 202 | 204 | once |
| BB00067 ¶19, BB00007 ¶852 | محمّد = 92 | 92 | 132 | once |
| BB00001 ¶1277 | 19 × اللّهمّ − 2001 = 13, and 2032 − 19 × اللّهمّ = حيّ | 13; 18 = 18 | 1343; −1312 ≠ 28 | once |
| BB00047 ¶44 | the digits of 33164 = بهيّ | 17 | 27 | once |
| BB00289 ¶7 | بسور = الله + ربّ | 268 = 268 | 268 ≠ 300 | once |
| BB00079 ¶17 | عليّ محمّد = ربّ | 202 = 202 | 252 ≠ 204 | once |
| BB00043 ¶4 | ديّان = لله “if the doubled Lám is not counted” | 65 | 75 | once, and named |
| BB00003 ¶5173 | شيخ عليّ = عظيم | 1020 | 1030 | once |
| BB00090 ¶18 | جوّاد, وهّاب = وجه | 14 | 20, 19 | once (noticed afterwards) |
| BH01285 ¶5, BH06472 ¶15 | محمّد = نبيل | 92 | 132 | once |
| BB00001 ¶1038 | للّه = 95 | 65 | 95 | twice |
| BB00032 ¶45 | محمّد رسول الله = 328 | 454 | 524 | neither |
| BB00014 ¶93 | آمنة = الله أكبر − 14 | 96 ≠ 275 | 96 ≠ 305 | neither |

The two that fit neither way were already known not to agree. Counting each place and expression once across the census and the search, 25 fit the single count and one the double ([`result.json`](result.json), [`census.csv`](census.csv)). No significance is claimed for this, because most of these places had been seen before the question was asked.

## Places that name a doubled letter

The search for «تشديد», «مشدّد», «شدّة» after a letter name, and «مضاعف» or «مكرّر» near one, found 222 places: 212 of Bahá’u’lláh and 10 of the Báb ([`named.csv`](named.csv)). Both readers class 217 as not about counting. They are “repeatedly”, “severity”, a verb ending, or a doubled reward. The other five are all the Báb’s:

- [BB00043 ¶4](https://portlandiator.github.io/PI_browser/?id=BB00043&paragraph=4&lang=original): لله is counted “if the doubled Lám is not counted”, which gives 65, Dayyán. Both readers: once.
- [BB00045 ¶23](https://portlandiator.github.io/PI_browser/?id=BB00045&paragraph=23&lang=original): the names of the letters that open the suras are counted “dropping the repeated ones”. This is about letters repeated from one sura to the next, not about the shadda.
- [BB00032 ¶27](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=27&lang=original) and [¶29](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=29&lang=original): in الله the alif, the lām, the “repeated lām” and the hā’ each stand for something. These are the four letters as written, so the second lām is not a third one. The passage gives meanings and no number.
- [BB00090 ¶19](https://portlandiator.github.io/PI_browser/?id=BB00090&paragraph=19&lang=original): “its letters are the alif and the repeated yā’”. The word meant is not clear from the passage, and the readers differ. It is left unresolved.

## Limits

- The test was planned for at least five new stated numbers for an author. The Báb has none that both readers accept and Bahá’u’lláh has three, so the planned test gives no verdict. The search also missed the two numbers of BB00090 ¶18, which stand in a paragraph whose number is in the paragraph before. So the anchors do not find every stated number.
- The readers are language models. Their agreement on the search votes was 9 of 11 in stage 1 and 6 of 7 in stage 2, and on the named places 222 of 222 for whether a place is about counting.
- The census uses the standard vocalization to decide which consonants are doubled. For the names here (محمّد, عليّ, ربّ, حقّ, حيّ, ديّان, قيّوم, وهّاب, جوّاد, بهّاج, متكبّر) this is not in doubt.
- Every text here is a typed one, and none of these figures was checked in a manuscript. In BB00067 ¶19 the typed text has 921 for Muḥammad, and the census takes 92 from a second typed text.
- The study shows how the authors count when they state a number. It cannot show that any number hides a word, and it recovers no text.

## Correction of 18 December 2026

Until this date both searches collected the “seen” places from whatever the repository held when they were run. A rerun after later studies, or after this study’s own files had been added, gave other counts and moved votes from the new sample to the seen one. The original lists have been recovered and saved in [`seen-places.csv`](../article-rule/seen-places.csv) of the article rule, and the scripts now read that file. Every number on this page and the kit the readers saw come out again exactly. No conclusion is affected. The [protocol’s addendum](protocol.md) has the details, and a slip it brought to light: eight places cited only by the article rule stood in the new sample of stage 1. No vote depends on them.

## Files

[`protocol.md`](protocol.md) · [`doubled.py`](doubled.py) and [`stage2.py`](stage2.py), the two searches · [`make_kit.py`](make_kit.py) and [`reader-instructions.md`](reader-instructions.md), the readers’ kit · [`reader-items.md`](reader-items.md), [`reader-key.json`](reader-key.json), [`stage2-items.md`](stage2-items.md) and [`stage2-key.json`](stage2-key.json), what the readers saw and the key · [`readings.csv`](readings.csv) and [`stage2-readings.csv`](stage2-readings.csv), every answer of the four readers · [`census.py`](census.py), [`census.csv`](census.csv) · [`score.py`](score.py), [`result.json`](result.json) · [`lexicon.json`](lexicon.json), the doubled stems of stage 2.

For a stable reproduction run `python3 -B replay.py COLLECTION`. See the [replay note](replay.md) for the fixed index, the earlier command sequence’s dependence on the changing repository, and the checks on the reader keys. COLLECTION is `PI_browser/data/collection` at the pinned commit.
