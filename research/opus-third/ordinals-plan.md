# How clear is the ordinal in three copies?

Before this test I saw all six lines, the three sources and their cataloguing, the PI transcription and other studies of these volumes, including [the one and eleven passage](../one-and-he/README.md) immediately after the second citation. See [the source plan](third-source-plan.md). I think I read **الثالث** (third) in both places, BB00003 ¶160 and ¶825, in all three copies. It would be particularly easy to expect “second” from the verse about meeting. This test asks only what is legible on those pages. It cannot date the readings or establish independent transmission.

| Key | Place | Detail |
|---|---|---|
| B1 | ¶160 | [Princeton 30, 25](https://iiif-cloud.princeton.edu/iiif/2/13%2F32%2Fa6%2F1332a61bb4ec49d299cbfbd84e2f34ad%2Fintermediate_file/full/full/0/default.jpg), left |
| B2 | ¶825 | [Princeton 30, 105](https://iiif-cloud.princeton.edu/iiif/2/11%2F76%2F62%2F1176625eec284417bdce07074705165a%2Fintermediate_file/full/full/0/default.jpg), right |
| B3 | ¶160 | [Bayanic F, 64](https://bayanic.com/lib/scan/sacred/Point/Asma/five/ASMA-F-064.jpg), near end |
| B4 | ¶825 | [Bayanic F, 311](https://bayanic.com/lib/scan/sacred/Point/Asma/five/ASMA-F-311.jpg), lines 8–9 |
| B5 | ¶825 | [Bayanic A, 238](https://bayanic.com/lib/scan/sacred/Point/Asma/ASMA238.jpg), right, lines 8–9 |
| B6 | ¶160 | [Bayanic A, 47](https://bayanic.com/lib/scan/sacred/Point/Asma/ASMA047.jpg), left, lines 8–9 |
| A1 | Next heading | [Princeton 30, 105](https://iiif-cloud.princeton.edu/iiif/2/11%2F76%2F62%2F1176625eec284417bdce07074705165a%2Fintermediate_file/full/full/0/default.jpg), left. **الثاني** in the heading of the twelfth gate |
| A2 | Earlier heading | [Princeton 30, 102](https://iiif-cloud.princeton.edu/iiif/2/97%2Fc1%2F10%2F97c11077ded941a1a796f22b0d57b984%2Fintermediate_file/full/full/0/default.jpg), left. **الحادي** in the heading of the eleventh gate |
| A3 | Section before ¶160 | [A, 46](https://bayanic.com/lib/scan/sacred/Point/Asma/ASMA046.jpg), right. **الرابع** |
| A4 | Same section | [F, 62](https://bayanic.com/lib/scan/sacred/Point/Asma/five/ASMA-F-062.jpg), **الرابع** |
| A5 | Fātiḥa commentary | [Princeton 2, 6](https://iiif-cloud.princeton.edu/iiif/2/8a%2F4c%2F06%2F8a4c06e2eae44f359aab5e5f6aebca1a%2Fintermediate_file/full/full/0/default.jpg), right. **الخامسة**, fifth |
| A6 | Earlier section | [F, 59](https://bayanic.com/lib/scan/sacred/Point/Asma/five/ASMA-F-059.jpg), **الثالث** |

Each line goes to four new readers at each of two widths. They see an isolated detail or more of its line and a separate comparison from another page. The narrow crops include some adjacent ink, particularly when the writing runs diagonally. The wider ones can give clues to a familiar text. Same configuration as [the alif check](ascenders-plan.md), with no choices offered. The readers are fresh Opus 5.6 contexts at maximum requested effort, with only the reading tool for these two images each. Log missing and malformed replies. Use the first transcription, ignoring proposed alternatives and notes.

Count exact normalized words only, allowing a prefixed و and folding ة to ه. Preserve grammatical variants such as الثالثة but do not count them as the specified word. For an individual line require at least three out of four exclusive hits at **each** width. For a claim that the test independently read all six target lines require all six, plus at least five out of six comparison lines, by that rule. Even a pass would mean only that the reading is reproducible from those scans using this model. Report failures.

With the eleven distinct images saved under the names in [ordinals.py](ordinals.py) run the following. Source digests and display hashes are in [the manifest](trial/ordinals/sheet.json). The image code uses Pillow and the rendering libraries listed for the previous test. No images or local logs are published here.

```sh
python3 -B ordinals.py PLATES NEW_DIR NEW_SHEET.json
python3 -B ordinal_scores.py trial/ordinals NEW.json
```
