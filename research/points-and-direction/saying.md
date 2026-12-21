# How a saying is completed

In [*Gems of Divine Mysteries*, §§44–46](https://www.bahai.org/library/authoritative-texts/bahaullah/gems-divine-mysteries/4), Bahá’u’lláh first treats two names as interchangeable. Then He distinguishes names, and finally unites them in the order found in [Qur’án 57:3](https://quran.com/57/3). A second text, the [Commentary on “He”](https://portlandiator.github.io/PI_browser/?id=BH00073&paragraph=2&lang=original), has almost the same architecture at its opening.

The digits below just label positions in the verse. They are **not** abjad values.

| 1 | 2 | 3 | 4 |
| --- | --- | --- | --- |
| First · الأول | Last · الآخر | Outward · الظاهر | Inward · الباطن |

### Two operations on the same page

1. [§44](https://www.bahai.org/r/709332735), in the discussion of unity, reads **their First is their Last, their Last their First**. The two terms exchange roles. See [the comparison with the Báb](names.md).
2. [§45](https://www.bahai.org/r/911372695) gives the converse explicitly.
3. In §46 the first comparison is **Outward / Inward**, the second **First / Last**. After ليكمل القول, roughly “so that the saying may be completed,” the text reads **First / Last**, **Outward / Inward**. A full reversal would have started with **Last**. That answer is wrong.

| Source | First pair | Second pair | After the clause |
| --- | --- | --- | --- |
| *Gems* §46 · BH00012 ¶48 | 3, 4 | 1, 2 | 1, 2 • 3, 4 |
| *Tafsír-i-Hú* · BH00073 ¶2 | 3, 4 | 1, 2 | 1, 2 • 3, 4 |
| BH00932 ¶3 | 1, 2 | 3, 4 | 1, 2 • 3, 4 again, **without** the completion phrase |

The first two lists have *His name* before every item. The distance from the start of one title to the next is 3, then 4, then 3 tokens, respectively positions **59, 62, 66, 69** and **31, 34, 38, 41**. Six other words and a detached conjunction occupy the gaps. For the second passage the [written forecast](two-blocks-plan.md) was made after those positions were known and while the wording in *Gems* was visible. Five of the seven words agree.

| Position between titles | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Forecast from *Gems* | من | اسمه | و | يظهر | اسمه | عن | اسمه |
| Actual in BH00073 | **عن** | اسمه | و | **يمتاز** | اسمه | عن | اسمه |

The two preceding words were بذلك اسمه in place of ليمتاز اسمه. The two words immediately after the fourth name, ليكمل القول, and هو before the second list were correct in PI. Three of the five matched internal tokens are *His name*, one is *and*. The second passage additionally interposes a contrast of unseen and seen, secret and manifestation. Its ending varies too. Treat this as related prose. The match provides little leverage on a new lexical choice.

### Checks against copies and selection

* The [Michigan 962 copy, p. 159](http://bluefin.live/wp-content/uploads/2024/08/UMICH962.pdf#page=164) supports the words that differed and the narrow completion phrase. The [968 copy, p. 2](http://bluefin.live/wp-content/uploads/2024/08/UMICH968.pdf#page=7) supports the order and both differing words, but has **ويتم القول** at the transition. The arrangement is more stable here than the exact verb. On the text and limitations of its editions see [Stephen Lambden's note](https://hurqalya.ucmerced.edu/node/511). The official [Reference Library](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/gems-divine-mysteries/) confirms the arrangement in *Gems*.
* Three article-form windows with two disjoint lists were found in BH under the [specified gaps](blocks.py). They are the three rows above. The broader set has five. Of **12** BH earlier quartets with order 3412 allowing varied endings and gaps, only two had the repeated possessive. Only these same two were followed within 40 words by the strict four. [All 3412 starts](before-titles.csv) · [Paired windows](blocks.csv) · [Reference Library](control.csv).
* A raw 3412 followed by 1234 occurs in earlier Arabic comparisons too. This detector can start halfway through a repeated list. In [BB00247 ¶71](https://portlandiator.github.io/PI_browser/?id=BB00247&paragraph=71&lang=original) three actual lists are all in normal order, at 62–68, 74–80 and 90–102. Starting at token 66 would manufacture a change of order. The repeated اسمه and the verbs delimiting the contrasts in the two BH passages are important independent checks. No rule of rotating every window follows.
* The interpretation of the titles has a considerable history, including their application to the Manifestations. Compare [Lambden on finality and Q 57:3](https://hurqalya.ucmerced.edu/sites/g/files/ufvvjh1056/f/page/documents/lambden-_seal_2018-f30.pdf#page=66). I have not established priority for noticing the pairing or its spacing.

## Does the phrase work elsewhere?

The [concordance test](complete-plan.md) fixed the exact form and a maximum distance of 15 tokens **after seeing the first three successes** below. Positions of all the four-title lists in the inventory had been generated before the test. The fourth instance was new to this particular question. It is a follow-up on familiar material. This is not a blind four-for-four.

| Record | What the earlier terms actually do | Start distance from القول | What follows the standard four |
| --- | --- | ---: | --- |
| [BH00012](https://portlandiator.github.io/PI_browser/?id=BH00012&paragraph=48&lang=original) | 3412, two pairs distinguished | 3 | وهو بكل شيء محيط |
| [BH00073](https://portlandiator.github.io/PI_browser/?id=BH00073&paragraph=2&lang=original) | 3412, same division | 11 | وإنّه بكل خلق عليم |
| [BH08327](https://portlandiator.github.io/PI_browser/?id=BH08327&paragraph=2&lang=original) | 1423, first **in** the hidden, last **in** the manifest | 3 | وإنّه بكل شيء محيط |
| [BH05789](https://portlandiator.github.io/PI_browser/?id=BH05789&paragraph=2&lang=original) | 1234 in adjectival forms, no switch | 7 | وإنّه على كل شيء عليم |

In BH08327 the later example interchanges light and darkness. The earlier four are grammatical relations, not four independent nouns. The two British Library manuscripts for some of the shorter records are not represented by a new facsimile check here. In BH05789 the titles were right and **the proposed further word محيط failed**. Both [INBA 38, p. 44](https://www.datocms-assets.com/74307/1659043383-inba_v038.pdf#page=46) and [INBA 36, p. 376](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=377) preserve the order, the intervening words and the ending in عليم. The [earlier typescripts](copies.csv) add instances of *Gems* and BH05789, already counted.

**The most economical reading is that the cue restores a familiar saying.** All 44 compact four-name occurrences in 43 BH records, including the 40 without this exact cue, are already in the order of Q 57:3. A rule that always gives the received order also gets 44 out of 44. The cue can help locate that order, but it adds zero correct choices of order over that baseline. This also explains why the same endpoint is reached from 3412, 1423 and 1234. The end of the verse is freer than the four names.

### Other constructions and controls

The first [screen](completion.csv) gave just one match among ten BH occurrences of related expressions. Of four instances of ليتم القول only [BH02073 ¶2](https://portlandiator.github.io/PI_browser/?id=BH02073&paragraph=2&lang=original) reaches the four names. The [next forecast](completion-variant-plan.md) of بأنه هو succeeded there. The stronger four-verb forecast failed. The text instead sets beginning on the form of the seal, then first on the form of last. The other three occurrences do not have this quartet.

The expanded spelling check keeps the final high hamza in the original token and recognizes it in the Persian phrase. [BH02404 ¶7](https://portlandiator.github.io/PI_browser/?id=BH02404&paragraph=7&lang=original) first says that the inward needs an outward, and a first a last, giving 4312. Ascent and return intervene, without the forecast opposing sequence of four stages. The comprehensive word is introduced by تا کلمهٴ جامعهٴ, followed by بانه هو. See [INBA 36, p. 382](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=383) and [INBA 38, p. 71](https://www.datocms-assets.com/74307/1659043383-inba_v038.pdf#page=73).

* The larger panel has 21 cues, six successes in total, including the four originals. Of the other 15 none led straight to another four-term list under the same 15-token screen. A loose definite-article and conjunction template finds 820 possible four-term lists corpus-wide. This is a grammatical proxy. It also admits ordinary prose. [Cues](formula-cues.csv) · [Joined strings](formula-joined.csv) · [All sites](formula-sites.csv).
* Every successful case above has بانه هو immediately before the list. Beyond the completion cues, 15 of 118 such prefixes lead straight to the four names. For انه هو the corresponding count is 3 of 3,094. The more inclusive هو count is 27 of 18,245. The categories overlap. A context with at least three different title labels in 40 words adds zero successes to that last group (0 of 27). The Reference Library *Prayers and Meditations* supplement has zero strict four-name occurrences and no examples of the narrower prefix بانه هو. [Counts at different gaps](variants.json) · [List positions](formula-lists.csv).
* We looked back from all 44 lists, taking each string of one to four preceding words ending with zero through 15 intervening words, then searched for every other occurrence of each string. For strings of length two, 506 distinct candidates were tested. Of 412 recurring candidates, seven always lead to a list within this limit, only ليكمل القول with at least four successes. For lengths one, three and four, none repeated with perfect precision four or more times. This exercise is conditioned on finding an answer and has many correlated candidates. [Repeated leads](formula-prefixes.csv) · [Code](variants.py).
* Among the 44 lists, one has both hearing and sight markers in the preceding 40 tokens. Three have both in the next 40. Two of the latter are **the same passage**, [BH00932 ¶3](https://portlandiator.github.io/PI_browser/?id=BH00932&paragraph=3&lang=original), with sight before hearing. [BH06392 ¶1](https://portlandiator.github.io/PI_browser/?id=BH06392&paragraph=1&lang=original) has ear, eye and tongue in the opposite order of senses. The four titles cannot prescribe one order for these examples. [Longer windows and lexical flags](senses.csv).

## Two words for return

BH05789 ¶1 first draws attention to انا and راجعون, then to the letters of لواحد in انما الهكم. This is followed by **after رجوع … عود**, then **after عود … رجوع**. The two terms trade roles. In the very next paragraph the four titles are in ordinary order twice. That juxtaposition places a useful limit on inferring the scope of a reversal.

* Compare [Q 2:156](https://quran.com/2/156). The selected words bracket the response, not the entire verse. Compare [Q 37:4](https://quran.com/37/4), which actually has **إنّ** rather than **إنما**, and [18:110](https://quran.com/18/110), [21:108](https://quran.com/21/108) and [41:6](https://quran.com/41/6), which have the longer إله واحد construction. The short sequence **إنما إلهكم لواحد** is not a literal match in the fixed comparison. We also forecast the exact [Q 7:29](https://quran.com/7/29) beginning-and-return formula in at least one of the two INBA witnesses. Both appear to preserve the variant كما بدئتم لتعودون. See the two linked scans above.
* The written values are انا 52, راجعون 330, لواحد 49, انما 92, الهكم 96, رجوع 279 and عود 80. Counting the doubled nūn in إنّا or إنّما gives 102 or 142. The equality 92 with محمد is orthography-dependent. Neither the two expressions for return nor the endpoints give the prescribed decimal reflection. The [Báb's commentary on the wāw](https://oceanoflights.org/bab-camb-21-044-060-ar/) supplies no instruction on these particular expressions that we could establish. A common sūrah cannot supply that step.
* The only BH or BB instance matching the exact رجوع / عود / عود / رجوع family rule was this very example. There is no second test. The looser انا … راجعون cue is followed within 100 tokens by a compact quartet at only one of 239 BH positions and none of 89 BB. The looser word-in-word marker leads to the quartet at 2 of 216 BH and 1 of 277 BB. Only BH05789 repeats the intermediate four in 1234 order as well. [Plan](two-returns-plan.md) · [All triggers](completion.json) · [Positions](return.csv) · [Code](complete.py).

The observation worth keeping is that the *relation* can be reversed in one clause while a received formula stays fixed in the next. Inferring a single switch for a whole Tablet would erase that distinction.

[Testing the four names at two scales](joined-titles-plan.md)
