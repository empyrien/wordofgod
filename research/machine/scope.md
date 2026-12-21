# Where does the numerical expression end?

17 December 2026 · [Main plan](scope-plan.md) · [Follow-up plan](scope-extra-plan.md) · [Fifth figure](fifth.md) · [Earlier state machine](switches.md)

**The most useful cue was a pair of letter names joined by “and.”** The count continues through the second letter. A following “and” introducing the next group has a different job. The rule works in the Báb’s eleven lines and on the initial scale of seven shares in Bahá’u’lláh’s *Kitáb-i-Aqdas*. It does poorly at matching an arbitrary nearby number to the expression. We also found explicit instructions to include and exclude the definite article. One such instruction led us to [the two endpoints and an exact seven-number correspondence](fifth.md).

## Build the rule from the Báb

[BB00005 ¶¶1417–1419](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1417&lang=original) give the sequence. [The Arabic transcription](https://oceanoflights.org/bab-japa-11-16-fa/) and printed [p. 406](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj409.jpg) and [p. 407](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj410.jpg) supply comparisons. For the numerical target use the [earlier place construction](../fourteen/README.md). For the actual names compare [¶1509](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1509&lang=original).

| Line | Operand in the instructions | What counts | Base | Name in the first figure |
| ---: | --- | --- | ---: | --- |
| 1 | الوحيد | وحيد | 28 | وحيد |
| 2 | المحبوب | محبوب | 58 | محبوب |
| 3 | Spelled number | thirty-two | 32 | بيدوي |
| 4 | الجزل | جزل | 40 | جزل |
| 5 | الاله | اله | 36 | اله |
| 6 | الميم والحاء | م + ح | 48 | ليوب |
| 7 | السين | س | 60 | دويم |
| 8 | الباسط | باسط | 72 | بساط |
| 9 | الوازع | وازع | 84 | عزز |
| 10 | الملوك | ملوك | 96 | ملوك |
| 11 | اسم الحق | حق | 108 | حق |

The strict PI detector sees **8 of 10** marker phrases. PI has عد before المحبوب and عددي before الباسط. The online edition has عدد in both places. Allowing those two PI forms **in calibration only** finds ten. Six yield the same spelling as the later term, one an anagram and three only the same sum. The values are more predictable than the words.

The reader skips the marker اسم or حرف, removes one explanatory article except for الله and اللهم, and counts a letter name by its symbol. It continues through و only when the next item is also a letter name. All other ordinary operands end after one word, with a separate rule for كل شيء. See [code](scope.py) for the fixed inventory and clitics. The lexical distinction matters. For example, BB00035 ¶35 equates الله to six and sixty through wāw and sīn, whereas the spelled names would have different values.

| Rule on the ten retrieved expressions | Correct | Initial seven allocations in the Aqdas |
| --- | ---: | ---: |
| Take the next token literally | 0 | 0 |
| Bare word without converting letter names | 8 | 2 |
| Stop at the first letter symbol | 9 | 3 |
| Continue through coordinated letter names | **10** | **7** |
| Keep articles on ordinary words | 2 | 5 |
| Sum the digits of each letter instead | 0 | 0 |
| Always take two consecutive words | 0 | 0 |

These cases had already been studied. The test here is which program reproduces them. The controls differ only as specified in [the plan](scope-plan.md) and [recorded results](scope-results.json). No inference of statistical significance.

## What transferred to Bahá’u’lláh’s texts?

We found 23 named-letter candidates in 16 BH records, ten of them coordinated pairs in five records. There were 129 letter candidates in 19 BB records and 21 chains in seven. For BH, none of the 23 totals equalled an adjacent word under the fixed test. Counting the spelling of ها instead matched an isolated conjunction و twice, a useful false-positive control. Eight of the ten BH pairs belong to a **single inherited example**.

* [*Aqdas* ¶20](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/6#155557124), PI BH00001 ¶21, supplies four pairs. In التاء و الفاء و للاباء the first conjunction joins 400 to 80. The second introduces another group. Counting the conjunction as six instead gives 486. The original allotment is **480**. The same rule reads 420, 240 and 180 for the other three pairs. Across all seven expressions the rule gets seven, including the two words and single shīn. Counting each connector gives three. Continuing one token too far gives zero.
* [BH00069 ¶10](https://portlandiator.github.io/PI_browser/?id=BH00069&paragraph=10&lang=original) and [BH01307 ¶4](https://portlandiator.github.io/PI_browser/?id=BH01307&paragraph=4&lang=original) each give the 480 pair twice, with and without articles. Persian هشت شصت explains this as **eight sixties**. The literal nearest-number rule sees eight or sixty and misses. The [Arabic Bayán](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=196&lang=original) and [the earlier audit](../audit/audit.md) already document the scale.
* [BH01634 ¶6](https://portlandiator.github.io/PI_browser/?id=BH01634&paragraph=6&lang=original) concerns a delivery. ها و دال gives **5 + 4 = 9**. A small 9 appears above the line at the end of the phrase in [INBA 22 p. 154, left](https://www.datocms-assets.com/74307/1659043085-inba_v022.pdf#page=78). Treat it as a possible annotation. This record includes secretarial prose.
* [BH00132 ¶10](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=10&lang=original) gives wāw followed by hāʾ, **6 + 5**. [INBA 33 p. 2](https://www.datocms-assets.com/74307/1659043536-inba_v033.pdf#page=4) confirms the order and the nearby name. ¶¶16–17 and [the Persian explanation](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=26&lang=original) make eleven clear. The Persian uses هو, the letters in the other order. Equal sum alone cannot settle sequence.

The chain boundary is supported in more than one BH document, with attribution qualifications. The immediate-word identity test does not generalize. Short ها and را are ambiguous, especially the Persian object marker in BH00006 ¶96 and BH00097 ¶29.

## What failed in the initial screen

Across 617 BB and 11,414 BH family representatives in the [pinned corpus](../partial-inventory/snapshot.json), the detector found 766 BB operands and 192 BH operands. We separated all 18 count phrases from the fifteen previously tested BH paragraphs, leaving 174. Every nearest-number comparison uses up to eight tokens in the same paragraph. A second count marker or square-bracketed reading stops the search. Results count comparisons rather than independent passages.

| Window | BB | BH outside the fifteen paragraphs |
| --- | ---: | ---: |
| Nearest decimal before | 2 / 9 | 0 / 5 |
| Nearest decimal after | 0 / 5 | 1 / 5 |
| Nearest spelled quantity before selected operand classes | 11 / 24 | 3 / 9 |
| Nearest spelled quantity after selected operand classes | 7 / 12 | 1 / 5 |

The five BH matches are the delivery of nine, the [eleven days](https://portlandiator.github.io/PI_browser/?id=BH01228&paragraph=2&lang=original), two explicit elevens in BH00132 ¶¶26 and 28 and [واحد explained by nineteen in BH00077](https://www.bahai.org/r/878453021). The earlier project had studied several of these texts. In the fifteen exposed controls the ordinary rule gets 7/15. Classifying everyday numeral words and replacing the title “Greatest Name” with Bahá gets 15/15 retrospectively. That latter rule also fits [BH00133 ¶21](https://portlandiator.github.io/PI_browser/?id=BH00133&paragraph=21&lang=original), where nine túmáns precede the title. A denomination, a date or the number being subtracted need not be the value of the word after عدد.

## Changing the scope after the first test

* The original parser chose مبارکهٴ, worth 269, in [BH01452 ¶5](https://portlandiator.github.io/PI_browser/?id=BH01452&paragraph=5&lang=original). Allowing the adjective between حرف and the letter name gives ه = 5. PI supplies 5. In [INBA 19 pp. 440–441](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=221) the phrase crosses the page. We could read the letter name but could not securely distinguish an additional 5. The correction has no second instance.
* Extending اسم to اسمنا changes just two cases, BH00132 ¶¶10 and 16. Both then take the value of بهاج, 11, instead of اسمنا, 152. The first motivated the extension. The second is within the same, previously examined work. There were no further changes in BB.
* The search for alif and lām found ten BB and two BH phrases. A simple immediate-predecessor model caught [BB00005 ¶1424](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1424&lang=original), where the article is included on المستغيث. It also bound two instructions to a verb and a conditional particle, and a prayer to اللهم. In BH both cues occur in [BH00132 ¶¶27 and 30](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=30&lang=original). Carrying the instruction forward on the same name for one more paragraph changes only two mentions of مستغيث in ¶31, giving 2,041 instead of 2,010. The [terminal difference of eleven](../constraints/commentary.md) agrees with 2,041. Applying the setting to everything would also change هو in ¶28 from 11 to 42, contradicting the passage. Both changed mentions refer to the same known example. They cannot establish a general memory length. The search also surfaced the explicit **exclusion** at ¶1151, leading to [the fifth figure](fifth.md).
* A local default of counting the written letters is fallible. The [Persian Bayán VI.7](../persian-bayan-vi-7.md) associates 95 with للّه, whereas the written sum is 65. The stated number resolves that case. We have no automatic rule that determines every such choice.

### Single-letter checks

The seven other proposed fives and sixes have no independently confirmed total in the checked local contexts. [BH02753 ¶25](https://www.bahai.org/r/463278228) and [BH00743 ¶10](https://www.bahai.org/r/571744404) retain letter wording in the Reference Library. The latter has ها there and هاء in PI. Compare [INBA 51 p. 161, foot](https://www.datocms-assets.com/74307/1663876254-inba_v051.pdf#page=164). [BH01174 ¶2](https://portlandiator.github.io/PI_browser/?id=BH01174&paragraph=2&lang=original) has associated recipients and several additional Tablets. [INBA 31 p. 82](https://www.datocms-assets.com/74307/1659043611-inba_v031.pdf#page=45), right side, does not settle how many copies belong in the initial group. In [BH00176 ¶14](https://portlandiator.github.io/PI_browser/?id=BH00176&paragraph=14&lang=original) nine is another limit. The linked [printed extract](https://bahai-library.com/bahailib/1731.pdf#page=190) is partial. [BH00037 ¶79](https://portlandiator.github.io/PI_browser/?id=BH00037&paragraph=79&lang=original), [BH00892 ¶3](https://portlandiator.github.io/PI_browser/?id=BH00892&paragraph=3&lang=original) and [BH01468 ¶6](https://portlandiator.github.io/PI_browser/?id=BH01468&paragraph=6&lang=original) mention dispatches without a secure total or an independently bounded list. We did not inspect the British Library originals. No inference of success from letter wording alone.

## Replay

Use the [pinned PI Browser data](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection), Python 3.9.6, NumPy 1.26.4 and SciPy 1.13.1. From this directory run

~~~sh
python3 -B replay_scope.py /path/to/PI_browser/data/collection
~~~

[The replay](replay_scope.py) rebuilds the normalized cache, checks the digest, runs boundary and arithmetic tests, and compares four files. [All positions](scope-positions.json.gz) are one-based within paragraphs. A bracketed expression is one boundary token. Numerals remain tokens. The end is inclusive. [Main results](scope-results.json), [follow-up checks](scope-checks.json) and [fifth-figure checks](fifth.json) retain separate stages. The latter two are generated by [scope_checks.py](scope_checks.py) and [fifth.py](fifth.py). Manual manuscript readings and assessments of what the numbers refer to are separate. No words have been extracted for a new reading.
