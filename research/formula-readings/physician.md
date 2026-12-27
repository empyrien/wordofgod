# A missing end of quotation in a letter to a physician

**Two long parallels meet inside a sentence-like stretch.** [The inventory transcription of BH00219 ¶18](https://portlandiator.github.io/PI_browser/?id=BH00219&paragraph=18&lang=original) has 174 normalized words. The first 100 occur in one published letter. The next 74 occur in another inventory letter, allowing for a word space and the spelling of one final vowel. Without seeing either parallel, a fresh Claude Code session put the break after word 100. The Codex reader heard a continuous voice.

The evidence identifies a change in **which passage we can follow elsewhere**. The history of the copy remains open. We found this while looking for a pair of Tablets being shipped together. That historical prediction failed. Nothing in the comparison licenses reading messages across the two letters.

## Where to put the break

| Evidence | Before | At the turn | After |
|---|---|---|---|
| [Published letter](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/129409934/1#973380569) | Words 268–367 of this paragraph | **انتهی** | The letter continues elsewhere, eventually closing on [3 Rabīʿ II 1298](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/129409934/1#598811489) |
| [BH00219 ¶18](https://portlandiator.github.io/PI_browser/?id=BH00219&paragraph=18&lang=original) | 1–100, ending و فی هذا الحین | No end marker here | 101–174, beginning وقتی از اوقات |
| [BH00200 ¶3](https://portlandiator.github.io/PI_browser/?id=BH00200&paragraph=3&lang=original) | Different words 1–23 | | 24–96, beginning with the same words |

Rough English sense of the join, with the missing word shown only where the published letter has it.

```text
Published     … as was mentioned before and at this moment. [End of quotation.]
BH00219       … as was mentioned before and at this moment. | On one occasion …
BH00200                                different opening … | On one occasion …
                                                           ↑
                                            after word 100 in BH00219 ¶18
```

“This moment” could flow into a reminiscence. The stronger clue is that the second announcement ends with the formula absent at the end of the first. D319 in the [answers](data/physician-cut-votes.csv) records exactly that reasoning. The first quotation is about reform and strife. The second announces a further utterance, this time about the Day.

* At the ordinary word setting the last 69 words agree exactly. The preceding five words count as four in BH00200, with این کلمه written together there. Ignoring spaces and removing the raised hamza U+0674 gives the same **275 letters** in both endings. [Program](physician_results.py) · [Paragraph counts](data/physician-passages.csv).
* Using **all** overlapping exact 12-word strings for the whole 2,666-word BH00219, the published text accounts for 1,377 words from ¶2 through ¶18.100. BH00200 accounts for a different 1,000 words from ¶18.106 through ¶27. Among 11,660 other inventory files, BH00200 has 824 matching starting positions and no other has more than four. The published version, added separately, has 1,047. These positions strongly overlap one another. [All matches](data/physician-matches.csv) · [Continuous runs](data/physician-runs.csv).
* [Earlier work](../order-clues/official.md) had matched published material and [the family assignments](../after-nineteen/stream/coordinates.csv) already grouped BH00219 with BH00200. The specific junction and missing end marker are what this exercise adds to our record. No claim of historical priority.

### What a reader saw

We knew the location. Under the [control plan](physician-cut-plan.md) we hid it among 12 other 174-word samples from works using the voice of the servant. Six were artificial joins. Six were single stretches. The readers saw the language and an arbitrary ID, with neither the sources nor the cut positions. Each was asked for a single best boundary or none. [Sampling and prompt](physician_cut.py) · [Fingerprint list](data/physician-cut-cards.csv) · [Answers before the key](https://github.com/empyrien/wordofgod/blob/b11f2959/research/formula-readings/data/physician-cut-votes.csv) · [Key](data/physician-cut-key.csv).

| Reading | Six artificial joins, exact | Six intact samples left intact | Historical D319 |
|---|---:|---:|---|
| Claude Code, separate prompts | 6 | 6 | After 100 |
| Codex readers | 4 | 6 | No break |

Allowing three words of error changes no result. An independent algorithm with both sets of parallels left six possible cuts, **100 through 105**, until the spelling was checked. The single historical example was selected because of its known change of parallel. The 12 controls do not establish a population rate.

## What the dates actually establish

[The original prediction](physician-plan.md) required a reply to or from the physician, an instruction to send two things together or release a hold, a route through Muḥammad Muṣṭafá Baghdádí and a date after 23 Rabīʿ I through the end of Jumādā I 1298. [Reading plan](physician-reading-plan.md) · [Masked results](physician-votes.md) · [First date check](physician-date.md) · [Next-day test](physician-day-plan.md).

| Day in 1298 AH | What we can check | What is missing |
|---|---|---|
| 23 Rabīʿ I | [BH01319 ¶¶8–9](https://portlandiator.github.io/PI_browser/?id=BH01319&paragraph=9&lang=original), T2244. Hold an item until a reply involving the physician arrives, so the two can go together. Both readers found it. | The exact first item and the subsequent delivery. |
| 3 Rabīʿ II | The [published letter](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/129409934/1#198207345) acknowledges a letter dated 20 Dhū’l-Ḥijja and explains a delay. It mentions [the recipient’s son Jalálu’d-Dín](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/129409934/1#478325449). This dated ending is absent in BH00219. | The route and joint dispatch. The date, nine or ten days after the hold, came to light in a different witness. |
| 8 Jumādā II | [BH01745](https://portlandiator.github.io/PI_browser/?id=BH01745&paragraph=7&lang=original) on the same route, with day and year in ¶11 despite a catalog question mark. The physician objected to the word *wisdom*. | Too late. No corresponding release. |
| 2 Ramaḍān | [BH01992 ¶3](https://portlandiator.github.io/PI_browser/?id=BH01992&paragraph=3&lang=original), T2038, and [BH00219 ¶¶19, 28–29](https://portlandiator.github.io/PI_browser/?id=BH00219&paragraph=19&lang=original), T2210. These alone have this exact catalog day. The transcriptions also contain it. The first is to Baghdádí. The other addresses a physician and names his son Jalálu’d-Dín. | Neither identifies the other as its enclosure. The date in the latter may belong to the closing section. |
| 3 Ramaḍān | [BH00200](https://portlandiator.github.io/PI_browser/?id=BH00200&paragraph=5&lang=original), catalogued like BH00219 for Ḥájí Muḥammad Ḥusayn Ṭabíb. It acknowledges a letter dated **11 Jumādā I** and sends greetings to Jalálu’d-Dín. | The available text ends with an ellipsis. No independent date, “yesterday”, named Baghdádí or instruction to pair these two. |

In T2038 the answer concerns the physician’s letter transmitted through the addressee. Both first readers took ارسلت as “I sent”. A further Claude reading noticed it could still be governed by لو, “I would have sent”. The following **two Tablets** are the object of giving glad tidings. They are not explicitly the objects of sending. Even a definite dispatch would leave the proposed pairing unsupported.

### A weaker clue about the people

[The earlier account](https://portlandiator.github.io/PI_browser/?id=BH01745&paragraph=4&lang=original) says Aḥmad composed something the servant recited. [BH00219 ¶23](https://portlandiator.github.io/PI_browser/?id=BH00219&paragraph=23&lang=original) and [BH00200 ¶11](https://portlandiator.github.io/PI_browser/?id=BH00200&paragraph=11&lang=original) use alif and ḥāʾ in place of a name in a similar account. In the full inventory, the exact normalized phrase من سمي باحمد occurs 15 times and من سمي بالالف و الحاء three times. Requiring انشد within 60 words of the first word in either direction leaves just those three passages, **two** after collapsing the parallel accounts. [All 18 locations](data/physician-recital.csv). The 60-word check is exploratory. Different compositions or different people remain possible. The complaint about wisdom also has a plausible context in the [explanation for delayed mail in BH00219](https://portlandiator.github.io/PI_browser/?id=BH00219&paragraph=25&lang=original), repeated in [BH00200](https://portlandiator.github.io/PI_browser/?id=BH00200&paragraph=13&lang=original). These connections help identify a correspondence. They give no instruction for its order.

## What could change the reading?

One letter can incorporate passages from earlier letters. See e.g. the [explicit re-use in a Khádim letter of 11 Rabīʿ I 1298](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668668/1), including material introduced as a reply to a friend. A shift of voice in such correspondence is insufficient to distinguish who composed or dictated the respective parts.

The [short INBA 66 excerpt, p. 212](https://afnanlibrary.org/d/inba_v066/?page=215) ends in ¶3. The short prints listed as [LHKM3](http://reference.bahai.org/fa/t/b/LH3/lh3-377.html) and [AYI2](http://reference.bahai.org/fa/t/b/AI2/ai2-76.html) also stop well before the junction. The [French library entry, Supplément persan 1753, ff. 124–126](https://gallica.bnf.fr/ark:/12148/btv1b84470396/f133.image) did not yield a usable view here. The inventory lists Or 15704.115 for BH00200. The two crucial checks are whether a manuscript of BH00219 actually makes this transition and what precedes and follows the surviving part of BH00200. Without those checks we cannot place the join at composition, copying, excerpting or transcription.

## Coverage and reproduction

The [catalog screen](data/physician-records.csv) retains 494 records meeting at least one inclusion rule. The population was 11,838 five-digit BH entries. The separate BHU class (69) was outside it. There were 11,661 files, three without normalized words.

* **43** catalog entries in the interval, all with texts, none on the route. **168** less exact dates overlap, seven without texts. The only possible one for the recipient, [BH03178](https://portlandiator.github.io/PI_browser/?id=BH03178&paragraph=5&lang=original), ends 27 Shawwāl without a year. The parser put 3,092 entries outside its recognized AH date forms. A classification of this kind cannot rule out an undated communication.
* **57** texts contained the explicit digits for 1298. The narrower raw month-and-year search, including abbreviated 98 near the month, flagged 16. Of the nine outside the interval, [BH00089 ¶33](https://portlandiator.github.io/PI_browser/?id=BH00089&paragraph=33&lang=original) is a real correction. Its catalog month 06 conflicts with [19 Jumādā I in the letter and other witnesses](postal.md). Already screened as T2110, for Ibn-i-Abhar and others, it reports a partial mailing. Both readers gave NNN. BH02045 gives 4 Rajab, BH11650 Dhū’l-Ḥijja. None rescues the proposed pair. The additional published date for BH00219 is a separate witness, outside these inventory date counts.
* **63** recipients beginning “Muhammad Mustafa Baghdadi”, one missing file. The broader automated recipient flag includes his wife BH07911 too, outside the interval and without a card. The 47 Or 15727b records include 11 around 301–341, two missing there. These are recorded locations, with large gaps. The search cannot establish the physical neighbors. [BH00901](https://portlandiator.github.io/PI_browser/?id=BH00901&paragraph=13&lang=original), T2024, is an earlier same-route control whose full letter has both 669 and the presentation formula. No such dated control was available inside the window.
* [6,044 title strings](data/physician-sites.csv) in 3,811 works include 5,753 occurrences containing حکیم, often a divine epithet, 182 طبیب, 108 اطبا, one دکتر. The [key](data/physician-key.csv) identifies 209 combined candidate excerpts in 191 works and 36 further route controls. The two sets of judgments agreed on all three questions for 226 of 245. Neither gave yes on the two required questions in any one card. A pair described only by pronouns, by unusual titles or at a greater distance can be missed. The [published-paragraph challenge](source-shift.md) assesses a different risk, that incomplete coverage of familiar texts can itself create the appearance of a join.

Use the pinned [collection](../partial-inventory/README.md), RAW in the [common instructions](README.md), and the Persian additional Tablets XHTML from [the published comparison](heading.md). Human-readable results use one-based paragraph and word coordinates. Keep the generated full excerpts private. The original readers’ ratings are inputs to the replay.

```bash
D=research/formula-readings
TMPDIR_STUDY=$(mktemp -d)
OUT="$TMPDIR_STUDY/results"
mkdir "$OUT"
cp "$D"/data/physician-{votes,cut-votes}.csv "$OUT"
python3 -B "$D/physician.py" "$COLLECTION" "$TMPDIR_STUDY/routes"
cp "$TMPDIR_STUDY/routes/physician-cards.csv" "$OUT"
python3 -B "$D/physician_cut.py" "$COLLECTION" "$RAW" "$TMPDIR_STUDY/cuts"
for part in cards key
do
    cp "$TMPDIR_STUDY/cuts/cut-$part.csv" "$OUT/physician-cut-$part.csv"
done
python3 -B "$D/physician_overlap.py" "$COLLECTION" "$BRL" "$OUT"
python3 -B "$D/physician_results.py" "$COLLECTION" "$BRL" "$TMPDIR_STUDY/routes" "$OUT"
for f in "$OUT"/physician-*.csv
do
    cmp "$f" "$D/data/$(basename "$f")" || exit 1
done
```
