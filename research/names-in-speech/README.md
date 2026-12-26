# Does the order of the Báb’s names locate speech?

**The test failed to locate speech.** In Bahá’u’lláh’s writings the list order scored unusually well in the comparison passages, mostly over short sequences. A separate observation was more striking. All nine winning sequences of four names reached the last word of an inventory paragraph. That observation came after selection, and its rarity depends heavily on which features of ordinary language we preserve.

[Original test](#original-test) · [Nine endings](#nine-endings) · [Meaning and manuscripts](#meaning-and-manuscripts) · [Replay](#replay)

## Original test

Take the [361 rows](../two-names/names.csv) from the Báb’s [Summary of the Book of Names](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=47&lang=original). Each row contributes its opening name and three closing forms. A “name” here means a spelling matched with an attached article. Whether the word actually describes God is a separate question.

The [plan](plan.md) asks whether a passage marked by a call such as **قل** (“say”) or **يا** (“O”, in Arabic) follows the list more often than expected. A speech candidate needs 12–150 words, 4–24 matches and at most one match per four words overall. Language labels are approximate. Other eligible passages include unmarked, long or unusually dense passages. Long runs are divided into groups of at most 24 matches.

[The search](route.py) follows words in prose order. Each step advances one to six list rows and may skip up to three recognized names. It blocks links within one row and certain near neighbors in a traditional enumeration. The first name earns nothing. Common combinations, longer steps and unused matches cost points. A pair can win. Family totals are capped at 16 and the two largest in each half are dropped. Usage weights come from the opposite half.

For the copy check alone, all matched words become the same placeholder. A passage is removed if at least half its distinct five-word sequences have occurred in earlier eligible material, possibly across many different works. This removed 583 candidates. Masking can merge distinct passages with familiar wording, and remaining passages can still be related. Input order matters.

| [Original comparison](data/BH.json), 199 draws per control | Pieces | Score | Shuffle within each nineteen, p | Reorder using fitted pair frequencies, p |
|---|---:|---:|---:|---:|
| Speech candidates | 3,720 | 48.7 | .185 | .575 |
| Other pieces | 6,461 | 138.9 | .005 | .005 |

Both controls had to pass at .01 pooled and .05 in each half. The primary speech test missed before the additional requirement of five credible readings across both halves. The [alternative enumeration](data/enumeration.json) changed four blocked links without changing that outcome. Neither the [single Paris column](data/Paris.json) nor [‘Abdu’l-Bahá comparison](data/AB.json) passed either group. The Paris run also changes the vocabulary and eligible passages.

### How far does the order continue?

Of [95 positive comparison scores](data/scores.csv), 60 used two names, 28 three and seven four. Dropping **أعلى → رفيع** cost the most of any [single pair](data/loss.csv), 21.37 of 138.85. Across the broader [neighbor search](data/neighbours.csv) these forms were consecutive recognized names 73 times in Bahá’u’lláh, never adjacent words. Familiar phrases can contribute elsewhere. **العليم الحكيم** occurs as adjacent words four times under the same article filter in the Qur’án. See the [pair](pairs-plan.md) and [neighbor](neighbour-plan.md) checks.

The [four-name follow-up](isolation-plan.md) allowed a four-name path even when a shorter path scored better. In the comparison group the trimmed score fell to 2.246, with [p = .0715 and .1215](data/BH-checks.csv) against the respective controls. Both missed .005. The two speech cases fell in one half and trimming removed both. In a [separate direction check](mirror-plan.md), only [24 of 63](data/mirror.csv) distinct comparison votes continued upward. The other 39 put the third name on the opposite side. The three eligible orders give unequal opportunities for continuation and reversal, so a coin toss is only a rough reference.

## Nine endings

The [nine forward paths](data/BH-four.csv) span both groups. All use rows within the first two nineteens. Only three use four consecutive recognized names. The lone reverse path stops six words early. Of [9,031 pieces reaching a paragraph boundary](data/ends.csv), 4,555 already end on a recognized name. The penalty for unused names favors the last match, even though the score never asks whether it is the last word.

The [first matched samples](data/end-draws.csv) ended on a name in all nine pieces 157 times in 99,999 draws. This omitted the search that selected the nine. Holding those nine fixed and changing the list also answers a narrower question. Of [22,096 qualifying piece results](data/end-matches.csv) across alternative orders, 15,739 ended on the last word.

The [next check](edge-null-plan.md) reran selection on all 10,181 pieces. The event was **at least nine winning paths of four or more names, every one ending on the final paragraph word**. The threshold and endpoint came from the observed data.

| What each draw preserves | Draws meeting the event | Among draws with at least nine winners |
|---|---:|---:|
| Membership of each nineteen, freely shuffled | 8 / 99,999 | 8 / 4,134 |
| Circular order inside each nineteen, varying the starting row | 1,501 / 9,999 | 1,501 / 3,190 |
| Fitted usage, same names and slots per piece | 15 / 9,999 | 15 / 749 |
| Fitted usage with final recognized name fixed | 118 / 9,999 | 118 / 2,385 |
| Fitted usage with last two recognized names fixed | 726 / 9,999 | 726 / 6,519 |
| Directed pairs, close phrases and final-word status at exchanges | 11 / 9,999 | 11 / 313 |

[Full search](data/BH-edge-null.csv) · [Closing controls](data/BH-closing.csv) · [Movement by passage](data/BH-closing-fixed.csv) · [Control definitions](closing-plan.md)

Rotations retain most short forward relations. Fixing two names can leave a selected passage almost unchanged. For example, BH00813 changed in only 144 of 9,999 draws. These comparisons test different explanations on the same material. The small free-shuffle count cannot establish an intentional signal or an instruction to read the next passage. In [‘Abdu’l-Bahá’s writings](data/AB-closing.csv) the one forward winner ended early. That much smaller sample offers little power for a nine-winner test.

## Meaning and manuscripts

For the [referent audit](referent-plan.md), two model readers received the [same rubric](referent.txt) and differently ordered windows of up to seven words on either side of each visible target. The 36 forward words were mixed with four reverse words and 20 comparison words. Identifiers, list order and the hypothesis were withheld. Nearby targets can occur in one another’s windows, and context can reveal a familiar passage. The [ratings](data/referents.csv) are judgments on selected material, without independent human validation. Both readers judged 22 of 36 forward words direct divine titles or predicates. **Only three paths passed on every word**, all in the comparison group.

* [BH00553 ¶4](https://portlandiator.github.io/PI_browser/?id=BH00553&paragraph=4&lang=original) has **الغفور الكريم**, **الرحمن الرحيم**, **القهّار الشديد**. The route takes positions 2, 4, 5 and 6 of these six forms. [INBA 36 p. 118](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=119) and [71 p. 285](https://www.datocms-assets.com/74307/1659547067-inba_v071.pdf#page=288) mark stops after 2, 4 and 6. The scribes divide three pairs. The next words **ثم اعلم** continue the instruction.
* [BH03748 ¶6](https://portlandiator.github.io/PI_browser/?id=BH03748&paragraph=6&lang=original) moves from **العزيز العظيم** to **الحاكم** and **القدير**. [INBA 18 p. 15](https://www.datocms-assets.com/74307/1659043719-inba_v018.pdf#page=9) has space at the transition to a first-person address.
* [BH01114 ¶3](https://portlandiator.github.io/PI_browser/?id=BH01114&paragraph=3&lang=original) ends **الجواد الرحيم**. The next passage explicitly directs recitation from the Qur’án. The physical division in Or 15701, 70 remains unchecked.

In other paths **العظيم** qualifies a throne in BH00041 and **الأعظم** qualifies the prison in BH00567 and BH00813. The [remaining page checks](pages.md) show ordinary dividers, a same-line language change and an invocation joined to body text in the inventory. A paragraph boundary in the dataset has no single physical equivalent in the copies.

## Replay

From the repository root use Python 3.12, C++17 and the [pinned inventory](../../START_HERE.md) in `PI`. Set absolute paths `Q` to [Qur’án JSON 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) and `J1`, `J2` to the [two Jawshan HTML sources](../five-attributes/README.md) in Sadaat, Islam4u order. Only the neighbor check needs those three files.

```bash
set -e
W=$(mktemp -d)
R="$W/raw"
D="$W/data"
python3 -B research/number-readings/prepare.py "$PI" "$R"
tar -xOf "$PI/metadata.tar" 'metadata - copy/Partial Inventory v6.01.csv' > "$R/catalog.csv"
cd research/names-in-speech
python3 -B route.py
python3 -B study.py "$R" "$D"
python3 -B diagnose.py "$R" "$D"
python3 -B mirror.py "$R" "$D"
python3 -B neighbours.py "$R" "$D" "$Q" "$J1" "$J2"
c++ -O3 -std=c++17 resample.cpp -o "$W/resample"
for mode in BH enumeration
do
    python3 -B simulate.py "$R" "$D" "$W/resample" 9999 1999 "$mode"
done
python3 -B last.py "$R" "$D"
for mode in BH AB
do
    python3 -B edge_null.py "$R" "$D" "$W/resample" "$mode"
    python3 -B closing.py "$R" "$D" "$W/resample" "$mode"
done
diff -ru -x referents.csv data "$D"
```

The closing script checks six distributions against the archived histograms. The search scripts do not regenerate the reader judgments or manuscript observations. To challenge them, use the one-based paragraph and word coordinates in the ratings and compare the linked pages.
