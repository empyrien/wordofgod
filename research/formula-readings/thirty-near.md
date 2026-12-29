# One letter of latitude

[The exact test](thirty.md) gave no consecutive triple from the Báb’s Tenth Prayer. We [specified](thirty-near-plan.md) two different ways to be wrong by a little. One concerns a letter in the receiving text. The other concerns an actual mark in the manuscript of the source.

## One changed letter across the entire run

Keep an article, allow a prefixed و, and accept one added, dropped or replaced letter in **one** name. Leave every other word and the ten-position limit unchanged. These are [all the paths](data/near-paths.csv) for the main 25-verb trial with the two readers in agreement.

| Work | First place in the proposed list | Expected | Present | What changed |
|---|---:|---|---|---|
|[BH08398 ¶1](https://portlandiator.github.io/PI_browser/?id=BH08398&paragraph=1&lang=original)|11|القدير|القديم|power to antiquity|
|[BH08066 ¶3](https://portlandiator.github.io/PI_browser/?id=BH08066&paragraph=3&lang=original)|11|العليم|العلّام|knowledge retained|
|[BH00121 ¶43](https://portlandiator.github.io/PI_browser/?id=BH00121&paragraph=43&lang=original)|13|العليم|العميم|knowing to all-embracing|
|[AB03899 ¶4](https://portlandiator.github.io/PI_browser/?id=AB03899&paragraph=4&lang=original)|7|الجليل|الجلال|glorious to glory|

The first path has a change in the middle, the rest two exact neighbors. In the last, الجميل qualifies patience and العظيم qualifies the calamity. The name filter admits ordinary adjectives. The same caution applies to العميم, said of bounty.

Two different starts lead to a triple in Bahá’u’lláh and three overall. The equivalent or better [permutation fractions](data/near-litany.csv) were 0.3813 and 0.3554. The chance of reaching **at least three** somewhere in Bahá’u’lláh under these shuffles was 0.7360. For the other 51 clusters the corresponding three figures were 0.5838, 0.2084 and 0.9841. In no panel did an actual list reach four, including the two individual lexicons. Each shuffle includes the same opportunity to differ by one letter. Deliberately substituting the pair الرحيم القادر from the Fast prayer instead also gave [zero triples](data/near-pair.csv).

## One uncertain word in the source

On [Princeton f. 28v, line 4](https://iiif-cloud.princeton.edu/iiif/2/67%2F5f%2Fb8%2F675fb8b2634a440fbe37bafb2d411f8c%2Fintermediate_file/full/full/0/default.jpg) there is small writing over the word following the first four verbs discussed in [the earlier note](thirty.md). One reading sees استجليت below, possibly استجبت above. Another will not identify the replacement. [Two further language sessions](data/near-witness-readers.csv) both give المجيب from the latter reading. For the former, one abstains and one suggests المتجلي.

Give position 15 the benefit of **any** of the 88 names returned in either frozen list, one at a time. Of the alternative names, only العزيز and العظيم give a new triple in the shared list. Both are in [the same passage](https://portlandiator.github.io/PI_browser/?id=BH03516&paragraph=6&lang=original), which has العليم المحيط … العزيز العظيم. Neither has the needed verb behind it. Neither leads to four. The proposed المتجلي is outside the 88. We [checked it separately](data/near-extra.csv) and it gave no triple either.

[Doing this at every position](data/near-slots.csv) is a useful control. There are 62 changes producing a triple in Bahá’u’lláh, but none produces four. There **is** a four in [AB07074 ¶1](https://portlandiator.github.io/PI_browser/?id=AB07074&paragraph=1&lang=original) when we replace the *second* name, المستعان, with الكريم. The text contrasts our poverty, frailty and lowliness with pairs of attributes. The corresponding verb استعنت gives no reason at all to choose الكريم. We kept the [complete table](data/near-wild.csv), including that example, to show what unconstrained substitution buys.

## A question about real Arabic

Only the second Bahá’u’lláh return retains all three meanings. In the line containing شؤون الأوهام … العزيز العلّام, the ending of “vain imaginings” sounds like the intensive form for “all-knowing.” That suggests [a better experiment about word choice](rhyme.md). It is not evidence for changing the spelling to the forecast.

## Check the result

Use Python 3.12, the [prepared original-language inventory](README.md#replay) in `RAW`, [Quran JSON 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) in `QURAN` and the [Tanzil project’s](https://tanzil.net/) Simple Clean 1.1 text in `SIMPLE`. We compared [this mirror](https://raw.githubusercontent.com/brainheart/quran-contabulate/master/source_text/tanzil/quran-simple-clean.txt) byte for byte. Its SHA-256 begins `228df2a717671aeb9d2ff573002bd28d`. The script checks the complete hash of the numbered lines, so a change to a site's header is immaterial. Keep the source text and its notice unchanged. No source corpus is included here. Set `OLDER` to the [two earlier Arabic collections](../nineteen-rivers/short.md) as in the [replay notes](README.md#replay).

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/invocation_frames.py" "$RAW" "$O" "$O/private"
python3 -B "$D/thirty.py" "$RAW" "$OLDER" "$QURAN" "$SIMPLE" "$O" "$O/private"
python3 -B "$D/thirty_near.py" "$RAW" "$OLDER" "$QURAN" "$SIMPLE" "$O" "$O/private"
for f in near-litany near-paths near-slots near-wild near-pair near-extra
do
    cmp "$D/data/$f.csv" "$O/$f.csv"
done
```

The script independently recovers all the exact paths from the expanded index with edits disabled. The single-position table gives only changed positions that succeeded. It counts a run only when it touches the substituted position. Rows in that table are **alternatives tested**, not manuscript readings.
