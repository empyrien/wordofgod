# Nine invocations, and the one that changes the grammar

At the start of Bahá’u’lláh’s [prayer for the first day of the Fast](https://portlandiator.github.io/PI_browser/?id=BH00154&paragraph=2&lang=original), each name is followed by الذي به, roughly “through which.” In eight of the nine clauses, the first word that follows takes the root of the name and turns it into a verb. **The eighth clause keeps the root but puts it in a noun two words later.** This matters if we hope to read one part of a prayer from another.

| | Name | Verb from the name alone | What follows الذي به |
|---:|:---|:---|:---|
|1|الباقي|استبقت|استبقت مظاهر أمرك|
|2|الكافي|استكفت|استكفت مظاهر وحيك|
|3|المغني|استغنت|استغنت مشارق إلهامك|
|4|الدائم|استدامت|استدامت آيات ملكوتك …|
|5|الحكيم|استحكمت|استحكمت مكامن سلطنتك|
|6|الرحيم|استرحمت|استرحمت الممكنات|
|7|القادر|استقدرت|استقدرت الموجودات|
|**8**|**العليم**|**استعلمت**|**ظهرت مظاهر علمك** بين بريّتك|
|9|الغالب|استغلبت|استغلبت كلمتك العليا …|

Spelling lightly normalized for reading. In the eighth, the manifestations of knowledge **appeared** among creation. Substituting the regular verb could make them **seek information**. The actual sentence retains the echo of العليم in علمك and adds another echo in ظهرت مظاهر. There is a reason to preserve every word in the exception.

## The two different tests

1. **Predict the names in order.** The prayer already caught our attention because [¶22](https://portlandiator.github.io/PI_browser/?id=BH00154&paragraph=22&lang=original) has باقيا دائما قائما and [¶34](https://portlandiator.github.io/PI_browser/?id=BH00154&paragraph=34&lang=original) pairs جواهر and سواذج, both reminiscent of the [Tigris Tablet](two-lists.md). We had seen the opening through the start of the second invocation. We [committed](three-next-plan.md) to الدائم then القائم after الباقي. **Both wrong.** الدائم is fourth. Three [Opus 5.6 readings given parallels](data/invocation-order-readers.csv) made the same error. The opening alone prompted another wrong pair, but the suggestion to look for corresponding verbs was useful. These are separate sessions of one model, not independent scholars.
2. **Predict the verbs from the names.** After reading all nine, we [specified the form](invocation-verbs-plan.md) and supplied a mixed [bank of 18 isolated names](data/invocation-bank.csv) to two sessions. Both [gave the same 18 spellings](data/invocation-predicted.csv). The table shows why this is useful locally. Only [one of 362,880 assignments](data/litany-prediction.csv) of those nine predicted verbs to those nine names does as well. A reader already knows to pair the same roots. This count measures the rhetoric we chose after seeing it. It is **not a probability of concealed language**.

## Can we use it elsewhere?

The [first-name search](data/invocation-next.csv) found five works with باسمك الباقي. Two have two more openings within 140 positions. Neither produces the proposed order. The other has الأوّل then القادر. The [pair of exceptional nouns](data/invocation-jewels.csv) is also less distinctive than it looked. Within ten positions in either direction, there are 22 pairs of strings including those forms in the Bahá’u’lláh material, seven in the Báb, five in ‘Abdu’l-Bahá. Respectively 12, zero and one have the stricter spacing جواهر X و سواذج Y. These are occurrences, with affixes allowed.

The [narrow search](data/invocation-counts.csv) for باسمك or وباسمك plus a word and الذي به found 94 instances in 11,661 records of Bahá’u’lláh, none in 651 of the Báb or 10,908 of ‘Abdu’l-Bahá. Only the Fast prayer had three or more in succession with starts at most 30 tokens apart. In [85 other instances across 84 works](data/litany-groups.csv), **zero** had even the requisite verb shape. No other sustained series was available to replicate the nine.

We [relaxed the opening](invocation-wider-plan.md) to any word of at least five letters starting with ال followed by الذي به and a word. Of [1,523, 25 and 18 positions respectively](data/invocation-totals.csv), only these nine formed a series of four or more with at least three different lead words. There is no opportunity to test continuation on a second such series. Neither the words after the verbs nor the exceptions reached the twelve words per work required for our planned reading test in the narrow search. We did not join separate works to make a sentence.

## Checking the copies changed the question

* [INBA 48, p. 1, lines 4–8](https://afnanlibrary.org/d/inba_v048/?page=3) clearly gives the first four names in this order. [INBA 33, p. 91](https://www.datocms-assets.com/74307/1659043536-inba_v033.pdf#page=93) also supports the series including العليم. [INBA 38, p. 287](https://www.datocms-assets.com/74307/1659043383-inba_v038.pdf#page=289) is harder to read at the second name. Two readings favor الكافي, another tentatively read الكائن. The relevant leaves are absent from [INBA 92](https://afnanlibrary.org/d/inba_v092/). See the [image checks](data/invocation-images-readers.csv).
* [INBA 49, p. 151, lines 4–11](https://afnanlibrary.org/d/inba_v049/?page=153) has **eight** openings, **seven** written names. At the second, الكافي leads straight to استغنت مشارق إلهامك. Farther down, the opening before ظهرت مظاهر علمك has **no adjective**. The shorter reading is grammatical. Repeated الذي به makes a copying skip plausible at the first difference. It does not establish the history of either difference.
* [Adib Masumian’s provisional translation and source notes](https://adibmasumian.com/translations/bahaullah-prayer-first-day-of-fast/) identify the latter hand as Zaynu’l-Muqarrabín and prefer that copy in general. The translation renders all nine. A translation is no additional Arabic witness. No priority or autograph claim here.

The differences give us [a real test of restoring a name](supplying-name.md). The regular verb that *didn't* occur, استعلمت, also led to [a passage of the Báb](thirty.md). The second question there runs in reverse. Which name does a verb actually determine?

## Check the result

Use Python 3.12 with the [prepared inventory](README.md#replay) in `RAW`. The output directory includes private excerpts for checking against the sources. Keep these local.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/invocations.py" "$RAW" "$O" "$O/private"
python3 -B "$D/invocation_frames.py" "$RAW" "$O" "$O/private"
python3 -B "$D/score_litany.py" "$O" "$O/private"
for f in invocation-bank invocation-counts invocation-jewels invocation-next invocation-slots invocation-wide invocation-mix invocation-clusters invocation-totals litany-read litany-groups litany-prediction litany-clusters litany-orders
do
    cmp "$D/data/$f.csv" "$O/$f.csv"
done
```

The committed model responses and image judgments are fixed inputs or review notes, not regenerated by the replay. The last two tables in the comparison belong to [the cross-prayer test](litany-plan.md).
