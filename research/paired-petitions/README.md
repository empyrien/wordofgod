# When a prayer repeats a word, how much can the repetition tell us?

**A disagreement between two halves can mark a missing line. A majority of three can hide it.** In the Báb's third prayer a noun appears in the first petition, a short sentence about it and a final petition. The first two agree throughout the digital text. Twice, the last one changes. Both changes are precisely where the [Princeton copy](https://iiif-cloud.princeton.edu/iiif/2/af%2Fb6%2F36%2Fafb636c4884f4173a4d6b6ea1fda6127%2Fintermediate_file/full/full/0/default.jpg) contains intervening text. The [earlier study](../letter-streams/six.md) already located the gaps. This check shows what different rules do with them.

| Digital row | First petition | Middle noun | Last petition | Majority | Initials kept in order |
|---|---|---|---|---|---|
| 1 | بفردانيتك | فردانيتك | بربانيتك | ف | ف ر |
| 11 | بملاكيتك | ملاكيتك | بعظاميتك | م | م ع |

Read the letter after the prefixed ب in each petition. At the first row, the page has an ending with ف and a new beginning with ر between the two preserved parts. The second gap crosses the transition from م to ع. The inventory has **17 apparent pairs**, the page 19. Demanding agreement, retaining disagreements or voting gives three different readings of [one digital paragraph](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=27&lang=original).

| Operation | Complete result before division into words |
|---|---|
| Read only matching ends, leaving each disagreement visible | □دحيقيومحك□دلقدوس |
| Vote across the first, middle and last attributes | فدحيقيومحكمدلقدوس |
| Use one initial for agreeing ends and both in order when they differ | فردحيقيومحكمعدلقدوس |

That last route recovers **فرد حي قيوم حكم عدل قدوس** with word breaks supplied by the known headings. We chose it after inspecting the two gaps. It will also insert letters in a complete text if two different attributes occur in one row. The [new manuscript check](manuscript.md) documents three uncertain initials, including an alternative that would alter the fourth name. The published text and the full context favor the familiar reading. The image alone is less decisive than our first report suggested.

[Seventeen rows with positions](development.csv) · [First plan](plan.md) · [Later illustration and its counterexamples](sensitivity.md) · [Full results](sensitivity.json)

## Do the same pairings recur in Bahá’u’lláh?

There was **no 19-row opportunity** to test an unknown reading in these records. We counted even isolated eligible endings, ignoring paragraph and composition boundaries for the upper bound within a file. No Bahá’u’lláh record had more than one. This limits the specific form of petition, leaving other literary structures open.

| Search | Records or volumes | Candidate endings with بـ | Candidate endings with من | Longest matched run using the same preposition |
|---|---:|---:|---:|---:|
| *Prayers and Meditations* | 1 | 0 | 0 | 0 |
| *Days of Remembrance* | 1 | 0 | 0 | 0 |
| Other Reference Library volumes of Bahá’u’lláh | 11 | 0 | 0 | 0 |
| *Selections from the Writings of the Báb* | 1 | 1 | 0 | 0 |
| Inventory · Bahá’u’lláh | 11,677 | 2 | 0 | 1 |
| Inventory · the Báb | 651 | 129 | 4 | 17 |

The apparent single pairs in [BH00531 ¶10](https://portlandiator.github.io/PI_browser/?id=BH00531&paragraph=10&lang=original) and [BH01357 ¶3](https://portlandiator.github.io/PI_browser/?id=BH01357&paragraph=3&lang=original) share the opening invocation of the [Dawn Supplication](https://www.mdpi.com/2077-1444/14/3/426). Both begin the relevant request **من بهائك بأبهاه** and end **ببهائك كله**. The initial ب in بهائك belongs to the noun. A literal detector can also count it as a prefix. Both apparent matches are therefore overgenerous for the same-preposition rule. What follows is different, a request concerning the adornment of the loved ones in one, steadfastness in the other.

The [earlier search for the endings alone](../nineteen/lights.md) had already identified the coverage problem. The new pairing adds a check on the grammar and on the updated files. The [per-file counts](counts.csv) include all official volumes and inventory records with at least one candidate anchor. [Aggregate totals](tallies.json) include zeroes. [Every matched block](blocks.csv) and [long masked frames](masked.json) show why no new passage went to readers. We made no test of intelligibility or statistical claim from the empty set. Archive counts are records, not independent works.

## What if the prayer changes its preposition?

Four prayers of the Báb have long runs of endings. In these, the first request commonly uses **من**, the second **بـ**. Their [abjad alphabet was already documented here](../nineteen/lights.md). Could one recover it from each prayer alone by voting across three positions in a line, with the expected letter withheld from the vote?

| Prayer | Earlier simple rule | Both ends agree | Three positions | Three positions allowing إذ, added later |
|---|---:|---:|---:|---:|
| [Red](https://portlandiator.github.io/PI_browser/?id=BB00227&paragraph=3&lang=original) | 27 | 21 | 25 | 26 |
| [Green](https://portlandiator.github.io/PI_browser/?id=BB00181&paragraph=2&lang=original) | 27 | 23 | 28 | 28 |
| [Yellow](https://portlandiator.github.io/PI_browser/?id=BB00212&paragraph=2&lang=original) | 27 | 1 | 26 | 28 |
| [White](https://portlandiator.github.io/PI_browser/?id=BB00254&paragraph=2&lang=original) | 28 | 25 | 28 | 28 |
| Correct out of 112 | **109** | **70** | **107** | **110** |

The planned vote made one error and left four gaps. In 104 of 108 emitted positions at least two agreeing readings were available and the agreeing spellings were identical. Only four positions contained different agreeing spellings, generally small spelling differences. Rotating the middle column by any of the other 27 offsets in each prayer cut the total correct to 70. This shows how strongly two instances of one word travel together. The [locked parser](three-plan.md) overlooked إذ before كل, hiding the first slot in 27 Yellow rows despite the connector being visible in the opening sample. The [follow-up](sensitivity.md) accepts it. Three more letters are correct, one gap and one incorrect letter remain. Folding the declared alif and yāʾ variants changed no score in the planned comparison.

**The important failure is in [Red ¶9](https://portlandiator.github.io/PI_browser/?id=BB00227&paragraph=9&lang=original).** The three written forms are **ذكائيتك · ذكائيتك · بزكائيتك**. The first two vote for ذ. The seventh letter in the ordering is ز, carried by the last word. Compare [Green ¶21](https://portlandiator.github.io/PI_browser/?id=BB00181&paragraph=21&lang=original), where a missing prefix misleads a fixed character count and the first two words recover ر. Keeping both letters wherever the ends differ also fails as a universal rule. In the follow-up there are 90 agreements, 19 rows with a missing end under the grammar and three disagreements. Differences can reflect ordinary variation, a parser error or a textual problem. A disagreement gives a reason to check the page.

[All 112 rows](three.csv) · [Scores, shifted controls and gaps](three.json) · [All follow-up readings](sensitivity.csv) · [Limits of the manuscript evidence](manuscript.md#the-four-light-prayers)

## Reproduction

Python 3.12 with assertions enabled and the standard library. Follow the [existing inventory and volume instructions](../when-four-hundred/reproduction.md). Use the two PI Browser data directories at the [base pin](../partial-inventory/snapshot.json) and [update pin](../sea-and-pearls/new-inventory.json) and the fourteen [XHTML files](../alignments/volumes.json). The scripts check hashes, read originals in place and write only the study outputs. Run here, setting BASE, UPDATE and BOOKS to those three directories.

```sh
python3 -B paired.py "$BASE" "$UPDATE" "$BOOKS" out
python3 -B three.py "$BASE" out
python3 -B sensitivity.py "$BASE" out
for file in out/*; do diff -u "$(basename "$file")" "$file"; done
```

[Pair screen](paired.py) · [Three positions](three.py) · [Connector and gaps](sensitivity.py). The unit of the search is an inventory ID or a library file. Paragraphs and words are indexed from one, before dropping anything from a row. The counts use the [inherited selection and exclusions](../when-four-hundred/corpus.py), including two omitted works, one omitted paragraph and the specified supplement. Digital text, hand readings, derivative publications and physical manuscripts have separate roles. All readings are provisional.
