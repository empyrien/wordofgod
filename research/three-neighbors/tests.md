# Can the reading travel?

[Plan](https://github.com/empyrien/wordofgod/blob/1bc59342cf1e3a93948b9403d09e179f07e71e57/research/three-neighbors/plan.md) · [Arithmetic conditions](https://github.com/empyrien/wordofgod/blob/49ae55a822d765426e7a0c6437d406d199bc0e0f/research/three-neighbors/witr-plan.md) · [Calls frozen with locations](https://github.com/empyrien/wordofgod/blob/0c9fc9ac44ba8b6c01505466141e5e024c37442d/research/three-neighbors/blind.csv) · [Manual context for all 108 pairs](readings.csv)

## What the search counts

The comparison uses the five original-language panels described in the [reproduction note](../the-four-birds/reproduction.md). Retain digits in place and count words from one in each paragraph. The local radius of 48 words on either side can cross a paragraph, never a document. The counts below are **surface forms**. For example, normalized علي includes “upon”, بر can be a Persian preposition, and اسمان can be Persian for sky. The digit and three cues also catch parts of longer numbers. These are recall checks, not labels of meaning.

| Panel | Documents | Singular وتر with recognized prefixes | With letter or number cue and a three cue | Close رب / بر in either order | ‘Alí → Muḥammad forms | Reverse forms | Q 55 refrain |
|---|---:|---:|---:|---:|---:|---:|---:|
| Shaykh Aḥmad | 150 | 67 | 8 | 1 | 475 | 210 | 10 |
| Siyyid Káẓim | 149 | 42 | 3 | 1 | 342 | 183 | 6 |
| Báb | 617 | 55 | 5 | 2 | 431 | 192 | 3 |
| Bahá’u’lláh | 11,417 | 16 | 0 | 47 | 151 | 522 | 0 |
| ‘Abdu’l-Bahá | 10,908 | 1 | 0 | 81 | 30 | 169 | 2 |

[Counts](summary.csv) · [All 181 witr positions](witr.csv) · [132 close reversals](opposites.csv) · [All 21 refrain markers](refrain.csv) · [934 possible dual-name markers](dual.csv)

## The arithmetic control

**No qualifying test in Bahá’u’lláh.** All 16 occurrences have the article. None has even the broad three or letter/number indicator within 48 words. Read e.g. [BH00244 ¶1](https://portlandiator.github.io/PI_browser/?id=BH00244&paragraph=1&lang=original), the opening formula, and [BH07269 ¶4](https://portlandiator.github.io/PI_browser/?id=BH07269&paragraph=4&lang=original), a different use of al-Witr. We cannot infer how Bahá’u’lláh would use the specific combination from an empty test set.

The complementary test starts with رب and بر in either order with at most four intervening words. In the 47 Bahá’u’lláh candidates we found no three or *witr* cue. Several use ordinary Persian بر, others concern **land and sea** or **righteousness**. See [BH01971 ¶10](https://portlandiator.github.io/PI_browser/?id=BH01971&paragraph=10&lang=original) and [BH01234 ¶3](https://portlandiator.github.io/PI_browser/?id=BH01234&paragraph=3&lang=original). None of the 132 across the five panels has a *witr* cue within this radius. The **motivating example itself** misses that condition. The titles in BB00032 ¶20 are **60 and 63 tokens** after الوتر at ¶19 word 54. We keep the original cutoff. This is the only one of 132 near pairs with a broad three cue.

Of the sixteen *witr* locations passing both broad filters across all panels, only three have either a possible personal pair or both titles. Their contexts matter.

| Source | What is actually there |
|---|---|
| [SK033 ¶13](https://oceanoflights.org/sayyid-kazim-rashti-033-ar/), word 1829 | A blessing **upon Muḥammad**, followed by the odd prayer and references to three supplications. The written علي is a preposition here. |
| [BB00032 ¶19](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=19&lang=original), word 54 | The motivating example. The only one of all 181 neighborhoods also mentioning the dual form for two names. Other *witr* uses in [¶26](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=26&lang=original) and ¶28 of the same work have threefold language but no repeat of this name calculation. |
| [BB00038 ¶¶75–77](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=77&lang=original), word 3 in ¶76 | Both بر and رب appear as divine names. “Three” comes from **thirty** in the heading. The names appear at positions 2 and 10 of a long alphabetic prayer. The pairing could follow from the initials bā and rā. This is a [lead to test](../thirty-names/plan.md), not a second equation. |

[BB00084 ¶¶4–5](https://portlandiator.github.io/PI_browser/?id=BB00084&paragraph=4&lang=original) is worth checking too. The word ends a series of divine epithets. A dispute about threefold and fourfold forms then follows without the two name readings. In [the earlier examples involving subtraction](../alignments/witr.md) an additional operation is specified. We found no second explicit threefold 202 among these comparisons.

[All 606 forms](roots.csv) give a spelling control. A broad prefix strip leaves ten different three-letter strings across the panels. Some are spurious. For example, taking a prefix off فتور or کوشش creates strings without independent status as names. The **raw, unprefixed** words of length three in the Báb are ترو، ثوق، وتر، وشش. Bahá’u’lláh has none without a recognized prefix. [The complete 30 mathematically possible triples](combinations.csv) use just the 28 Arabic base letters, without graphic alternatives. None of these totals measures the probability of choosing an actual word.

## The two names and the refrain

[pair_contexts.py](pair_contexts.py) permits up to four intervening tokens from a short list of connectives, honorifics, relationship and order words. It stops at the next recognized name. The form counts include ordinary patronymics, blessings and the folded preposition. Of 2,705 such AM or MA positions, [names.csv](names.csv) retains the 92 with a twice expression, a dual name marker, the refrain or both unseen and visible indicators. Only BB00032 ¶¶18–19 has the repeated count with both unseen and visible markers. These three positions are one discussion. The ¶19 questioner address is outside the window of the first name pair, though within range of *witr*.

The [earlier commentary in SA005](sources.md) already combines the two ways of glossing the refrain. [BB00096 ¶¶18–19](https://portlandiator.github.io/PI_browser/?id=BB00096&paragraph=19&lang=original) brings the names together through a light divided into two halves. In [BB00238 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00238&paragraph=3&lang=original) the two names and the realms occur, but the apparent pair is “blessings upon Muḥammad.” [BH00010 ¶36](https://portlandiator.github.io/PI_browser/?id=BH00010&paragraph=36&lang=original) actually calls Muḥammad and ‘Alí two exalted names. It speaks of two individuals writing from Alexandria. [BH00016 ¶47](https://portlandiator.github.io/PI_browser/?id=BH00016&paragraph=47&lang=original) names a person Muḥammad-‘Alí among several people. Neither supplies an arithmetic direction.

## Forecast from three before four

We kept digits as well as words, unlike the [earlier shape study](../order-clues/geometric-plan.md). We fixed **3 then 4 → علي محمد** and **4 then 3 → محمد علي**. Eight intervening tokens at most, with a separate extension to 48 in paragraphs carrying both a seven and a name or letter marker near the pair. [Exposure rule](calls.md) · [All 895 comparisons](checked.csv).

| Author | Pairs | Paragraphs | Direction between terms | Pairs passing exposure screen | Fresh explicit directions |
|---|---:|---:|---:|---:|---:|
| Báb | 91 | 78 | 9 | 36 | 0 |
| Bahá’u’lláh | 17 | 17 | 1 | 9 | 0 |

The ten directions occupy **nine paragraphs**. Eight are the [earlier primary controls](../order-clues/geometry.md). Two come from overlapping parts of [BB00014 ¶82](https://portlandiator.github.io/PI_browser/?id=BB00014&paragraph=82&lang=original). There three descends to four and the signs of the square come after the triangle. The broad detector produces **opposite** guesses for the two spans. The following list of **seven people** starts with Muḥammad and ‘Alí. The two words there are not an identification of a single person. In [¶¶119–120](https://portlandiator.github.io/PI_browser/?id=BB00014&paragraph=120&lang=original), Muḥammad's four letters are explained separately, and the Báb explicitly describes the reversal on ascent. This is a real ordering statement, without a new ordered two-name gloss.

The 45 comparison pairs passing the exposure screen are in 41 paragraphs. **Four** have the name forms in the printed order within three paragraphs, **three** have the opposite, and **38** neither. The seven with nearby forms concern prayer units, recitation counts or handfuls. A nearby list of individuals in BB00039 ¶17 gives Muḥammad and ‘Alí. The apparent AM forms in ¶34 and in BB00049 ¶2 and BB00085 ¶17 read “upon Muḥammad.” The four printed-order hits are therefore false positives. None of the seventeen Bahá’u’lláh cases has either form by this comparison. [BH00327 ¶31](https://portlandiator.github.io/PI_browser/?id=BH00327&paragraph=31&lang=original) gives an earlier four then a later three in a chronology. [BH00750 ¶6](https://portlandiator.github.io/PI_browser/?id=BH00750&paragraph=6&lang=original) gives three counsels and says to make them four. Neither is an independent expansion of a seven-letter name.

The [individual readings](readings.csv) are a human review of each context, cross-checked for coordinates and calls by the verifier. With no qualifying fresh direction the proposed name rule is untested on that criterion. A literal word in a repeated explanation would address identification of the referent, not recovery of a new sentence.
