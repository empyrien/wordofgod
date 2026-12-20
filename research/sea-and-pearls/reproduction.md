# Reproducing the comparisons

[Findings](README.md) · [Sea](sea.md) · [Stars](stars.md) · [Wisdom](wisdom.md) · [Sun](sun.md)

## Check the saved results

From research/sea-and-pearls in a checkout, run

~~~sh
python3 -B audit.py
~~~

The [audit](audit.py) uses only the standard library and local tables. It parses every JSON and checks the column counts of 24 CSV files with 47,504 data rows. It verifies the three abjad values by an explicit second mapping, both mirror references, the wisdom results, date pairs, address decisions and six directed counts. It enumerates the matched rhyme distribution by counting allocations of the right-hand term using integers. The study script allocates the left-hand indicator using rational probabilities. Both recover 593/1152. This checks the computations on the extracted rows. It cannot check a transcription or settle authorship.

## Rebuild from source texts

The reference run used Python 3.12.14 and NumPy 2.3.5. Keep the sibling directories from the repository in place. On a system supporting symlinks, supply these five directories locally. The analysis does not download anything.

| Option | Contents |
|---|---|
| --volumes | The fourteen Arabic and Persian [Reference Library XHTML files](../alignments/volumes.json). Use each manifest key followed by .xhtml and check the indicated hash. |
| --collection | [PI Browser, c6ce6b9](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection). Use metadata.tar and the sixteen originals archives in the [snapshot](../partial-inventory/snapshot.json). |
| --updated | A separate directory with the same layout at [3d000ce](https://github.com/portlandiator/PI_browser/tree/3d000ce1471d5a85b8904fcece5e9aa2d7994618/data/collection). [Hashes](new-inventory.json). |
| --school | DOCX files under the basenames in the [Shaykh Aḥmad and Siyyid Káẓim source list](../points-and-direction/school-sources.json). See [the reader](../points-and-direction/school.py) for validation of potentially repackaged DOCX files. |
| --history | The five older Arabic texts under the URL basenames in the [source manifest](../points-and-direction/earlier.json). |

After setting the shell variables to the local directories, run from research/sea-and-pearls

~~~sh
python3 -B replay.py \
  --volumes "$VOLUMES" --collection "$COLLECTION" \
  --school "$SCHOOL" --history "$HISTORY" --updated "$UPDATED"
~~~

[Replay](replay.py) copies the scripts and the new inventory manifest into a fresh temporary directory. It links the sibling readers, runs fifteen stages in order, and reports missing, extra or different files. The verified run returned **39 byte-identical outputs** in about 147 seconds followed by a passing independent audit. Those outputs are 24 CSV and 15 JSON files. The additional JSON manifest is an input. No PDFs are needed to run the analysis. Separate page checks are linked in the research notes.

## Inputs and scope

The [source search](references.py) spans 30,207,560 normalized tokens, counting the following panels separately. This is a sum of file sizes in words, including overlapping works. It does not represent that many independent words or a complete corpus of the Writings. English did not enter the prediction or arithmetic.

| Label | Source | Tokens |
|---|---|---:|
| BRL | 14 Bahá’í Reference Library volumes | 1,289,086 |
| BB | 651 inventory records of the Báb | 1,639,718 |
| BH | 11,661 inventory records of Bahá’u’lláh | 4,516,454 |
| AB | 10,902 records of ‘Abdu’l-Bahá with normalized text | 2,104,236 |
| SA | Shaykh Aḥmad | 1,952,797 |
| SK | Siyyid Káẓim | 2,429,979 |
| ET | Five older Arabic works | 16,275,290 |

The last three panels are reference searches only. The [index](references.csv) flags candidate readings, including words within twelve positions of a marker. A flag is not a statement that the source equates two things. Examine the original context. Longer or differently spelled references can be missed. [Totals](references.json)

Use PI IDs for inventory records. The following paragraph and token coordinates are one-based within the specified release and the [project normalization](../blind/predict.py). Keep the words in reading order. Some scripts mark the start of a frame, others the target noun. For the wisdom table the position is الحكمة. In the sun tables it is the first endpoint. Article and consonant counts are specified in [the sun report](sun.md). We used the available public originals and omitted withheld texts. In the archive revision check there are 10,908 AB archives by ID, of which six yield no normalized words. A source, a copy, a catalog record, a paragraph and a work are different units of evidence.

## Sequence of decisions

The commits below record the order in which hypotheses and results were saved locally. Pushing groups of commits later is not equivalent to public preregistration. The whole collection had been used previously. The tests typically set aside the specific material that inspired a prediction. Diagnostic counts after seeing a result have no claim to independence.

| Earlier decision or observation | Implementation and output |
|---|---|
| ce08aeb · [Into or from the sea](plan.md) | [compare.py](compare.py), [pairs](pairs.csv), [counts](counts.json) |
| b892aeb · [The two complements and a date](exchange-plan.md) | [exchange.py](exchange.py), [frames](frames.csv), [pivots](pivots.csv), [results](exchange.json) |
| 3ba5ed3 · [Different words outside the source volume](other-words-plan.md) | [other_words.py](other_words.py), [pairs](other-pairs.csv), [followers](other-followers.csv), [results](other-words.json) |
| f0696ea · [Sky](sky-plan.md), then 557b378 · [blessing after the failed conjunction](blessing-plan.md) | [sky.py](sky.py), [sky cases](sky.csv), [word pairs](two-words.csv), [reciprocals](reciprocals.csv), [results](sky.json) |
| 41c2fe8 · [Six directions and actual endings](stars-plan.md) | [stars.py](stars.py), [enumeration](triangles.py), [sites](stars.csv), [results](stars.json) |
| e609491 · [Wisdom](wisdom-plan.md) | [wisdom.py](wisdom.py), [predictions](wisdom.csv), [results](wisdom.json) |
| e9bb60c · [Other nouns and opposite direction](transfer-plan.md) | [transfer.py](transfer.py), [cases](transfer.csv), [results](transfer.json) |
| 47d4360 · [Arithmetic after observing the pair](sun-plan.md) | [sun.py](sun.py), [weights](sun_weights.py), [types](sun-types.csv), [words](sun-words.csv), [predictions](sun-forecast.csv), [results](sun.json), [permutations](sun-weights.json) |
| d9688db · Source search, then f6165d3 · [Wider span and new bases](echo-plan.md) | [references.py](references.py), [echoes.py](echoes.py), [pairs](echo-pairs.csv), [markers](echo-markers.csv), [trials](echo-trials.csv), [hits](echo-hits.csv), [results](echo.json) |
| d997673 · [Rhyme and release comparison](rhyme-plan.md) | [rhyme.py](rhyme.py), [sites](rhyme-sites.csv), [results](rhyme.json), [editions.py](editions.py), [revisions](editions.json) |
| fc7fb2e · [Two complements](all-things-plan.md) | [all_things.py](all_things.py), [sites](complements.csv), [overlap](solar-all.csv), [results](all-things.json) |
| 3e53d3e · [Forms of address](address-plan.md) | [address.py](address.py), [decisions](address.csv), [plain form](plain-all.csv), [results](address.json) |

The small conditional tail for the wisdom contrast and the rank permutations concern different questions. Neither corrects for the full history of the project. The earlier missed predictions remain in the tables. No missing word was supplied by editorial conjecture and then counted as a success.
