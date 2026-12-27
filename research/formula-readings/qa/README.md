# Two places where Bahá’u’lláh goes back to an earlier chapter

The question here concerns which passages are being put together. The [preliminary plan](method.md) used two known quotations in the Sūriy-i-Ḥusayn to test whether another work places quotations in the same relative order, later chapter first. The result supplies a second example and several instructive counterexamples.

## What to look for

| Work and target paragraphs | Source paragraphs in the Báb's Qayyūm al-asmā’ | What connects them |
|---|---|---|
| [Sūriy-i-Ḥusayn](https://portlandiator.github.io/PI_browser/?id=BH00367&paragraph=14&lang=original) ¶¶14, 16 | [702](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=702&lang=original) then [648](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=648&lang=original) | The tree and the maiden are interpreted. The quotation about the maiden ends with a different description of a ruby. |
| [Lawḥ-i-Sarrāj](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=233&lang=original) ¶¶233, 234, 237 | [2,324](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=2324&lang=original) then [1,284](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1284&lang=original) then [1,210](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1210&lang=original) | A station above the Mount, ships carrying the people of Bahā’, and a youth. Bahá’u’lláh applies the images to His own time. |
| [Kitáb-i-Badí‘](https://portlandiator.github.io/PI_browser/?id=BH00004&paragraph=438&lang=original) ¶438 | [1,283–1,285](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1283&lang=original) | The text about the ships comes in a longer continuous quotation, in ordinary order. |
| [BH00135](https://portlandiator.github.io/PI_browser/?id=BH00135&paragraph=2&lang=original) ¶¶2, 9 | [69](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=69&lang=original) then [702](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=702&lang=original) | Two figures and hours, then the passage about the tree in an application to rejection. |

There are three distances here that can be confused. A paragraph in the reference inventory is a way to **find** a passage. It is neither a manuscript line nor necessarily a verse. Neither of the two descending examples tells the reader to count backwards. One ascending example is an extended quotation, so its consecutive parts do not constitute independent choices.

The two descending sequences have an unexpected point in common. The first changes an adjective describing a ruby. The second directly quotes another passage which uses that adjective with a ruby. [Check all the witnesses and the alternative explanations](../other-ruby.md).

## How often an apparent quotation was something else

Across 11,659 BH records with text we found 482 candidate alignments with the 2,904 source paragraphs. Two further BH records have no text. They cannot yield a match. [Candidate positions](out/hits.csv) · [Counts](out/counts.csv) · [All decisions](out/labels.csv).

* 424 alignments were exact, minimum eight normalized words. Another 58 had one change or a one-sided insertion, with at least four matched words on each side and nine overall. We did not allow joining across paragraph boundaries.
* After grouping on the two source paragraphs and target work, [454 distinct combinations](out/contexts.csv) remained. Of these 401 are ordinary formulas, 23 Qur’ánic and six traditional. Nine are distinctive quotations, fourteen have an explanatory setting or application, and one is a possible allusion. The last three groups represent 17 target records. A quotation can span more than one source paragraph. The application label includes rhetorical use, not just direct definitions.
* Even a rare eight-word match can be a conventional phrase. A five-word Qur’án check can miss script differences. The labels are judgments by the reviewing research agent, frozen in [adjudicate.py](adjudicate.py), open to revision on textual evidence. They are not a classifier that can assign a new case.
* Before review there were [1,599 pairs](out/pairs.csv) of alignments within two target paragraph breaks of one another, 814 descending and 785 ascending. The shared formulas and overlapping runs make it inappropriate to count them as independent observations. [Decisions on pairs](out/pair-judgments.csv) · [Earlier quotation search](../../bab-quoted/README.md) · [Comparison to that search](out/prior-comparison.csv).

The next test is whether a change in a quotation ever supplies enough information to lead to **specific further words**. Merely finding that two passages share an image will not answer it.

## Check the result

Use the [prepared inputs](../README.md#replay). Run from the repository root with Python 3.12.

```bash
D=research/formula-readings
O=$(mktemp -d)
mkdir -p "$O/qa" "$O/private"
python3 -B "$D/qa/qapairs.py" "$RAW" "$QURAN" "$O/qa" "$O/private"
python3 -B "$D/qa/adjudicate.py" "$O/qa"
python3 -B "$D/qa/prior_compare.py" "$O/qa" research/bab-quoted/quotations.csv
for f in hits.csv counts.csv pairs.csv contexts.csv labels.csv pair-judgments.csv prior-comparison.csv
do
    cmp "$D/qa/out/$f" "$O/qa/$f"
done
```
