# Reading across the two sevens

**No continuous new reading passed.** Seven pairs belong together by name in a printed table. We tested the different proposition that these pairs tell us which words to read. The order was unexceptional and the strongest several readings did not continue. The result concerns one precise reading method.

[Why the pairs are of interest](seven-pairs.md) · [Numbers, order and scoring](stage-pairs-plan.md) · [Separate language test](apart-plan.md) · [What to do with missing replies](apart-missing.md) · [Continuation test](stage-ending-plan.md)

## What a reader would actually do

Read word 10 of a work, then 1,001, then 11, then 1,010. Continue across the columns. Each number labels a row in the table. A name for the **same stage** of creation joins a number at left to a number at right. None of the 14 words is chosen because it sounds good.

| Pair | First word | Second word |
|---:|---:|---:|
| 1 | 10 | 1,001 |
| 2 | 11 | 1,010 |
| 3 | 100 | 1,011 |
| 4 | 101 | 1,100 |
| 5 | 110 | 1,101 |
| 6 | 111 | 1,110 |
| 7 | 1,000 | 1,111 |

The table gives **positions**, not the values of words in the new text. The test takes the words that occupy those positions. Pairs 6 and 7 were reserved for checking continuation. Software scored every order. No reviewer saw the reserve in making the opening judgments.

## Do word combinations favor this order?

In the inventory 1,001 records were long enough. After taking one member per family per author the test covered **696 works attributed to Bahá’u’lláh, 179 to the Báb and 94 to ‘Abdu’l-Bahá**. The [training sample](data/stage-training.csv) used words in neighboring positions from other short works. Higher scores mean more support for the proposed joins.

Of 5,040 possible orders, these many tied or beat the proposed one with all fourteen words, including the proposed order itself.

| Test in Bahá’u’lláh | Move whole pairs | Reassign the second column |
|---|---:|---:|
| All works together | 2,705 | 1,768 |
| Best reading anywhere | 2,829 | 2,129 |

The [short opening test](data/stage-orders.csv) also failed. Among [nine displacements](data/stage-shifts.csv) the stated starting point was second on the 695 comparable BH works. Moving all positions three words ahead did better. A second place in this small comparison does not overturn the full ordering result.

## Do the words make sense?

Even if a score trained on prose is poor at recognizing new language, readers should be able to follow the same thought. The primary selected set had four BH openings, two passages explicitly connected with the numbers, and two cases each from BB and AB. The eight displaced controls were **the best-scoring** four BH readings at each of −1 and +1. Nine passages of continuous Arabic or Persian tested recognition of ordinary language.

The twenty-way presentations had a flaw. Some alternatives kept five of the same words in fixed positions or preserved word pairs. A reviewer could identify the source **from how the foils were made**. We retained every panel ballot and re-presented the same 540 lines, once for meaning and once for syntax. Each prompt then contained at most one order of any ten-word set. The two arms could reject every line. We asked for the shared **span** of an intelligible thought in the order given. Two sessions of the same model do not substitute for two human scholars.

| Opening type | Both picked intended order in the panel | At least eight words supported by both in isolation | Alternatives also meeting that span test |
|---|---:|---:|---:|
| Numerical | 0 of 10 | 0 of 10 | 0 of 190 |
| Moved one position | 0 of 8 | 0 of 8 | 1 of 152 |
| Ordinary prose | 9 of 9 | 9 of 9 | 10 of 171 |

[Each panel](data/stage-outcomes.csv) · [All 540 isolated pairs](data/apart-line.csv) · [Group counts](data/apart-results.csv)

**What the false positive looked like.** Panel S12, option 20 begins لیطهّر شطر هوآء صمدانیّتک و عزّ کرسیّ العراق. The separated readers took this to mean roughly “so that he may purify the realm of the air of Thy eternity and the glory of the throne of Iraq.” Both twenty-way readers also chose this option, but their accounts of the grammar differed. It was a random permutation of a shifted reading. The next words **الضّدّ و** destabilize that gloss. The reserved **الأرض و فی ملکوت** did not settle it. Neither continuation reader accepted the original four. No claim about Iraq should be derived from these words.

The nearest thing among the ten numerical openings, S24, begins عالم باطن منقلب مشاهده نموده میشود. A Persian reader can make out a thought about beholding a transformation of the inner world. The next four words و بعنایت بأسی حقّ defeat a secure reading across the whole string. Both isolated reviewers marked it partial. Neither endorsed the continuation.

## Can we distinguish continuations?

For **eight of the nine** ordinary openings both sessions accepted the actual next four words. Three of those eight also passed with the first two words switched. **Only five** ordinary prose continuations won uniquely. This is a check on sensitivity. A failure cannot exclude every possible sentence. Both readers rejected the original endings for the two diagnostic negatives above. No proposed numerical opening reached this test by qualifying.

## Audit and limits

Claude Code, requested as Opus 5.6 at maximum effort, furnished the language judgments. These runs report only the requested model identifier. The [attempts file](data/stage-attempts.csv) retains input and stripped output digests. Three original panels and 18 single-order packets had service output-length errors. Their rows remain visible. We repeated each of the three panels once and split each failed isolation packet once. The one successful reply with no ballot is still missing. Restrict the separate readings to lines with both original responses and the corresponding key results above are 0/4, 0/5 and 7/7. Thus missing responses are not counted as rejections.

[Panel judgments](data/stage-readers.csv) · [Packet assignments](data/apart-map.csv) · [Language judgments](data/apart-readers.csv) · [End assignments](data/stage-endings.csv) · [End votes](data/ending-votes.csv) · [End checksums](data/ending-receipts.csv) · [End results](data/ending-results.csv)

## Check the result

Use Python 3.12 with the [prepared inventory](README.md#replay) in `RAW`. The output directory includes private excerpts for checking against the sources. Keep these local. Recorded model votes are inputs. No API or new model judgment is needed. Regenerate the positions, every presentation, checksums and results as follows.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/stage_pairs.py" "$RAW" "$O" "$O/text"
python3 -B "$D/apart.py" "$O/text" "$O" "$O/individual"
python3 -B "$D/score_stages.py" "$O"
python3 -B "$D/stage_endings.py" "$O/text" "$O" "$O/tails"
python3 -B "$D/score_endings.py" "$O"
for f in stage-blind stage-orders stage-positions stage-shifts stage-training apart-map apart-results apart-line stage-outcomes stage-endings ending-results
do
    cmp "$D/data/$f.csv" "$O/$f.csv"
done
```
