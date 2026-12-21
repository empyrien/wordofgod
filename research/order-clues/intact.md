# A convincing fragment in the wrong order

[How the first test was set up](intact-plan.md) · [Holding the ends still](intact-middle-plan.md) · [Sensitivity test](intact-sensitivity-plan.md) · [Further test](shared.md) · [Reproduce](intact-reproduce.md)

**A rearrangement produced a Persian clause that both masked readers could follow.** They agreed about the proposed action and who benefited from it. The sense was different from the source. This is a useful test for future claims of previously unknown text.

### A worked example

These are six pieces collected from [BH00690](https://portlandiator.github.io/PI_browser/?id=BH00690&paragraph=6&lang=original). They are fragments in the project’s normalized spelling. Their positions are counted in joined words. A reader received no markers between pieces.

| Piece | Position | Text |
|---:|---:|---:|
| 1 | 443 | لابد |
| 2 | 482–485 | مشرف وفائز شوند اينست |
| 3 | 553 | اگر |
| 4 | 555–560 | يك ان عنايت وفيض او از |
| 5 | 747–750 | اين ظهورات عز احديه |
| 6 | 835 | زيرا |

The original extraction reads 1, 2, 3, 4, 5, 6. It does not supply a coherent thought across the joins. The strongest different ordering, with ends fixed, reads **1, 3, 4, 5, 2, 6**. This is an artificial control. The Persian below is an experimental rearrangement and should never be quoted as scripture.

> لابد اگر يك ان عنايت وفيض او از اين ظهورات عز احديه مشرف وفائز شوند اينست زيرا

Both readers marked words 2–15 or more, spanning three new joins. Their tentative reading suggested people being honored and attaining bounty through the manifestations of the glory of oneness. They also noted a difficulty with the complement and the absence of a clear consequence to the “if”. In the [published source](https://www.bahai.org/r/134803004) the conditional instead concerns what would happen to the world if bounty were cut off even for an instant. Losing a single word between pieces 3 and 4 and supplying a new object for the preposition after 4 has changed the sense. The selection is stable under the other paragraph divisions of the published text. See [the direct alignment](intact-examples.json).

A different failure is visible in [BB00353 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00353&paragraph=2&lang=original). All six pieces come from a single span of 26 words. Each of the five omissions removes one copy of a repeated انت. **Every new boundary reproduces an existing adjacent word pair.** The 21 words are readable, and even the comparison orders have readable stretches. Neither example establishes a second independent message.

### The test

Imagine an expression occurring many times, sometimes with extra words in its middle. Read just those extra words, in order. No desired subject or sentence is required. We used two definitions.

* Two words on each side must occur together without the intervening words at two other disjoint places in the same record.
* One word on each side must occur together at four other disjoint places.

The interruption can have one through six words. Use complete flanks within a paragraph, take pieces in earliest-ending order with at least one unselected word between them, and preserve repeats. For each rule use the first record in each registered family reaching six pieces. Split from the beginning into consecutive sixes. The [first test](intact.json) compares all 720 orders of the six labelled pieces, preserving every word and the internal grammar of each piece.

The [second test](intact-middle.json) keeps the first and last pieces fixed and tries all 24 interior orders. A join is called inherited if it matches the next word at the first piece or the preceding word at the second. Each order is rescored with those joins neutral, retaining common expressions that might occur elsewhere. For a local candidate require three consecutive non-inherited joins. A length-six block has just five joins to evaluate. This stricter rule can miss real language.

The [fixed model](distance-score-plan.md) learned to distinguish nearby words from displaced words using ‘Abdu’l-Bahá’s texts. It receives only adjacent pairs. For each panel 9,999 complete reassignments of the blocks estimate how often the total or the largest block value would reach the observed level. Larger values favor the delivered order. The calculation includes ties and one extra observation in numerator and denominator. The second test centers each score on the mean of its own 24 orders.

| Author | Words on each side | Sixes | 720 total | 720 maximum | 24 total, all | 24 total, inherited neutral | Eligible sixes | 24 eligible maximum |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Báb | 2 | 3,367 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 3,120 | .4902 |
| Bahá’u’lláh | 2 | 67 | .1917 | 1.0000 | .2419 | .1674 | 57 | .9242 |
| Báb | 1 | 29,882 | 1.0000 | .1682 | 1.0000 | 1.0000 | 29,181 | .3812 |
| Bahá’u’lláh | 1 | 6,115 | .0821 | 1.0000 | .0506 | .0160 | 5,860 | .6567 |

These are unadjusted upper tails. Every target maximum gives 1 after the planned correction. The second test’s .0160 is an exploratory aggregate. Even multiplying by four for only those four totals gives .064. The registered comparisons are not independent.

**Three books matter.** The .0160 rises to .2066 when BH00004, the Kitáb-i-Badí‘, is removed. Without the three strongest contributors, also BH00006 and BH00002, the effect reverses and the upper tail is .6135. Equal weighting of records gives .9466. Only 217 records favor the delivered order, 246 disfavor it and eight tie. The omission tests were selected after observing the results. See [every record and the source spacings](intact-gaps.json). In the unrelated IT comparison, a two-word-flank tail of .0044 also reverses when IT08 is removed. In the Báb’s one-word panel, the large negative sum changes sign when BB00003 is removed. The data do not support a stable corpus-wide effect.

### Readings and calibration

Two separate sessions of the same model received differently ordered original-script packets without labels, source locations, scores or join markers. They marked a span and gave a gloss and objections. A shared span is a necessary screen here. They must also agree on what the words assert. This is machine review, with shared model biases. The counts below require overlapping reading spans across at least three consecutive joins. The first trial still credits inherited joins. The second requires three new ones in candidate and reordered blocks.

| Trial | Given order | Different orders | Next pieces | Ordinary test passages | Reordered test passages |
|---|---:|---:|---:|---:|---:|
| [All orders](intact-votes.json) | 1/12 | 1/12 reversed and 1/12 swapped | 0/12 | 10/12 | 1/12 |
| [Ends fixed](middle-votes.json) | 0/12 | 1/12 | 0/11 | 10/12 | 0/12 |

The first positives in all three extraction columns are the same occurrence in BB00353. Only seven first-trial and nine second-trial continuations have all six pieces. One second-trial candidate has no continuation. Packet sizes after deduplication were 55 and 59. No example sustained a new reading across a continuation. Shorter shared spans remain in the ratings files.

In 48 ordinary passages, 24 historical and 24 newly composed, equally split by language, real order beat the 720-order mean 45 times with three-word pieces and 45 times with single words. It came uniquely first only **twice** and **once** respectively. Holding the ends fixed, real order beat the 24-order mean 43 and 44 times and came uniquely first 12 times for either length. A score can rank plausible language above typical disorder and still be poor at choosing a unique reading.

### Could the method lose real words?

In a [recovery experiment](intact-carriers.json) we put ordinary prose into temporary copies of 48 other records. No sources were edited. Six small paragraphs containing pieces and their flanks were distributed at sevenths of the record or grouped together. Each trial started again with the original host. The process received no hint where to look. Every eligible case yielded all six pieces at their exact positions. Fewer reached the same six-piece block.

| Placement | Three-word pieces, two flanks each side | Single words, one flank each side |
|---|---:|---:|
| Enough examples to insert all six with a shared expression | 42/48 | 43/48 |
| Beginning of record, exact block | 42/48 | 43/48 |
| End of record, exact block | 39/48 | 13/48 |
| Dispersed, consecutive among extractions | 40/48 | 10/48 |
| Dispersed, exact block | 39/48 | 8/48 |
| Six different expressions, enough examples | 17/48 | 22/48 |
| Six different expressions, dispersed exact block | 14/48 | 1/48 |

The very same pieces can be lost simply because the block starts too early or ordinary words intervene. We therefore tried [a sliding window restricted to one repeated expression](shared.md). These tests only address this proposed way of locating words.
