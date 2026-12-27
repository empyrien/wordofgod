# What follows the mountain?

The [Tablet beginning **هو العزيز المحبوب**](https://portlandiator.github.io/PI_browser/?id=BH01816&lang=original) stands out in one precise way. Where the [Qurʾān](https://quran.com/59/21) speaks of its descent upon a mountain, Bahá’u’lláh asks what would happen if even **one letter of the Bayān** descended on every mountain. The Báb’s [four verses in Persian Bayān III.8](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=459&lang=original) end with **العزيز المحبوب**. Those two words open the Tablet after **هو**. Is this a way of finding the earlier text from the opening alone?

**The test fails on other headings.** The individual literary parallel deserves attention in its own right. The [earlier comparison](../voice-and-mountain/mountain.md) already established the connection with Q 59 and another passage of the Báb. We checked three reproductions of the Tablet, [INBA 36, pp. 102–103](https://afnanlibrary.org/d/inba_v036/?page=103), [INBA 51, p. 319](https://afnanlibrary.org/d/inba_v051/?page=322) and [INBA 71, p. 267](https://afnanlibrary.org/d/inba_v071/?page=270). The first two names are real. **العزيز الحكيم** occurs much later, at inventory words 221–222. It does **not** immediately complete the mountain scene.

## What the example lets us check

[Plan](opening-pair-plan.md) · [Additional prediction](fourth-copy-plan.md) · [Paragraph markers](data/opening-markers.csv) · [Near pairs](data/opening-cooccur.csv)

Of the 11,661 BH entries, 2,461 begin with هو followed by two definite forms of four letters or more. Some have more names. Keeping the longest record per inventory family gives 2,411 of 11,419. Omitting standalone و here and throughout means these are normalized positions. The CSV coordinates refer back to the actual inventory words.

| Exact two words | Entries containing them | Occurrences | Family representatives containing them | Occurrences there | As an opening after هو |
|---|---:|---:|---:|---:|---:|
| العزيز المحبوب | 569 | 667 | 562 | 660 | 19 |
| العزيز الحكيم | 826 | 949 | 807 | 924 | 11 |

Both pairs occur in 62 records, 60 family representatives. Only BH01816 begins with the first and has the second later. Among all BH texts, it alone combines **لو نزل حرف من البيان**, **لرأيته خاشعاً**, and **له الأسماء الحسنى** within twelve intervening words of **يسبّح له**. The first expression contains two overlapping markers. Two other Tablets contain حرف من البيان. The phrases were chosen knowing this example, so none of these frequencies is a probability of discovering it by chance.

## The next words

The [two Bayāns](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=48&lang=original) give two distinct continuations. After a verb of **glorifying**, one reads a form of **سبحان … عمّا** and a plural verb. After a verb of **prostration**, one reads a clause ending in **العزيز المحبوب**. One [Claude Code reading](data/opening-readers.csv) proposed this relationship. A later one, given the Tablet only to **والأرضين** at the end of [¶2](https://portlandiator.github.io/PI_browser/?id=BH01816&paragraph=2&lang=original), chose the first continuation. I had read the text. This was only a test of a withheld ending for that reader.

[¶3](https://portlandiator.github.io/PI_browser/?id=BH01816&paragraph=3&lang=original) begins **إذاً فاسمع نداء الله** (“Then hear the call of God”). Neither expected ending immediately follows. In particular, the later **العزيز الحكيم** cannot be moved forward to make a match.

The strict word search misses both known two-part sequences. [Ignoring spacing](joined_acts.py) recovers them, with the Persian transcription also requiring **بسجد** as a recorded variant of **يسجد**. Among all 173 [neighboring pairs](data/acts-orders.csv) in the inclusive run, those two alone have both the prescribed preceding titles and the corresponding endings. The 173 come from 17 BB texts, with 139 in BB00003 alone. In BH, six glorifications and three prostrations in this particular grammatical form fall in nine different works. There is no pair to test in a single Tablet. That is a limitation on the comparison.

## Could unfamiliar headings work?

We excluded the motivating family and both known pairs. After removing longer and too-short openings, 1,419 works had 243 other headings. We used every matching Qurʾānic verse or BB paragraph ending and looked for a shared phrase of four words in the preceding and following hundred words. A direct repetition of the heading cannot score. Each target receives at most one vote. We permuted the two opening words together across comparable texts 19,999 times. Matching the first name as well is a harder check that often leaves no choice.

| Earlier source | Eligible BH targets | Actual hits | Expected under shuffle | Upper tail | Targets whose outcome could change | Also holding first name, tail |
|---|---:|---:|---:|---:|---:|---:|
| Qurʾān | 112 | 1 | 1.96 | .914 | 15 | 1.000, none could change |
| Báb | 213 | 4 | 4.14 | .617 | 64 | .686, ten could change |

Only eight heading types had an eligible Qurʾānic counterpart, and 27 had a BB counterpart. Sixteen Qurʾānic comparisons and 69 BB comparisons found a phrase under a *different* ending alone. One BB case involved both the actual and another ending. Two of the four BB successes use the same pair. The others include the familiar **الحمد لله رب العالمين** and a conventional prayer opening. The three distinct endings miss our minimum of five, quite apart from the statistics. The small number of informative choices makes the search insensitive to rare exceptions. It gives no general permission to select the next passage by its closing names.

[Sources](data/transfer-sources.csv) · [All headings](data/transfer-inventory.csv) · [Exclusions](data/transfer-omitted.csv) · [Comparisons](data/transfer-targets.csv) · [Shared groups](data/transfer-evidence.csv) · [Shuffle results](data/transfer-scores.csv)

## Check the result

Use Python 3.12, the [prepared original-language inventory](README.md#replay) in `RAW`, [Quran JSON 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) in `QURAN` and the [Tanzil project’s](https://tanzil.net/) Simple Clean 1.1 text in `SIMPLE`. We compared [this mirror](https://raw.githubusercontent.com/brainheart/quran-contabulate/master/source_text/tanzil/quran-simple-clean.txt) byte for byte. Its SHA-256 begins `228df2a717671aeb9d2ff573002bd28d`. The script checks the complete hash of the numbered lines, so a change to a site's header is immaterial. Keep the source text and its notice unchanged. No source corpus is included here.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/opening_pair.py" "$RAW" "$O"
python3 -B "$D/joined_acts.py" "$RAW" "$O" "$O/private"
python3 -B "$D/heading_transfer.py" "$RAW" "$QURAN" "$SIMPLE" "$O" "$O/private"
for f in opening-markers opening-cooccur opening-pairs opening-works opening-acts opening-orders opening-joined acts-joined acts-orders transfer-omitted transfer-inventory transfer-targets transfer-sources transfer-evidence transfer-scores transfer-blocks transfer-chances transfer-dist
do
    cmp "$D/data/$f.csv" "$O/$f.csv"
done
```

The private directory contains the supporting words for checking the alignments. The catalogue and scores in the repository contain coordinates or hashes. The editorial codes for the three reader responses are separate observations.
