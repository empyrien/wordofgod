# Can a description of three letters generate a whole sentence?

**Fourteen separate descriptions give three words. None supplies the next word.** The proposed reading required at least eight consecutive outputs with four distinct forms **in one work**. There is at most one accepted description per work. No decoding of a sentence was possible under the rule.

[Plan](enclosed-plan.md) · [Machine candidates](data/enclosed.csv) · [Less specific clues](data/enclosed-other.csv) · [Original reader labels](data/enclosed-review.csv) · [Related five test](five.md)

## What was actually read

The [program](enclosed.py) locates Arabic and Persian forms of “between” and examines the six preceding and six following inventory words. On one side it needs a named letter and on the other evidence for two instances of a named letter. It counts dual forms, two stated copies and repetitions. Read the proposed **outer + middle + outer** in that order. A single written character can stand for a letter name only with a cue. Many apparent matches are ordinary particles.

There were 8,008 possible locations in the Báb panel, 10,292 in Bahá’u’lláh and 3,445 in the comparison panel. The lexical test offered 36 analyses in 32 short contexts. Without catalogue metadata two readers (Codex and Claude Code) supplied the same labels in all 32. They rejected 14 and marked three inconclusive. Of the remaining 15, two belong to one sentence. The verdicts refer to the whole short context. E03 in [BB00067 ¶14](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=14&lang=original) says merely that the alif is between two. The complete specification is six positions later in E08. The clue visible in both excerpts is counted once, at E08. At E03 the mechanical candidate was itself wrong.

| Panel | Distinct qualifying sites | Reading | Arithmetic |
|---|---:|---|---|
| Báb inventory | 9 | باب, gate | 2 + 1 + 2 |
| Bahá’u’lláh | 4 | واو, the letter name wāw | 6 + 1 + 6 |
| Bahá’u’lláh | 1 | اقا, the spelling behind Áqá | 1 + 100 + 1 |
| Comparison | 0 | | |

These are **inventory records**, not independent witnesses or necessarily the author’s own words. They can quote predecessors. One has [uncertain attribution](../nineteen-rivers/six-prophets.md#whose-passage-is-this). The four wāw passages are [BH00415 ¶19](https://portlandiator.github.io/PI_browser/?id=BH00415&paragraph=19&lang=original), [BH00135 ¶7](https://portlandiator.github.io/PI_browser/?id=BH00135&paragraph=7&lang=original), [BH01252 ¶5](https://portlandiator.github.io/PI_browser/?id=BH01252&paragraph=5&lang=original) and [BH08161 ¶2](https://portlandiator.github.io/PI_browser/?id=BH08161&paragraph=2&lang=original). The first three explicitly bring in six. Compare [the already studied riddle](../two-men/protocol.md). A later “between two letters” in the first work is insufficient by itself. The [qāf address](qaf.md) has an unusually good internal check.

A weaker scan of 22 contexts referring to two like objects, letters or names gave three contextual readings of باب, nine uncertain and ten rejected by one reader. These form a separate panel. [BH08535 ¶2](https://portlandiator.github.io/PI_browser/?id=BH08535&paragraph=2&lang=original) explains two bāʾs and one alif **before** it mentions the two letters. This [known example](../order-clues/checks.md) shows exactly how the directional rule misses good descriptions. The inventory counts are lower bounds for this sort of language.

## Does “breaking” tell us which operation to perform?

The [second search](data/enclosed-kasr.csv) finds forms resembling k–s–r within 25 words of calculations or letters in the Báb panel. Seven contexts were given to the same two readers in shuffled order. Both classified two as bodily or figurative breaking (B), two as grammatical pronunciation (G), one as unrelated (X), one as a possible operation on letters (L), and one as fractional arithmetic (F). This is provisional interpretation. The last two deserve separate treatment.

* [BB00012 ¶71](https://portlandiator.github.io/PI_browser/?id=BB00012&paragraph=71&lang=original) places الكسر والازدياد, reduction or breaking and increase, near attention to a name and disconnected letters. See the [previous comparison of the witnesses](../masud/witnesses.md). The phrase alone does not specify a divisor or an operator on successive words.
* [BB00677 ¶28](https://portlandiator.github.io/PI_browser/?id=BB00677&paragraph=28&lang=original), immediately after an alphabet, has **وإن للحروف حروفا وللحساب كسر**. “Letters have letters, and reckoning has fractions” is one possible sense. Compare [Berlin 3655 f. 54r](https://content.staatsbibliothek-berlin.de/dc/1737970457-0111/full/full/0/default.jpg) and [54v, first line](https://content.staatsbibliothek-berlin.de/dc/1737970457-0112/full/full/0/default.jpg). Separate letter shapes in the manuscript caution against using the spacing of the digital line as an instruction.

Case numbers restart within each panel. The scripts reproduce the locations and the shuffled case mapping. The two readers' decisions are data, not algorithmic outputs. A dash rejects the reading, a question mark withholds judgment, and an empty second-reader field indicates that no such reading was requested. Use the [same prepared RAW as before](five.md#repeat-the-index).

```bash
D=research/formula-readings
OUT=$(mktemp -d)
mkdir "$OUT/private"
python3 -B "$D/enclosed.py" "$RAW" "$OUT" "$OUT/private"
python3 -B "$D/qaf.py" "$RAW" "$OUT"
for f in "$OUT"/enclosed*.csv "$OUT"/qaf*.csv
do
    cmp "$f" "$D/data/$(basename "$f")"
done
```
