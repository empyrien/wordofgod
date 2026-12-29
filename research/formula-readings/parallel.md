# Where the extra initial belongs

A passage of the Báb lists names on either side of a clause about sleep. In one copy, the initial **ب** comes before **م**. In another it follows **م**. A third has only the latter of the two words. All three continue with البديع. **None of the three orders gave us sustained language from the initials.** The manuscript variation is real at these locations. We have no basis for picking a preferred order by the sound of the result.

[Selection plan](parallel-plan.md) · [Page forecast](parallel-variant-plan.md) · [All positions](data/parallel-positions.csv) · [94 scores](data/parallel-scores.csv) · [Repeat with each order](data/parallel-variant.csv)

## Read the pages

The [pen example](pen.md) gives a reason to look at the initials of invocations. Here the names are in a **quotation**. The [tradition as printed in al-Kāfī](https://thaqalayn.com/ar/chapter/1/3/15) has البارئ twice. Once after الخالق among nine names before لا تأخذه سنة ولا نوم, then again in a longer list. In the manuscripts the individual spellings vary. Count the names, ignoring any attached conjunction and without counting the intervening clause.

| Source | In the longer list, in reading order | Names in that list |
|---|---|---:|
| [Princeton 4, spread 7](https://iiif-cloud.princeton.edu/iiif/2/32%2F59%2Fd1%2F3259d1f006fa40ef912be5bb653c0acd%2Fintermediate_file/full/full/0/default.jpg), left, lines 2–6 | المهيمن **والبارئ** المنشئ البديع | 26 |
| [Berlin 3655](https://content.staatsbibliothek-berlin.de/dc/1737970457-0011/full/full/0/default.jpg), lines 4–8 | المهيمن المنشئ **البا…** البديع | 26 |
| [INBA 6007C, scan 173](http://bluefin.live/wp-content/uploads/2023/05/INBA.6007C.pdf#page=173), left page | المهيمن المنشئ البديع | 25 |
| [BB00128 ¶14](https://portlandiator.github.io/PI_browser/?id=BB00128&paragraph=14&lang=original), words 128–152 | المهيمن المنشئ البديع | 25 |

We predicted only one of the Princeton and Berlin copies would retain a second occurrence. **Both have an extra word** starting in ب, with no doubt about the side of المنشئ on which it falls. A separate reader, Claude Code, had only the photographs and counted 9 then 26 in each of the two copies. It read البارى in Berlin. The final stroke could also be read like د and the attachment of the adjacent و is uncertain. The order of the initials does not depend on settling that reading. The exact identity of the word in Berlin remains less secure. See the [Princeton catalogue](https://catalog.princeton.edu/catalog/99131595489306421) and [Berlin record](http://resolver.staatsbibliothek-berlin.de/SBB0002E63E00000000).

The other two high scoring beginnings were [BB00014 ¶196](https://portlandiator.github.io/PI_browser/?id=BB00014&paragraph=196&lang=original), words 150–175, and [BB00023 ¶59](https://portlandiator.github.io/PI_browser/?id=BB00023&paragraph=59&lang=original), words 50–75. They give identical initials in the Princeton order. Check also [14, scan 191](https://www.datocms-assets.com/74307/1659038144-inba_v014.pdf#page=191), right lines 4–8, and [40 p. 129](https://www.datocms-assets.com/74307/1659043373-inba_v040.pdf#page=131), lines 9–13. These also have 26 and the earlier placement. The project had [already documented](../three-sources/README.md) the shared tradition. One quotation occurring three times gives one example.

## How we got there

[Claude's program](parallel_carrier.py) looks for series of words with similar visible prefixes, endings or internal vowels. The rule and letter position are fixed before we see a possible sentence. For example, in الملك القدوس الخالق it reads م ق خ after the article. No word need instruct the reader how to divide the result. We treated it as unspaced Arabic or Persian and used the [same quantitative reader](unspaced.md) on the original initials and on their rearrangements.

| Panel | Words in all paragraphs | Series of six or more | After shuffling words | Shuffle keeping each word's last two letters in place | Original series of 19 or more |
|---|---:|---:|---:|---:|---:|
| Báb | 1,610,670 | 523 | 0 | 361 | 92 |
| Bahá’u’lláh | 4,355,995 | 261 | 3 | 112 | 2 |

[Paragraph exclusions](data/parallel-size.csv) · [All lengths](data/parallel-length.csv). Only 72 long series survived the last-two-letter shuffle, and none the free shuffle. These are counts after a single rearrangement per paragraph. They tell us selection depends on ordinary word order and inflection. Replacing the proposed initials by ص left the selected positions intact in all 784 original series. That is a check on the selector, not a guarantee of independence.

The 94 long runs came from 21 work identifiers and gave 90 distinct strings. 59 came from BB00003 alone. 88 took initials after the article. The best opening had a shuffle fraction of 0.00330, above the required 0.05/94 ≈ 0.000532. **No opening passed.** No continuation even reached the separate 0.01 cutoff. For 40 of the 94, matching on word endings left too few distinct orders in one or both parts for the additional comparison. The only two long BH cases were BH00181 ¶22 and BH00283 ¶7. In the latter the continuation gave the lowest unconditioned tail fraction, 0.02105, after a weak beginning, 0.79720.

## Changing just this position

Hold every other word of BB00128 fixed. Run the original selector again on the paragraph. Insert the extra word before original word 143 or 144 according to the page. For all versions use the same 19,999 rearrangements per test with the original source label as seed, comparing the more favorable language in every trial. Keep the original burden of 94 for this sensitivity check. These variants were chosen after looking at the results and cannot earn a new claim.

| Order | Opening | Continuation | Opening when the final letter of each name stays fixed | Distinct matched tail orders |
|---|---:|---:|---:|---:|
| Typed and INBA, 25 | .00800 | .60605 | .01205 | 4 |
| Princeton, 26 | .00355 | .60605 | .00720 | 4 |
| Berlin, 26 | .00945 | .74830 | .02020 | 8 or 4 |

The 25 and 26-letter cuts put 15 and 16 letters in the opening. The Princeton and shorter texts leave the **same ten letters** for the continuation. The Berlin ordering changes that remainder. The two readings of the final stroke change the last-letter comparison but yield exactly the same initials and ordinary scores. The small difference between .00330 in the original copies and .00355 here is sampling variation from the source-specific seeds.

## Replay

Use the same prepared inventory as [the unspaced run](unspaced.md), with Python 3.12 and NumPy. Create a private directory first. Run in this directory.

```sh
python3 -B parallel_read.py "$RAW" data "$PRIVATE/parallel.csv"
python3 -B parallel_variant.py "$RAW" data
```

The first program checks the positive and negative artificial examples, records every source coordinate and writes full readings privately. The second verifies the original scores field by field and the identity of the Princeton initials with those in BB00014.
