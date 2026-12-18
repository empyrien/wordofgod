# Protocol: do the endings of the Five Modes carry over to the Book of Names?

Written on 16 December 2026, before any paragraph ending of BB00003 was counted or read for this study.

## What I had seen before writing this

The [five-modes-rhyme](../five-modes-rhyme/README.md) study measured BB00005, the Book of Five Modes. It found, as a pattern **noticed afterwards and not tested**, that each mode has its own usual last letter: the verses end most often in ن (12 of 12 days), the prayers in ك (11 of 12), the homilies in ه (10 of 12), the fourth mode in ه (9 of 12) and the Persian in د (9 of 12).

For BB00003, the Partial Inventory text of the Báb's Book of Names (*Kitáb-i-Asmá’*), I listed only the paragraphs of six words or fewer: their most common first two words, and the first 70 of them in full (¶¶1–358). These are markers of the form «[واحد ٢ باب ١٠ ارشد]», section markers «الاوّل فی الاوّل» … «الرّابع فی الرّابع», and headings «بسم الله الارفع الارفع». I did not print any longer paragraph, any opening of a section's text, or any paragraph's last word. I have not looked at which mode each of the four sections is written in. Earlier studies used BB00003 for letter recipes and stated numbers ([letter-recipes](../letter-recipes/README.md), [article-rule](../article-rule/README.md)); none measured endings.

## Question

Is the ending signature of the Five Modes a property of the Báb's modes in general, so that it can serve as a baseline for any reading of last letters? The Book of Names treats each divine name in four numbered sections. If its sections follow the order of the modes as in the Five Modes, verses, prayers and homilies, the signature predicts their usual last letters before they are seen.

## Text and segmentation

- Text: BB00003 as pinned in the Partial Inventory collection, split into paragraphs by the [inventory reader](../partial-inventory/inventory.py).
- A **name unit** begins at a paragraph that starts with «[واحد». It runs to the next such marker or the end of the text.
- Within a unit, a **section** begins at a short paragraph (six words or fewer) whose first word, normalized with the project's `normalize` and with the article and marks kept as normalized, is one of the ordinals الاول/الأول/الاوّل, الثاني/الثانى/الثانی, الثالث, الرابع (in any spelling the normalizer folds to these). The ordinal gives the section number 1–4.
- Not measured: unit markers, section markers, headings (a paragraph of six words or fewer that starts with «بسم» or «بسْم»), and any paragraph before the first section of its unit.
- A unit enters the tests only if its sections are numbered 1, 2, 3, 4 in this order, each once. Other units are listed and excluded.

## Measure

As in five-modes-rhyme: normalize, fold ة to ه and ى to ي, take the last letter of the last word. Paragraphs of one word or of fewer than 15 letters are dropped.

- **Modal letter** of a section: its most common last letter. A section needs at least 3 retained paragraphs to have one. Where letters tie for first place, the section matches a prediction if the predicted letter is among them.
- **R** of a section: the share of adjacent pairs of retained paragraphs whose last letters agree. A section needs at least 4 retained paragraphs (3 pairs).

## Planned tests

Null for all three: within each eligible unit, the four sections' lists of endings are permuted among the four positions, independently across units (100,000 shuffles, seed 20261216). One-sided p = (count of shuffles at least as extreme + 1) / (100,001). Each test is judged at **α = .0167** (Bonferroni over three).

1. **The signature in the predicted order.** Score M = the number of sections in positions 1, 2 and 3 whose modal letter is the predicted one: ن for 1, ك for 2, ه for 3. Hit if M is larger than chance gives. Position 4 has no prediction.
2. **Position carries a signature, whatever the order.** For each position, take the share of its eligible sections that have the most common modal letter at that position; S is the mean over the four positions. Hit if S is larger than chance gives. This test does not depend on which section holds which mode.
3. **The first section rhymes most.** Rank the four sections of each unit by R (1 = highest, ties averaged). Hit if the mean rank of section 1 is lower than chance gives.

Units missing a modal letter or an R in any of their four sections are left out of the test concerned and counted.

## Description, not tested

For each position: the distribution of modal letters, mean R, words per paragraph. A catalogue of units and sections. Which mode each section is written in will be judged from its opening words only after the tests have run, and reported as noticed afterwards.

## What would count against the signature as a baseline

If test 2 misses, the four sections of the Book of Names do not have position-specific endings, and the Five Modes pattern is not a general property of the Báb's sections. If test 2 hits and test 1 misses, the sections differ but not in the order or letters the Five Modes predict, and an ending baseline has to be taken from the same work. If both hit, the Five Modes table can serve as a baseline for Arabic passages of the Báb whose mode is known.

## Addendum, written after the first structure check and before any ending was printed or counted

The first run of `measure.py --structure` (which prints no endings) found 176 units, of which only 54 had sections 1–4 in order. To see why, I printed the first four words of every paragraph in seven excluded units (from ¶¶803, 1040, 2822, 3101, 3974, 4010 and 5047), and all words of paragraphs of twelve words or fewer. I did not print any paragraph's last word.

**What this showed me about the modes, before the tests.** In these units section 1 opens with «لا اله الا هو», «شهد الله» and «قل …», section 2 with «سبحانك اللهم», section 3 with «الحمد لله الذي قد …», and section 4 with «بسم الله الذي لا …» or «و ان …». So the order verses, prayers, homilies was seen before the test. Test 1 therefore no longer tests the order of the modes. It still tests what it was meant to carry over: whether those modes end in the letters the Five Modes predicts, ن, ك and ه. No ending has been seen. A unit such as ¶803, where the section-2 to 4 markers are missing, has prayers inside its "section 1"; it stays excluded.

**Repairs to the segmentation, and nothing else:**

1. A section marker may be a paragraph of up to eight words that contains an ordinal followed by «فی/في/فى» and the same ordinal, after the fold. This catches «و له اربع مراتب الأوّل فى الأوّل» (the text itself says each name has four ranks) and «و الرّابع فى الرّابع». The earlier rule (six words or fewer, first word an ordinal) still applies.
2. The misspelling «الرّاربع» (¶75) counts as الرابع.
3. If the first marker of a unit is 2, its section 1 is the paragraphs after the first heading «بسم …» that follows the unit marker, as at ¶1040, where the line «الباب الاول من الواحد الرابع …» stands in place of a marker.
4. Paragraphs that begin with «[» inside a section (editorial notes such as «[در حاشیة این صفحه: …]») are not measured.

A unit still enters the tests only if its sections are 1, 2, 3, 4 in order, each once. The tests, the measure, the thresholds and the seed are unchanged.
