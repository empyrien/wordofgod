# Which words do the verbs determine?

**A striking partial parallel.** In a prayer of Bahá’u’lláh, eight of nine names have verbs made from the same root. The one expected form that is absent, استعلمت, does occur in a prayer of the Báb, after the same two written verbs. Here is the whole comparison, including the first point where it stops.

| Place in the [Fast prayer](https://portlandiator.github.io/PI_browser/?id=BH00154&paragraph=2&lang=original) | Name there | What Bahá’u’lláh wrote after الذي به | What the regular rule would give | [The Báb’s prayer](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=243&lang=original), items 11–14 |
|---:|---|---|---|---|
|6|الرحيم|استرحمت الممكنات|استرحمت|استرحمت|
|7|القادر|استقدرت الموجودات|استقدرت|استقدرت|
|8|العليم|**ظهرت** مظاهر علمك|**استعلمت**|**استعلمت**|
|9|الغالب|استغلبت كلمتك العليا|استغلبت|**استحطت**|

**Two written matches, a third reconstructed one, then a mismatch.** Reading through the last row by choosing a different next attribute would give up the test. No other known order was imposed on either prayer.

## Where to look

[Princeton Islamic Manuscripts, Third Series no. 3](https://catalog.princeton.edu/catalog/99131595489406421) contains the relevant part of the Báb’s *Book of Thirty Prayers*. [Folio 28r, left](https://iiif-cloud.princeton.edu/iiif/2/d1%2F84%2F81%2Fd1848177e35e43f8a7c8e37b1981b758%2Fintermediate_file/full/full/0/default.jpg) has the heading and the opening. [The rubric](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=239&lang=original) and [Phelps, vol. 23, p. 111](https://bahai-library.com/pdf/p/phelps_inventory_vol_23_The-Bab-Prayers-%281848-1850%29.pdf#page=126) identify prayer ten, of ṭāʾ, for the tenth year. [The first sentence](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=241&lang=original) specifies the eve of Friday. Nothing in these lines pairs it with the first day of the Fast.

[Folio 28v, right, lines 3–4](https://iiif-cloud.princeton.edu/iiif/2/67%2F5f%2Fb8%2F675fb8b2634a440fbe37bafb2d411f8c%2Fintermediate_file/full/full/0/default.jpg) reads, with normalized spacing,

> وبك استرحمت على كلّ شيء وبك استقدرت على كلّ شيء وبك استعلمت على كلّ شيء وبك استحطت على كلّ شيء

The first على is in the inventory. The next three are visible in the photograph but absent in the prepared text and in the typeset Arabic above. One opens line 4. That matters when counting words, though **none of the four verb spellings changes**. The next, fifteenth verb is overwritten or annotated. We retain استجبت in the inventory analysis and asked [what happens if the reading is wrong](thirty-near-plan.md). No second manuscript has been established for these lines. The inventory, its typed presentation and a scan of its apparent source cannot count as three independent witnesses. See the [catalogue entry](https://bahai-library.com/inventory/BB00011/) and [separate image and syntax readings](data/thirty-image-readers.csv).

The repeated structure is “through Thee … over all things.” Unpointed ـت can have different subjects. The first person fits the nearby supplication. In Bahá’u’lláh’s prayer there are explicit following subjects such as الممكنات and الموجودات. Identical strings do not guarantee identical grammar.

## Does the order carry across?

* [First test](litany-plan.md). We kept all clusters of three or more different words shaped استـ…ـت with starts at most 30 tokens apart. Among [52 clusters of the Báb](data/litany-clusters.csv), zero contained three distinct matches to the eight regular forms **as actually written**. Only this one did with the proposed ninth spelling included. There is no matching name in the preceding three positions of the hits in these 52 clusters. No run of immediate successor words can be longer than three.
* The [frozen score](data/litany-orders.csv) uses the longest rising sequence of first appearances anywhere in those clusters. In **60,480 out of 362,880** orders of the nine predicted verbs it is at least three. Holding the three shared forms fixed, one of their six possible orders is ascending. We noticed their adjacency afterwards. We cannot score it as if we had picked those exact three positions beforehand.
* [Simpler comparison](thirty-plan.md). In a 21-token window the exact three epithets in order occur only in the Fast prayer, and the three verb forms only in this prayer of the Báb. A broader search for the written strings رحم, قدر, علم, taking three consecutive hits of different kinds, gives [14 other occurrences in Bahá’u’lláh](data/thirty-usage.csv), 11 in the Báb outside this book, four in ‘Abdu’l-Bahá and seven in the two earlier collections. All six orders occur in Bahá’u’lláh. This is a spelling proxy, **not** Arabic root analysis. It misses even the long vowels of الرحيم and القادر. We counted exact names separately. In this prayer the next stem proxy is حط, in the Fast prayer it is غلب. [Every window](data/thirty-roots.csv) retains its form and coordinates.

## Inverting the rule before checking the other works

Given **only** a verb, can one choose a single name? Two panels of eight separate Opus 5.6 sessions saw 142 distinct spellings in mixed order without the source sequence. The [two frozen lists](data/thirty-epithets.csv) agree on 79 nonempty assignments. Shared answers are the primary test. Differences and abstentions leave gaps that cannot be crossed. [Session receipts](data/thirty-readers.csv) document the two panels. These repeat a model, not the expertise of sixteen distinct Arabic readers.

| Isolated verb | Both panels chose | In the Fast prayer |
|---|---|---|
|استرحمت|الرحمن|الرحيم|
|استقدرت|القدير|القادر|
|استعلمت|العليم|العليم, followed by ظهرت|

The first two pairs express related ideas with different words. The third succeeds only in the direction from the Báb’s verb to Bahá’u’lláh’s name.

[The rule](thirty-search.md) takes **consecutive** verbs and looks for those names one to ten positions apart, allowing one attached و. We exclude both motivating works and a donor's own family. The [target texts](data/thirty-panels.csv) include 11,660 Bahá’u’lláh records, 650 Báb records, 10,908 ‘Abdu’l-Bahá records, 299 earlier Arabic records and the 114 suras separately.

* Of the 25 verbs, 19 received a shared name. There are 14 eligible adjacent pairs. [Ten](data/thirty-doubles.csv) turned up in Bahá’u’lláh, in 207 places. The pair الرحمن القدير alone occurred 58 times within this spacing, and القدير العليم 43 times. **No triple at all** occurred for this sequence in any target, even using either panel alone. Two different pairs sharing a word do not make a chain.
* In the other 51 clusters [two starting points](data/thirty-matches.csv) led to three names. One led to [AB00904 ¶4](https://portlandiator.github.io/PI_browser/?id=AB00904&paragraph=4&lang=original). The other, in [BB00004 ¶¶617–618](https://portlandiator.github.io/PI_browser/?id=BB00004&paragraph=617&lang=original), led to القهّار، الملك، العزيز in [BH04394 ¶3](https://portlandiator.github.io/PI_browser/?id=BH04394&paragraph=3&lang=original) and [BH03067 ¶5](https://portlandiator.github.io/PI_browser/?id=BH03067&paragraph=5&lang=original). The following verb استقدمت split the panels between القديم and المقدّم. Neither individual rule produced four in a row. One panel alone adds another starting point, still just three.
* Among 9,999 within-cluster shuffles plus the observed order, the [fractions doing at least as well](data/thirty-search.csv) were 0.7158 for one starting point in Bahá’u’lláh and 0.6765 for two anywhere. For a maximum length of three anywhere the fraction was 0.9056. Each comparison includes the full search in that panel. These are overlapping tests.

For the two Bahá’u’lláh matches, the words immediately following the names are respectively **ثم يومئذ المختار** and **و العزيز المتعال**. One contains a name already in the matched sequence. Neither reaches the twelve consecutive words required to judge a new passage. Nothing here licenses joining the fragments.

## Check the result

Use Python 3.12, the [prepared original-language inventory](README.md#replay) in `RAW`, [Quran JSON 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) in `QURAN` and the [Tanzil project’s](https://tanzil.net/) Simple Clean 1.1 text in `SIMPLE`. We compared [this mirror](https://raw.githubusercontent.com/brainheart/quran-contabulate/master/source_text/tanzil/quran-simple-clean.txt) byte for byte. Its SHA-256 begins `228df2a717671aeb9d2ff573002bd28d`. The script checks the complete hash of the numbered lines, so a change to a site's header is immaterial. Keep the source text and its notice unchanged. No source corpus is included here. Set `OLDER` to the [two earlier Arabic collections](../nineteen-rivers/short.md) as in the [replay notes](README.md#replay).

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/invocation_frames.py" "$RAW" "$O" "$O/private"
python3 -B "$D/thirty.py" "$RAW" "$OLDER" "$QURAN" "$SIMPLE" "$O" "$O/private"
for f in thirty-roots thirty-usage thirty-names thirty-search thirty-matches thirty-panels thirty-doubles
do
    cmp "$D/data/$f.csv" "$O/$f.csv"
done
```

The first two tables, litany-clusters and litany-orders, replay with [the Fast prayer](first-fast.md#check-the-result). The later name search reuses those clusters and the frozen lexicons. The double counts implement the planned descriptive fallback and were added after the triple result.
