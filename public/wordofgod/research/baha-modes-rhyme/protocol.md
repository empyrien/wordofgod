# Protocol: do Bahá’u’lláh’s prayers and tablets end in the letters of the Báb’s modes?

Written on 16 December 2026, before any paragraph ending of a text by Bahá’u’lláh was counted or read for this study.

## What I had seen before writing this

Two earlier studies measured the Báb’s Arabic. In the [Book of Five Modes](../five-modes-rhyme/README.md) each mode was noticed afterwards to have its own usual last letter: verses ن, prayers ك, homilies ه. In the [Book of Names](../names-modes-rhyme/README.md) the same letters were predicted and found for the first three sections of each name. Its second section often ends in the refrain «انك كنت على كل شيء قديرا», so the prayers there end in alif as often as in ك.

For Bahá’u’lláh I have not seen any table of paragraph endings by kind of text. Earlier studies of this project read the last letters of paragraphs of all his typed texts as letter streams ([acrostics](../acrostics/README.md), [recipient-names](../recipient-names/README.md), [name-acrostics](../name-acrostics/README.md)); none of them sorted texts by whether they are prayers, and I have not looked at their stream files for this study. From general reading I expect his prayers to address God in the second person, which by grammar gives many endings in ك. I have no expectation for ن in his tablets, and that is the informative part.

## Question

The Báb’s mode carries a usual last letter in two of his works. Does the same hold in Bahá’u’lláh’s Arabic, where the mode is not marked by sections and has to be judged from a text’s opening? The answer gives the baseline a reader of last letters in Bahá’u’lláh would need: which letters to expect from a prayer and which from a tablet, before any run of them is read as a message.

## Texts

- The pinned Partial Inventory collection, read with the [inventory reader](../partial-inventory/inventory.py).
- **Primary sample:** inventory IDs beginning BH, catalogue language `Ara`, not marked `ext` (extract).
- **Control sample:** IDs beginning BB, language `Ara`, not `ext`, leaving out BB00003 and BB00005, whose endings were measured before.
- Duplicates: within an author, a text whose first ten body words (after the heading, below) equal those of a text with a lower ID is left out.

## Kind of text, from the opening only

Words are normalized with the project’s `normalize`, ة folded to ه and ى to ي.

1. **Heading.** Up to two leading paragraphs of eight words or fewer whose first word is هو, بسم, باسم, بسمي, بنام or الله are dropped.
2. The first remaining paragraph is the **opening**. Its first words decide the kind:
   - **Prayer (P)** if it begins with سبحانك; الهي; اللهم; لك الحمد; يا الهي; يا ربي; يا رب; يا الله; يا من; اي رب; ربي; رب; or قل سبحانك / قل اللهم / قل الهي / قل يا الهي.
   - **Praise (H)** if it begins with الحمد لله.
   - If it begins with a heading word (هو, بسم, باسم, بسمي), the first of سبحانك, اللهم, يا الهي, لك الحمد or الحمد لله within its first 15 words decides P or H; if none, it is V.
   - **Tablet (V)**: every other opening.
3. The classification is made by script and written to a file before any ending is computed.

## Measure

As in the two earlier studies: the last letter of the last word of each paragraph of the text after the heading. Paragraphs of one word or of fewer than 15 letters are dropped.

- **Modal letter** of a text: its most common last letter. A text needs at least 3 retained paragraphs. Ties count for every tied letter, as before.
- **R** of a text: the share of adjacent pairs of retained paragraphs whose last letters agree. A text needs at least 4 retained paragraphs.

## Planned tests, Bahá’u’lláh

Null for all three: the labels P and V are permuted among the P and V texts within strata of retained paragraph count (3, 4–5, 6–9, 10 or more), 20,000 permutations, seed 20261216. H texts are described, not tested. One-sided p = (count at least as extreme + 1) / 20,001. Each test is judged at **α = .0167** (Bonferroni over three).

1. **Prayers end in ك.** D_k = share of P texts with ك among their modal letters − the same share among V texts. Hit if D_k is larger than chance gives.
2. **Tablets end in ن.** D_n = share of V texts with ن among their modal letters − the same share among P texts. Hit if larger than chance gives.
3. **Tablets rhyme more than prayers.** D_R = mean R of V texts − mean R of P texts. Hit if larger than chance gives.

## Control, the Báb

The same three tests on the control sample, with the same rule and α. They check that a classification by opening recovers in the Báb what the two section-marked works showed. If the control misses, a miss in Bahá’u’lláh says little.

## Description, not tested

For each author and kind: the count of texts, the distribution of modal letters, mean R, words per paragraph. After the tests, the most common last words of each kind, reported as noticed afterwards.

## What would count against a mode baseline in Bahá’u’lláh

- Test 1 alone hitting shows only the grammar of address to God, which needs no baseline beyond the second person.
- Test 2 or 3 hitting would show that his tablets, like the Báb’s verses, carry a rhyme letter of their own, so last letters in his tablets must be compared with tablets.
- A miss on test 2 with a hit in the control means the Báb’s verse-ending ن does not carry over, and a baseline for Bahá’u’lláh has to come from his own texts by kind.

## Addendum, written after the first structure check and before any ending was printed or counted

`measure.py --structure` (which computes no endings) classified 6,098 texts of Bahá’u’lláh and 557 of the Báb. I printed the first two words of the openings in each kind, and the first word of every short first paragraph with the kind of the paragraph after it. No paragraph’s last word was printed.

This showed short headings the rule did not drop, so that a heading such as «الاقدس الاعظم …» or «بسمه المهيمن …» became the opening and the text was called V whatever followed. It also showed 67 openings «فسبحانك اللهم». Repairs to the classification, and nothing else:

1. The heading words are extended to: هو, بسم, باسم, بسمي, باسمي, بسمه, باسمه, بسمك, بنام, الله, هوالله, هوالابهي, دعاء, زياره, زيارت, صلوه, and the elatives الاقدس, الاعظم, الاقدم, الابدع, الامنع, الابهي, الاظهر, الاطهر, العلي, written alone as the first word. As before, at most two leading paragraphs of eight words or fewer are dropped.
2. فسبحانك and «هو فسبحانك» open a prayer (P), as سبحانك does.

The three tests, the measure, the null and α are unchanged. [`frozen.sha256`](frozen.sha256) holds the hash of the protocol without this addendum.
