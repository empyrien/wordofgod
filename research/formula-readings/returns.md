# Which quotations come back in order?

**A specific example survives a manuscript check. The general test does not pass.** In the [Book of Certitude](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=229&lang=original) Bahá’u’lláh quotes Q 45:6, explains it in Persian, quotes 7–8, explains them and quotes 9. That is an example of following a source through an interruption. In the same work [Q 2:144 comes before 2:143](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=55&lang=original). The subject can govern which verse comes first.

[Plan](returns-plan.md) · [Claude Code detector](claude_returns.py) · [Independent symmetric check and audit](returns.py) · [Every event](data/returns-events.csv) · [Votes](data/returns-votes.csv) · [All outcomes](data/returns-scores.csv) · [Reader record](data/returns-readers.csv)

## What the raw total conceals

Of the 259 forward steps in the primary spelling, **160** occur in the Báb’s [commentary on the Sura of the Cow](https://portlandiator.github.io/PI_browser/?id=BB00008&lang=original) and **73** in the [Qayyúmu’l-Asmá’](https://portlandiator.github.io/PI_browser/?id=BB00002&lang=original). That leaves 26 elsewhere. A commentary can supply many examples of the same practice. Counting the 259 as independent experiments would be misleading.

| Primary spelling | Next | Previous | Over one | Positive families | Negative families | Upper sign tail |
|---|---:|---:|---:|---:|---:|---:|
| Combined, submitted rule | 259 | 22 | 56 | 11 | 9 | .412 |
| Báb panel | 255 | 20 | 53 | 8 | 6 | .395 |
| Bahá’u’lláh panel | 4 | 2 | 3 | 3 | 3 | .656 |
| Combined, neighbours only | 259 | 22 | excluded | 11 | 6 | .166 |
| Neighbours, excluding shared boundaries | 259 | 22 | excluded | 11 | 5 | .105 |

Family signs are calculated afresh in each panel. Raw columns precede exclusions. The last row has one additional tied family. For the Quran JSON comparison the submitted rule gives 7 positive and 5 negative families with one tie, the symmetric version 9 and 2 with one tie. The two encodings differ in how Arabic words and signs are represented. **No panel satisfies the plan.** The threshold required at least 20 voting families and a positive tail below or equal to .01 on both versions. These tails describe a sign comparison under simplifying assumptions. A third outcome counted on just one side, unequal numbers of adjacent verses, and assigning a shared boundary to the first family limit inference. The two directional labels in the original program are retained as diagnostics.

## The nine events in Bahá’u’lláh's panel

Each row is a match of word groups after spelling folds. Sessions 745–747 received disjoint groups of three windows with the two locations marked but no verse numbers, work IDs, results or research goal. They are parallel judgments by one model. The last column records our assessment after reading their answers and checking the text.

| Work | Q verses | Assessment |
|---|---|---|
| [BH00002 ¶¶229–230](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=229&lang=original) | 45:6 → 7–8 | Two introduced quotations with Persian explanation |
| [¶¶230–231](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=230&lang=original) | 45:7–8 → 9 | Same passage continues |
| [BH00002 ¶¶55–56](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=55&lang=original) | 2:144 → 143 | Discussion of the change of qibla. Both deliberate, reverse order |
| [BH00271 ¶¶28–29](https://portlandiator.github.io/PI_browser/?id=BH00271&paragraph=28&lang=original) | 91:9 → 10 | Successive topics of the commentary on the Sun |
| [BH00346 ¶8](https://portlandiator.github.io/PI_browser/?id=BH00346&paragraph=8&lang=original) | 4:65 → 66 | Both presented as revealed verses, with narrative between |
| [BH00246 ¶¶19–23](https://portlandiator.github.io/PI_browser/?id=BH00246&paragraph=19&lang=original) | 77:30 → 32–33 | A question followed by an invitation to read further. See below |
| [BH00152 ¶¶5–10](https://portlandiator.github.io/PI_browser/?id=BH00152&paragraph=5&lang=original) | 21:87 → 89 | The first has only a common formula, the second adapts Zechariah’s words |
| [BH00572 ¶10](https://portlandiator.github.io/PI_browser/?id=BH00572&paragraph=10&lang=original) | 21:87 → 89 | Same risk. The second quotation is explicitly introduced |
| [BH01783 ¶2](https://portlandiator.github.io/PI_browser/?id=BH01783&paragraph=2&lang=original) | 42:52 → 51 | Both short phrases could arise in ordinary prose |

The two apparent Jonah–Zechariah pairs show how deceptive a recurring match can be. In each the first expression continues with **الغفور الكريم**. Jonah's prayer continues with **سبحانك إني كنت من الظالمين**. The Qurʾān location can be unique even when the expression is commonplace in a different book. A question about having children can explain Zechariah's words without Jonah. Session 748 independently suggested checking how often other words from the same verse survive nearby.

## A verse between shade and fire

[Berlin 1237 no. 3, f. 14r, line 11](https://content.staatsbibliothek-berlin.de/dc/1740194756-0033/full/full/0/default.jpg) gives the question about the shade with three branches, Q 77:30. The answer continues through [f. 14v](https://content.staatsbibliothek-berlin.de/dc/1740194756-0034/full/full/0/default.jpg). In [f. 15r, lines 4–7](https://content.staatsbibliothek-berlin.de/dc/1740194756-0035/full/full/0/default.jpg), the fire of negation burns inwardly. The sentence near the end of the explanation reads as follows.

> ولا يبرد منه احد بل يشتعل في كل حين

A working rendering is “No one is cooled by it. On the contrary, it blazes at every moment.” The second verb has an implicit subject. This is an editorial rendering. Compare [the printed excerpt, p. 348](https://bahai-library.com/bahailib/326.pdf#page=356) and [the inventory text](https://portlandiator.github.io/PI_browser/?id=BH00246&paragraph=22&lang=original).

The next words direct the reader to consider what was revealed afterwards. The ensuing quotation starts with sparks, at **77:32**, then continues into 33. [Q 77:31](https://quran.com/al-mursalat/31) denies that the shade shelters or gives protection from the flame. That idea gives the intervening image a precise fit. The wording of 31 is absent. Nothing indicates a physical lacuna at this point. In verse 33 the manuscript shows جمالت where the print supplies bracketed جمالة. The contrast occurs **after** the feature being tested.

This looks like exegesis. The comparison does not require an undisclosed passage. Earlier Shiʿi discussions already treated the shade as a false refuge. Compare [al-Sayyārī, p. 171](https://najafdesertlibrary.com/index.php/book/كتاب-القراءات-أو-التنزيل-والتحريف/v/1/p/171) for an interpretation of the three, and [*Taʾwīl al-āyāt*, vol. II](https://omalbanin.com/public/ar/save_file/files/03102cc957b6ace795e51ab3d94a88bc_.pdf#page=328). Those are precedents for the interpretive theme, not evidence of borrowing, nor identical identifications. We make no priority claim. [A further test](unquoted-plan.md) asks how specifically the words in other gaps point to the verse not quoted.

## Check on the Báb panel

| Event | First by identifier and position | Longest gap in original words |
|---|---|---|
| Next | [BB00002 ¶86](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=86&lang=original), 99:7 → 8. Paired adaptations of the weight of a particle | [BB00009 ¶¶122–132](https://portlandiator.github.io/PI_browser/?id=BB00009&paragraph=122&lang=original), 29:5 → 6, 521. Short closing expressions far apart. The second can stand alone |
| Previous | [BB00002 ¶1195](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1195&lang=original), 2:75 → 74. Specific phrases about altering words and hardness | [BB00008 ¶¶571–581](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=571&lang=original), 2:101 → 100, 471. Verse commentary revisits the preceding quotation |
| Over one | [BB00002 ¶¶390–397](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=390&lang=original), 12:18 → 20. A new chapter begins | [BB00002 ¶¶1441–1453](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1441&lang=original), 31:26 → 28, 492. The first ending is generic and the second is explicitly introduced |

The 500-word limit is **after** removing standalone wāws. CSV positions are original inventory words, one-based, including those wāws. `last_word` is the last matched word before the gap, `first_word` the first matched word after it. A verse code is 1,000 times chapter plus verse. An event can resume with a fragment. The detector cannot tell deliberate commentary, a paraphrase, an ordinary formula and a source quotation apart on its own.

## Check the result

Use Python 3.12, the [prepared original-language inventory](README.md#replay) in `RAW`, [Quran JSON 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) in `QURAN` and the [Tanzil project’s](https://tanzil.net/) Simple Clean 1.1 text in `SIMPLE`. We compared [this mirror](https://raw.githubusercontent.com/brainheart/quran-contabulate/master/source_text/tanzil/quran-simple-clean.txt) byte for byte. Its SHA-256 begins `228df2a717671aeb9d2ff573002bd28d`. The script checks the complete hash of the numbered lines, so a change to a site's header is immaterial. Keep the source text and its notice unchanged. No source corpus is included here.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/returns.py" "$RAW" "$QURAN" "$SIMPLE" "$O" "$O/private"
for f in events scores votes
do
    cmp "$D/data/returns-$f.csv" "$O/returns-$f.csv"
done
```
