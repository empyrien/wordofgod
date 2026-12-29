# Eleven words in the other copies

The [page comparison](pages.md) led to a short Arabic Tablet addressed to women. In the [inventory text of BH09524 ¶3](https://portlandiator.github.io/PI_browser/?id=BH09524&lang=original&paragraph=3) the imperative **افرحن** runs straight into **عن المكاره**. Compare the [printed page, item 118, first five lines](https://reference.bahai.org/fa/t/b/LH3/images/189.gif). The middle line below is the difference. Read each line from right to left.

<div dir="rtl" lang="ar">

يا إمائي أن افرحن<br>
<strong>بذكري ثم استقمن على حبي كذلك يأمركن صاحب الأديان لا تجزعن</strong><br>
عن المكاره

</div>

An approximate sense of the middle in context is “in My remembrance, then be steadfast in My love. Thus commands you the Lord of religions. Do not be dismayed…” The last words lead directly into the reference to hardships. Removing the middle loses both the object of rejoicing and the instruction governing hardships. This reading was already in print. The question was whether an apparent anomaly could locate *actual words* and how much a reader could recover without seeing the parallel.

## Where the words came from

We saw the longer reading in the two related copies [INBA 19, p. 58, top right](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=32) and [INBA 32, p. 54, right](https://www.datocms-assets.com/74307/1659043575-inba_v032.pdf#page=30). The last verb was difficult in the accompanying transcriptions. We [fixed all eleven words](page-clause-plan.md) before opening the next comparisons.

| Additional source | What to inspect |
|---|---|
| [INBA 23, p. 51a](https://www.datocms-assets.com/74307/1659043060-inba_v023.pdf#page=44) | Top left, first three lines. The middle is present. There is a separate repetition of thirteen closing words in the typed record. See BH09524 in the [earlier audit](../witness-additions/audit/review.tsv). |
| [INBA 51, p. 610, no. 595](https://www.datocms-assets.com/74307/1663876254-inba_v051.pdf#page=613) | The longer reading is present. Compare the hand at حبي with the typed جهي. |
| [Printed no. 151](https://bahai-library.com/bahailib/567.pdf#page=262) | The linked PDF has the eleven words on printed p. 223. Its running title says volume three. The inventory label says AQA5 no. 151, p. 208. Use the number and opening to identify the piece. |
| [LHKM 3, p. 189](https://reference.bahai.org/fa/t/b/LH3/lh3-187.html) | No. 118, under المذكور في الصحف الأولى. The printed reading agrees including the final negative and verb. |

This is agreement in wording under the [specified folding](clause.py). It does not imply four independent lines of descent or a verdict on an autograph. We have not changed the inventory. We verified the short text against [the public checkout at 3d000ce](https://github.com/portlandiator/PI_browser/tree/3d000ce1471d5a85b8904fcece5e9aa2d7994618). The study's metadata and original-d archives matched those at that revision byte for byte.

## Could we have put the words back without the other copies?

We searched 23,211 **other** text records, without requiring the word boundaries to agree. Neither the entire clause nor any of its eight consecutive four-word spans matched. One of its nine triples, ثم استقمن على, occurs in [BH00796 ¶10](https://portlandiator.github.io/PI_browser/?id=BH00796&lang=original&paragraph=10). No passage met even the search for the two outside anchors in order with up to 25 words intervening. This finding concerns the available texts, normalization and search only. [Locations](data/page-clause.csv) · [Counts](data/page-clause-counts.csv)

Two trials asked whether the shorter wording would itself alert a reader. The supervisor knew the target. The readers received Arabic passages with the source, answers and balance of conditions concealed. Prior exposure in training is possible. The second panel reused only the natural example, with fresh processes, a longer view and no mark at the join. The other items were sampled without selecting a topic. There were 27 eligible cuts for each artificial deletion in the second panel.

| Panel | Reader | Exact locations of eleven-word deletions | False alarms in untouched texts | Real difference in BH09524 | Full wording supplied at true breaks |
|---|---|---:|---:|---|---:|
| [Join specified](clause-reader-plan.md) | Claude Code | 6/7 | 0/8 | Flagged | 0/8 |
| [No mark](locate-reader-plan.md) | Claude Code | 10/11 | 1/12 | Exact | 0/12 |
| No mark | Codex | 8/11 | 1/12 | Exact | 0/12 |

Both unmarked readings met the stated location criterion. A uniformly random single choice among 27 cuts on each of eleven trials would reach ten or more exact hits about five times in 100 trillion, and eight or more about five times in ten billion. These are checks against a deliberately simple guessing comparison. Language models know grammar and familiar phrases. Such small probabilities say nothing about deliberate encoding. No reader recovered a complete missing span. On BH09524 the Codex suggestion included the first word and last two words. Claude suggested a negative construction with a different verb. [Inputs by position](data/page-locate.csv) · [Proposals, all guesses](data/page-open-answers.csv) · [All decisions](data/page-verdicts.csv) · [Totals](data/page-readers.csv)

## What both readers got wrong

**They supplied the same two words at a place we had left intact.** In L09, [BH08436 ¶2](https://portlandiator.github.io/PI_browser/?id=BH08436&paragraph=2&lang=original), both thought إليك و should follow the 44th word. Claude continued with العمل and Codex with الاستقامة. We [recorded the three predictions](common-flag-plan.md) before checking the witnesses. The [printed page, line 7](https://reference.bahai.org/fa/t/b/MMQ2/images/49.gif) has the shorter text too. No typed companion furnished a close whole-text match. Neither proposed completion has support here.

There is a revealing parallel. Only two inventory works contain both the three words on the left of the supposed gap and the six words on the right. They even occupy the same starting positions in their respective paragraphs.

| Location | Words 42–44 | Middle | Next six |
|---|---|---|---|
| BH08436 ¶2 | عبادك على التوجه | Empty | على ما أمرتهم به في كتابك |
| [BH02402 ¶4](https://portlandiator.github.io/PI_browser/?id=BH02402&paragraph=4&lang=original) | عبادك على التوجه | **إليك و** الانقطاع عن دونك و وفقهم على الأمانة و الديانة و | على ما أمرتهم به في كتابك |

The longer prayer asks for detachment and trustworthiness among other things. Compare the [left page of INBA 18, p. 396, lines 4–6](https://www.datocms-assets.com/74307/1659043719-inba_v018.pdf#page=199). Three of the seven other works sharing the first three words continue with the agreed pair. A familiar expression explains why two readers might expect those words. **Nothing here warrants inserting them in BH08436.** The positional coincidence was noticed after the comparison and has no independent statistical status. [Other contexts](data/page-flag-other.csv) · [Typed locations](data/page-flag-hands.csv) · [Whole-text checks](data/page-flag-whole.csv)

**They overlooked the same genuine cut.** In L15, [BH10527 ¶2](https://portlandiator.github.io/PI_browser/?id=BH10527&paragraph=2&lang=original), we removed words 14–24. The short form في كل حين و ترحمني can be parsed as a conjunction leading to “and Thou hast mercy on me.” The long form completes the common phrase حين و حان and then supplies a pair of parallel appeals. Removing the first appeal changes the reading while leaving plausible Arabic. Even two agreeing readers can miss a cut or supply the beginning of a different prayer.

## Replay

Use the [page test preparation](pages.md#replay). The reader inputs can be recreated locally. Reader outputs have been saved by item so the scoring is repeatable without a model account. Re-running a reader need not give the same answer.

```sh
python3 -B "$D/clause.py" "$RAW" "$OUT"
python3 -B "$D/clause_reader.py" "$RAW" "$OUT"
python3 -B "$D/locate_reader.py" "$RAW" "$OUT"
cp "$D/data/page-marked-answers.csv" "$D/data/page-open-answers.csv" "$OUT/"
python3 -B "$D/score_readers.py" "$RAW" "$OUT"
python3 -B "$D/common_flag.py" "$RAW" "$PREP" "$BIN/page_seek" "$OUT"
```
