# When a word leads to the next clause

The most striking sequence in this search is in [BH11719 ¶8](https://portlandiator.github.io/PI_browser/?id=BH11719&paragraph=8&lang=original). In a lament, each successive wish takes up the verb of the previous one. The speaker wishes he had never been born, then that, if born, he had never been nursed. The sequence continues through growing up, reaching maturity, receiving inspiration and disclosing mysteries. Read the words on the two sides of ما in successive clauses.

| Previous stage | Next stage |
| --- | --- |
| ولدت | رضعت |
| رضعت | ربيت |
| ربيت | بلغت |
| بلغت | الهمت |
| الهمت | بينت |

The second column becomes the first, one row lower. The succession of events gives the words their order. The construction predicts a word that the reader has just seen. It gives no way to predict the **new verb** in the next clause. This is a reading of the inventory transcription. Its link to NLAI BH1 p. 420, PDF 442, did not yield a verifiable scan here. We have no basis to claim priority for the observation.

## What we asked the computer to do

The [initial plan](plan.md) treats any exact sequence of one to four words as a possible recurring marker. Each occurrence has an immediate left and right neighbor. We looked for links from one occurrence to the next within 60 starts, testing both orientations, and requiring separate tokens with an intervening word between linked sides. A descriptive chain requires at least four occurrences and five distinct terms. A separate search takes a matched pair as the center, then moves outward one to five positions on each side to seek the same distinct words in opposite order. Each word has at least four letters. Both searches also ran with a single initial و removed on words of four or more letters. This can remove part of a root.

The [development set](development.json) comprises the Báb groups, the Seven Valleys group, and about half the other related groups selected by hash. No other group was used to choose the [forecast rule](continuations.md). Previous investigations used the whole collection.

| Search | Development | Remaining Bahá’u’lláh groups |
| --- | ---: | ---: |
| Inventory records | 6,492 | 5,820 |
| Normalized words | 3,991,044 | 2,164,933 |
| Marker streams with four or more occurrences | 486,757 | 202,688 |
| Chain rows | 89 | 4 |
| Potential reversal centers | 1,058,396 | 243,916 |
| Outward paths ending at five or more pairs | 9,394 | 6 |

Counts include spelling passes and overlapping rows. The longest chain has 18 occurrences around العالمين قل ان in [BB00004 ¶527](https://portlandiator.github.io/PI_browser/?id=BB00004&paragraph=527&lang=original), a succession of divine names related to the calendar. [BB00029 ¶4](https://portlandiator.github.io/PI_browser/?id=BB00029&paragraph=4&lang=original) repeats verbs on either side of ما. Other chains include genealogies. Only ten development chain rows, in five records, were from Bahá’u’lláh.

## Predicting a word at an exact position

We recorded [each proposed word](forecasts.json) after three linked occurrences or three matching pairs with constant steps. Answers had to be exact in the literal spelling pass. We required eight successes on distinct groups and proposed words, superiority to four alternatives and a one-sided paired sign test at .01 after adjustment for eight comparisons. One planned link rival duplicates another because the previous left endpoint is C. We kept the original penalty.

| Test | All proposals | Distinct target positions | First per group and proposed word | Strongest planned rival on retained rows |
| --- | ---: | ---: | ---: | ---: |
| Supply the next link | 3/11 | 11 | 2/8 | 0/8 |
| Reverse the direction | 0/10 | 9 | 0/7 | 2/7 reading forward |

The adjusted sign probabilities are all 1. The reversal test could never reach eight with these inputs. Its full [descriptive pass](remaining.json) found just six rows, all in [BH02150 ¶3](https://portlandiator.github.io/PI_browser/?id=BH02150&paragraph=3&lang=original), where names and sums of twenty-five tomans repeat. None of the five- or six-pair development paths was in a BH text.

**The local control explains every link success.** See [all answers](answers.json). At position 8,334 of [BH00012 ¶91](https://portlandiator.github.io/PI_browser/?id=BH00012&paragraph=91&lang=original) the construction is يدعون ما يدعون. In [BH01442 ¶11](https://portlandiator.github.io/PI_browser/?id=BH01442&paragraph=11&lang=original) the constructions are امر بعد امر and كتب بعد كتب. After scoring, we checked a simpler rule that copies the word two places back. It gets precisely the same three rows right and the same eight wrong. There is no gain here from tracing the entire chain.

## Why a count of thirteen failed

Most apparent reversals come from a single passage. A sequence that repeats every six words can be read backward within its cycle by jumping **forward five** positions each time. That alone generates many opposite orders. Of 9,394 paths, 7,872 have their left center in [BB00005 ¶1467](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1467&lang=original) and 997 in [BB00011 ¶317](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=317&lang=original). Only 83 reach six pairs and none goes further.

The inventory in the first case alternates ظهور مظهر نفسك with ثم ادلاء ظهوره and ends with the first unit. We predicted **13 and 12** respectively before reading the page. On [p. 419 of the Book of Five Modes](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj422.jpg), count the beginnings of each unit down the final seven lines. Include the instances crossing a line break. [Page 420](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj423.jpg) moves on.

| Unit | Starts by line | Total |
| --- | --- | ---: |
| First | 2, 3, 2, 2, 2, 2, 2 | 15 |
| Second | 2, 2, 2, 2, 2, 2, 2 | 14 |

An independent page reading yielded the same counts. [Ocean of Lights](https://oceanoflights.org/bab-japa-11-16-fa/) also has 15 and 14 after سكان خلق البيان. It might reproduce the same edition. The discrepancy leaves the author’s intended count open. We found no direction here to add six figures from the next paragraph to thirteen. The page check undercuts that proposed route to nineteen.

The distinction matters in light of [BH00132 ¶¶31–37](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=31&lang=original). The discussion there supplies a particular interpretation of nineteen stages in terms of years. It also cautions against assumptions about jafr associated with the Book of Temples. Neither statement specifies how to count this passage of the Book of Five Modes. The [partial INBA 33 reference](https://www.datocms-assets.com/74307/1659043536-inba_v033.pdf#page=3) did not establish those particular paragraphs on the page. Their wording here rests on the inventory.

## Reproduction

Run from the project root against the [pinned inventory](../partial-inventory/snapshot.json). The first four commands check the existing JSON by value. The last command computes the post hoc comparison. For any new test use a fresh set of questions. Both splits have been scored.

```
python3 research/word-chains/paths.py ../PI_browser/data/collection development
python3 research/word-chains/predict.py ../PI_browser/data/collection
python3 research/word-chains/compare.py ../PI_browser/data/collection
python3 research/word-chains/paths.py ../PI_browser/data/collection remaining
python3 research/word-chains/local.py ../PI_browser/data/collection
```

[Search](paths.py) rows give record, paragraph of first marker or left center, spelling pass, then marker size, orientation, positions, marker and terms for chains, or position pairs and terms for reversals. [Forecast](predict.py) rows give record, target, paragraph, type, two method parameters, starts, proposed word and alternatives. The [comparisons](compare.py) give eligible rows, rival hits, wins, losses and adjusted probability. The [additional check](local.py) also counts the inventory repetitions.

SHA-256 for pp. 419 and 420 respectively.

```
814bd6416ddaf8da8e9fa67efb362537367e22414619f4849c79f5b233095ba4
69da9ccfb39cbd6093c22109de4a8adc2ec530279f6338fe07ee46c6e2f3b6fd
```
