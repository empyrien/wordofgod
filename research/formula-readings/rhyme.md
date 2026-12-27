# Which word follows العزيز?

In one of Bahá’u’lláh’s Tablets a warning ends

> إيّاك أن تمنعك شؤون الأوهام عن ربّك العزيز العلّام

The warning tells the reader not to let imaginings come between them and their Lord. **الأوهام** (*al-awhām*, imaginings) and **العلّام** (*al-ʿallām*, all-knowing) are connected by sound as well as a contrast of ideas. **العليم** would also express knowledge. It would change the sound.

[Original passage, BH08066 ¶3](https://portlandiator.github.io/PI_browser/?id=BH08066&paragraph=3&lang=original) · [Phelps, volume 51, p. 216](https://bahai-library.com/pdf/p/phelps_inventory_vol_51_Writings-of-Bahaullah-in-Akka-year-1290-A.H.-%281873-1874%29.pdf#page=237). Spelling normalized. The inventory identifies British Library Or 15730, locator 141b. We did not locate an accessible photograph of that page. The two presentations are related.

**The result.** Holding the preceding word العزيز fixed, an earlier word ending helps select between two names for knowledge. A second test chose between two names for forgiveness. A third pair gave no improvement. The effect is restricted to one particular context.

## A comparison anyone can make

Set this example and both [initiating prayers](thirty.md) aside. For each known ending covered in the table, hide the final name. Keep العزيز. Look back 2–6 tokens from the hidden word and find the nearest word of four or more letters with one of the two specified endings. Compare exact spelling, an imperfect proxy for pronunciation and clause boundaries.

| Earlier ending | Matching name after العزيز | Alternative | Matching share |
|---|---:|---:|---:|
|ـام|96 العلّام|16 العليم|96/112|
|ـيم|29 العليم|1 العلّام|29/30|
|ـار|10 الغفّار|1 الغفور|10/11|
|ـور|20 الغفور|1 الغفّار|20/21|

These are all qualifying positions in the Bahá’u’lláh inventory under this rule, including a doubtful passage discussed below. [Every position](data/end-votes.csv) · [Tables by adjoining word](data/rhyme-strata.csv). The task assumes that we know where a name goes, which two names are possible, and the preceding word.

## Was it really the sound?

With عن ربّك العزيز alone, an Opus 5.6 session chose العليم. With الأوهام present, a second chose العلّام. When المتوهّمين or أهل التسليم replaced the earlier word, two others chose العليم. A fifth received the original line without any named options and supplied العلّام. The [five readings](data/mercy-readers.csv) demonstrate the idea on a selected example. The model might recognize it. Two further sessions [independently suggested](data/rhyme-design-readers.csv) a new pair, الغفور and الغفّار. We [committed to that comparison](rhyme-plan.md) before looking up the counts.

How often does the earlier cue fix a wrong guess? For each test position use every **other** inventory family with eligible earlier cues. Choose the most common of the two names following the same predecessor. Now use the most common following that predecessor *and* that earlier ending. Keep the first choice if the cell is empty or tied. [Rule](rhyme-plan.md) · [Results](data/end-totals.csv).

| Two candidates after العزيز | Positions | Immediate word alone | Also using earlier ending | Corrections | New errors |
|---|---:|---:|---:|---:|---:|
|العليم / العلّام|142|97|**125**|29|1|
|الغفور / الغفّار|32|21|**30**|10|1|
|القدير / المقتدر|137|136|136|0|0|

The [third comparison](rhyme-check-plan.md) uses ـير versus ـدر. It is a weaker sound analogy, and one candidate is so common that there is little room for improvement. It showed no gain even using **all** preceding words (383/402 either way).

The gains are **very local**. Outside العزيز the scores for the first pair are 367/390 either way. For the second they are 101/124 either way. Removing training cases with the same complete six words on the left leaves both [overall scores](data/rhyme-scores.csv) unchanged.

## Manuscripts, successes and failures

* **A verified gain.** In [BH01436 ¶7](https://portlandiator.github.io/PI_browser/?id=BH01436&paragraph=7&lang=original) the context includes الاختيار before لله الواحد المقتدر العزيز الغفّار. The earlier ending selects الغفّار. [INBA 51, p. 432, line 5](https://afnanlibrary.org/d/inba_v051/?page=435) and [the published page, p. 261](https://reference.bahai.org/fa/t/b/LH3/images/261.gif) support this reading. There is a break before a Persian continuation.
* **A verified loss.** In [BH02472 ¶4](https://portlandiator.github.io/PI_browser/?id=BH02472&paragraph=4&lang=original) أنوار would point to الغفّار. The actual wording is أنوار وجه ربّكم العزيز الغفور. [INBA 19, p. 50, lines 2–3](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=28) and [INBA 32, p. 47, lines 8–9](https://www.datocms-assets.com/74307/1659043575-inba_v032.pdf#page=26) both give الغفور. These related copies confirm an ordinary counterexample.
* **A doubtful gain removed.** [BH06574 ¶2](https://portlandiator.github.io/PI_browser/?id=BH06574&paragraph=2&lang=original) has الكريم before لا إله إلّا أنت العزيز العليم. But the prayer in [INBA 51, p. 526, line 14](https://afnanlibrary.org/d/inba_v051/?page=529) ends at الكريم followed by a scribal mark. We cannot count its apparent success as confirmed in this witness. [Image checks](data/rhyme-images-readers.csv).
* **An informative error.** The earlier cue in [BH02620 ¶2](https://portlandiator.github.io/PI_browser/?id=BH02620&paragraph=2&lang=original) is العليم itself in the preceding material. It is a poor model of a fresh internal rhyme.

We reran the comparison **omitting BH06574**, excluding the two candidate names themselves as cues and requiring the cue in the same inventory paragraph. Knowledge went from **96 to 124 of 140**, forgiveness from **20 to 29 of 31**. Scoring just the first eligible instance per family gave **92 to 116 of 132** and **20 to 28 of 30**. A paragraph is editorial, and the photographs checked cannot certify the whole inventory. [Sensitivity counts](data/end-controls.csv)

The association persists even holding the **two preceding words** fixed. For knowledge, 54 positions in four groups where both the cue and answer vary give a one-sided conditional tail of 0.000000871. For forgiveness, 13 positions in two groups give 0.00190. With three preceding words fixed only 11 and three positions are informative (0.0139 and 0.333 respectively). [Conditional tables](data/end-sensitivity.csv) · [Implementation](rhyme.py). The test fixes the two margins of each group, then combines their exact hypergeometric distributions. Shared expressions, differences in genre and repeated passages can violate exchangeability within a group. These exploratory probabilities do not cover all searches in this project.

## What does not work

The unqualified [original rule](mercy-words.md), simply choosing by the nearest matching ending in the previous six words regardless of predecessor, **loses** to the commoner word. It answers correctly 381 times instead of 426 in 554 eligible cases for knowledge, and 117 instead of 135 in 169 for forgiveness. Only 554/7,066 and 169/3,044 positions were eligible. Looking to the right instead of the left also gave associations. With the immediate *following* word fixed and 2–6 positions ahead, the score rose by seven for knowledge and fell by two for forgiveness. The test samples different contexts in the two directions, so these are not paired comparisons. [All counts](data/rhyme-general.csv) · [Training checks](data/rhyme-scores.csv)

The nearest earlier ending did better than one 7–11 positions back in four cases for knowledge, worse in zero. Only 19 such comparisons were available overall in the stricter sample. For forgiveness there were just three pairs and all tied. These numbers do not establish the reach of a sound effect.

**Language test.** When the two predictors chose different words, we took the next word in the source, with no freedom to skip or rearrange. Across the three name pairs and all three authors, no single work had more than **one** such position. The earlier Arabic texts had at most two. The proposed twelve-word test could not run. [Lengths for every participating work](data/end-lengths.csv)

## Two different controls

In [24 new paired exercises](sound-controls-plan.md), each clause varied only in its last noun before وهو السميع or وهو الرقيب. Each version was shown twice in opposite answer orders across eight Opus 5.6 sessions. With السميع held fixed, the choice switched with the written ending in 36 of 48 comparisons and stayed العليم both times in twelve. With الرقيب it switched in all 48. The totals were identical in both answer orders. Omitting two ambiguous spellings left 32/44 and 44/44 switches. The [invented material](data/sound-controls.csv) is not scripture. These are responses from **one model** to an exercise whose pattern may be obvious to it. They cannot tell us what the author intended or how human readers would respond. [Raw choices](data/sound-ratings.csv) · [Switches](data/sound-switches.csv)

The [near return](thirty-near.md) that prompted this study also produced [a separate forecast](mercy-plan.md). Neither المحيط nor an encompassing verb occurred within 19 positions after العلّام. The alternative الغالب was absent too. The next name pair العليم الخبير falls outside the window. No fourth link.

If we allow [five groups of words](mercy-words.md) for mercy, power, knowledge, encompassing and response, the first three in this order return in **23** other Bahá’u’lláh inventory families. There are 25 occurrences, 24 different intervening spans, 12 preceding words and nine following ones. Twenty use exactly الرحمن، المقتدر، العليم. The other five orders of those three groups give 1, 6, 12, 3 and 4 families. Across the five groups the most common ordering by number of families with *any* consecutive triple is a tie at 30, orders 12345 and 51234. Both contain 123 and 234. Groups have very different frequencies and the order was suggested by earlier hits. This rank is not a discovery probability. **Zero** occurrences in any panel extend the proposed order to four. [All orders](data/mercy-orders.csv) · [Individual spans](data/rhyme-orders.csv) · [The actual words](data/mercy-hits.csv)

## Precedent

Bahá’u’lláh [explicitly mentions the form of verses](https://www.bahai.org/r/419313835) in explaining linguistic choices, then says لا نحبّ ان نذکر القافیة فی هذا المقام, roughly “We do not wish to mention rhyme in this connection.” That is a reason for caution about claiming an instruction. Vahid Behmardi [discusses rhyme and assonance in both authors](https://bahai-library.com/pdf/b/behmardi_stylistic_analysis.pdf#page=6), pp. 119–120. Daniel Azim Pschaida [analyzes sound and syllable count in the divine names of the Long Healing Prayer](https://journal.bahaistudies.ca/online/issue/download/75/15#page=104), p. 101. What we can add here is the specific two-choice measurement, its limits and examples on which it failed. We make no priority claim.

## Check the result

Use Python 3.12, the [prepared original-language inventory](README.md#replay) in `RAW`, [Quran JSON 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) in `QURAN` and the [Tanzil project’s](https://tanzil.net/) Simple Clean 1.1 text in `SIMPLE`. We compared [this mirror](https://raw.githubusercontent.com/brainheart/quran-contabulate/master/source_text/tanzil/quran-simple-clean.txt) byte for byte. Its SHA-256 begins `228df2a717671aeb9d2ff573002bd28d`. The script checks the complete hash of the numbered lines, so a change to a site's header is immaterial. Keep the source text and its notice unchanged. No source corpus is included here. Set `OLDER` to the [two earlier Arabic collections](../nineteen-rivers/short.md) as in the [replay notes](README.md#replay).

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/mercy.py" "$RAW" "$OLDER" "$QURAN" "$SIMPLE" "$O" "$O/private"
python3 -B "$D/rhyme.py" "$RAW" "$OLDER" "$QURAN" "$SIMPLE" "$O" "$O/private"
python3 -B "$D/rhyme_check.py" "$RAW" "$OLDER" "$QURAN" "$SIMPLE" "$O" "$O/private"
python3 -B "$D/sound_controls.py" "$O"
for f in mercy-next mercy-hits mercy-orders mercy-endings mercy-rhyme rhyme-general rhyme-other rhyme-exact rhyme-strata rhyme-scores rhyme-votes rhyme-three rhyme-orders end-sensitivity end-totals end-votes end-lengths end-controls sound-scores sound-switches
do
    cmp "$D/data/$f.csv" "$O/$f.csv"
done
```

The last command scores stored decisions rather than calling the model again. The scripts check agreement between the general experiment and both follow-ups before reporting their own results. Private context files are for checking the coordinates locally.
