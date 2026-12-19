# Protocol: what the authors say is hidden in words

Written on 13 December 2026, after the places had been found and counted and before any of them was read.

## Question

Two earlier studies read the answers of [Bahá’u’lláh](../asked-sentences/README.md) and [the Báb](../bab-answers/README.md) about obscure sentences. They advise looking for the author’s own signal. The plainest signal would be a statement that something is hidden in a word, a verse or a tablet. Where do the authors say this, what do they say is hidden, and how is it to be found? And where they say it of the very text they are writing, do the first or last letters of its words form readable language?

## What I knew before

I have seen counts of places and of the words for hiding. I have read no place. I know some well-known sayings: Qur’an 56:78 on the “hidden book”, the Báb on the Basmala and its point, and Bahá’u’lláh on pearls in the ocean of his words. An [earlier study](../constraints/commentary.md) covers his tablet on the Book of Temples, where a calculation is explained.

## Sample

[`extract.py`](extract.py) takes every place in the Partial Inventory collection where one of a fixed list of words for hiding has, within five words, “in”, “under” or “behind” followed within three words by a word for a text or a part of one. A new place must be at least 40 words after the last, and repeated wording is dropped. Each extract has 45 words before and 90 after. This gives 282 places: 47 in 15 texts of the Báb, 235 in 213 of Bahá’u’lláh. The order is shuffled and the author is not named.

## Reading

Four readers, two for each half, follow the [instructions](reader-instructions.md). They are not told the tests or the author. They are the same language model as the investigator. A place is a **claim** when both say `yes`. Other codes count when both agree, and disagreements are listed. I read every claim that concerns this text, or that both readers code as `letters`, in its context.

## Counts

For each author: how many places are claims, where the hidden thing is, whether the reader is told what it is, and by what means it is found.

## Tests

1. **The two authors.** Among claims where both readers agree on the means, how often is it `letters`? Fisher’s exact test, two-sided.
2. **First letters** and 3. **last letters.** The targets are the claims that both readers code `this`, one for each text, the first if there are several. The unit is the 60 words around the word for hiding, or the whole text if it is shorter. Its first (last) letters make one string, read forward and backward. The score is the best run of 12 letters under a model of letter triples, trained on the running text of the collection without spaces. For each target, 40 units of the same number of words are drawn from other texts by the same author that have no place in the sample. The rank of the target among them gives a number between 0 and 1, and the mean rank is compared with 9,999 random draws, one-sided.

Holm’s correction is made over the three. With fewer than 10 targets, tests 2 and 3 are not scored. Their power is measured by planting a real phrase of 12 or 20 letters in a half, a quarter and a tenth of the targets.

## What counts

- A hit in 2 or 3 needs adjusted p < .05. Then the best runs are given to readers among runs from the comparison texts.
- A miss says that these two simple paths show nothing readable. It says nothing about other paths.
- The list of claims about the text itself is a result in either case. It names the passages where a future rule should be tried first.

## Change before any code was seen

The first version used units of 400 words. The power run, which needs no codes, found a phrase of 12 letters planted in half of the targets only 43 times in 100. With 60 words it was 89 times, and with 120 words 75. So the unit was set to 60 words while the readers were still at work and before any of their files existed. The rest of the protocol is unchanged.
