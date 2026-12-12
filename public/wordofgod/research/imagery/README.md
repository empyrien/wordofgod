# Can an image supply the words and theology put them in order?

A [separate test of incomplete sentences](../fragments/README.md) preserves the order on the page and asks which words to keep.

**We found a useful way to order some groups of three Arabic words. The two proposed clues did not improve it.** Ordinary observations of which word preceded which in other texts recovered 212 of 299 orders. Giving more weight to passages on a related theological subject recovered 206. The preceding images did not reliably identify the words.

We asked two different questions. Could a program supply the exact words, given only the imagery, word count and broad grammatical frame? If given the right words in scrambled order, could it put them back? Only the second task had access to the correct words. A third check required the program to do both.

[All predictions and answers, CSV](comparisons.csv) · [Twelve selected passages](selected.md) · [First protocol](protocol.md) · [Tighter follow-up](second.md) · [Reproduction](reproduce.md)

## What the order rule can do

Consider these three words in [a tablet of Bahá’u’lláh, BH00772 ¶3](https://portlandiator.github.io/PI_browser/?id=BH00772&paragraph=3&lang=original). No training triple contained the three together in any order. The individual pairs did occur. Here are the counts from other texts, before applying any theological weighting.

| Earlier word | Later word | In that order | In reverse |
| --- | --- | ---: | ---: |
| الفرد | العليم | 5 | 0 |
| الفرد | الخبير | 14 | 0 |
| العليم | الخبير | 45 | 0 |

All three pairs point to **الفرد العليم الخبير**. That was the program’s unique highest-scoring order and the actual sequence. We chose this illustration after scoring. Its prediction was already in the [frozen file](https://github.com/empyrien/wordofgod/blob/29724aa4fbbdf937e25c7c07f96415bb7cf8c44a/research/imagery/second.json).

In **131** cases the complete set of three words had never occurred together in the training triples. Ordinary pair counts recovered **66** orders. Of those, 46 had a unique maximum and 20 required the fixed tie-break. The subject-weighted rule recovered **63**. No new word set in this subset was fully recovered from the imagery.

This method could rank proposed arrangements of words independently identified in a similar expression. It learns recurring patterns of composition. It has yet to recover the words of an unknown passage.

## Why we tested imagery

In the [earlier blind test](../semantics/README.md), the Báb’s direct glosses concerned a tree, the link between tree and fire, and fire. The preceding paragraph supplied the image. Our theological guesses appeared only later. We excluded that work and all the other earlier test records.

Two readers selected new passages before any scoring. They saw the originals and supplied clues. The forecasting program received fixed categories derived from those clues and never used a concealed word’s value to predict it. The [first predictions](https://github.com/empyrien/wordofgod/commit/46695d80e49a4bb05e507f5f5fcac7a16d2f48e5) and [follow-up predictions](https://github.com/empyrien/wordofgod/commit/29724aa4fbbdf937e25c7c07f96415bb7cf8c44a) were published separately before each set was scored.

### The closest direct interpretation

In [the Báb’s *Tasbíḥ-i-Fáṭimih*, ¶25](https://portlandiator.github.io/PI_browser/?id=BB00076&paragraph=25&lang=original), a green land and trees precede a saying about worship and the discussion of the Night of Decree. Five referents follow. The image model offered forms for earth and heavens, together with الله. The referents in the text are الله, محمد, فاطمة, الائمة and علي. The only exact match was already in the preceding text and was also the first choice of the frequency comparison. The intervening saying makes this a weaker example of immediately adjacent imagery.

Eleven selected cases came from works absent from the earlier reports. They include prayers and analogies because direct letter-by-letter interpretations meeting both conditions were scarce. Only **one of 41 words** was recovered from the image clues. Given the words, both order rules got **3 of 11** complete sequences. One thematic success had six equally good orders. A twelfth case, B2, came from an earlier cited work and is listed separately. [See every selected case](selected.md).

### One gain and one loss

In [Bahá’u’lláh’s prayer, official original](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668713/1#480685868), the subject-weighted order correctly puts الكريم first. In [the three comparisons in BH04155](https://portlandiator.github.io/PI_browser/?id=BH04155&paragraph=3&lang=original), it moves the winds ahead of the sun and loses an answer the neutral rule had obtained by tie-break.

| Passage | Ordinary order | With subject | Actual |
| --- | --- | --- | --- |
| Prayer | العليم الكريم الرحيم | الكريم الرحيم العليم | الكريم الرحيم العليم |
| Three comparisons | البحر الشمس الارياح | البحر الارياح الشمس | البحر الشمس الارياح |

## Two larger comparisons

The first automatic screen took three definite forms joined by و. It used one series per record and removed repeated sets. We then saw that و sometimes begins a new clause. For instance, [BH02581 ¶2](https://portlandiator.github.io/PI_browser/?id=BH02581&paragraph=2&lang=original) moves from a divine epithet to a salutation. The general frequency model also offered Persian forms in some selected cases. The follow-up used different held-out records and trained only on three consecutive definite forms in a specified grammatical frame.

| Test | Ordinary comparison | Proposed clue | Mean after shuffling clues | One-sided p |
| --- | ---: | ---: | ---: | ---: |
| First, words from images | 0/621 | 8/621 | 7.07 | .4153 |
| First, order with subject | 74/207 | 75/207 | 75.86 | .6693 |
| Follow-up, words from images | 246/897 | 245/897 | 244.29 | .4662 |
| Follow-up, words of equal abjad value | 246/897 | 7/897 | 6.08 | .4046 |
| Follow-up, order with subject | 212/299 | 206/299 | 208.82 | .9183 |

Each p value compares the observed result with 9,999 reallocations of whole clues within author. A positive result also required beating the ordinary comparison. The cutoffs were .025 in the first screen and .05/3 in the second. These tests assess whether the **correct clue for the passage** helps. They do not compare learned Arabic word order to random arrangements.

- **Images.** Seven of the first eight recovered words were already present in the preceding 60 tokens. In the follow-up the image rule returned the same three words as frequency alone in 269 of 299 cases. Across all cases it proposed only two distinct sets. This strongly limits what the trial can say about more sensitive readings of imagery.
- **Abjad.** The numbers came from visible image terms with a leading article removed. Words identical to those terms after article removal were excluded. Three matches occurred in the first screen. In the second, the rule supplied only 407 guesses across 897 slots. The seven matches are close to the 6.08 expected from displaced clues. Unfilled slots count as misses.
- **Order.** In the follow-up, the subject weighting gained two complete orders and lost eight. The ordinary rule had 189 uniquely determined correct orders and the subject rule 188. In a later check restricted to 142 paragraph endings, the corresponding counts including tie-breaks were 101 and 95.
- **Both steps together.** One of 299 complete sequences was recovered, [المقتدر العزيز العليم in Bahá’u’lláh’s tablet](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668350/1#234672056). The ordinary rules returned it too. It already occurred in exactly that order 15 times in training.

### Scope by author

| Follow-up | Distinct triples | Ordinary order | With subject | Image words | Equal-value words |
| --- | ---: | ---: | ---: | ---: | ---: |
| The Báb | 18 | 8 | 8 | 6/54 | 0/54 |
| Bahá’u’lláh | 281 | 204 | 198 | 239/843 | 7/843 |

The follow-up mostly measures forms used by Bahá’u’lláh. Normalizing punctuation can still join unrelated clauses. In [BB00055 ¶10](https://portlandiator.github.io/PI_browser/?id=BB00055&paragraph=10&lang=original), for example, a break precedes الحمد. We kept such cases in the scores. The [later audit](audit.json) records additional checks. A theological subject here means a fixed group of vocabulary markers. Failure of that particular measure leaves other ways of interpreting a passage open. No concealed text was recovered.
