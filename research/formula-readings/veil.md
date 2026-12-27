# The space after “as ʿAlī said”

Two readers marked the same place in a text of the Báb before comparison with [Berlin, Ms. or. oct. 3655, f. 53v](https://content.staatsbibliothek-berlin.de/dc/1737970457-0110/full/full/0/default.jpg). **The manuscript shows a conspicuous space exactly there. Whether it was meant to hold any words remains uncertain.** A working reading in simplified spelling follows. The brackets mark blank paper.

| Line | Arabic | Sense |
|---|---|---|
| 16 | ومنها خرجت الكثرات وظهرت الموجودات كما قال علي | From it came the multiplicities and existing things appeared, as ʿAlī said |
| 17 | عليه السلام ⟦　⟧ واذا كشف | Peace be upon him ⟦　⟧ and when … is lifted |
| 18, start | الغطاء عن عينيك لترى | the veil from your eyes, you will see … |

## What the readers predicted

In the [deletion test](eye-transfer-plan.md), R30 began at “as ʿAlī said.” Both [recorded answers](data/eye-answers.csv) placed a possible omission after word five of [BB00677 ¶21](https://portlandiator.github.io/PI_browser/?id=BB00677&paragraph=21&lang=original). Both supplied **لو كشف الغطاء ما ازددت يقينا**, “Were the veil lifted, my certainty would not increase.” The readers could see the following words about lifting the veil. [BB00008 ¶396](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=396&lang=original) expressly attributes this saying to ʿAlī. Compare [BB00006 ¶23](https://portlandiator.github.io/PI_browser/?id=BB00006&paragraph=23&lang=original).

The experimenters had removed no words from [R30](data/eye-deck.csv). It remains one of [two unaltered controls out of sixteen flagged jointly](data/eye-summary.csv). The later manuscript comparison bears on the position alone.

## What the preceding passage suggests

[Paragraph 20](https://portlandiator.github.io/PI_browser/?id=BB00677&paragraph=20&lang=original), outside the original excerpt, discusses letters, a pole about which they turn, and the emergence of multiplicity. Several sayings would support that argument.

* **العلم نقطة كثّرها الجاهلون** means “Knowledge is a point which the ignorant multiplied.” The verb echoes الكثرات on line 16. Compare [BB00022 ¶112](https://portlandiator.github.io/PI_browser/?id=BB00022&paragraph=112&lang=original) and Bahá’u’lláh’s [BH00810 ¶18](https://portlandiator.github.io/PI_browser/?id=BH00810&paragraph=18&lang=original). Two Codex readers and two Claude readings favoured this saying in follow-up questions that included the preceding argument.
* **ظهرت الموجودات من باء بسم الله الرحمن الرحيم** locates the origin of existing things in the letter *bāʾ* of the opening invocation. Another Claude reading favoured this direct echo of line 16. [BB00022 ¶36](https://portlandiator.github.io/PI_browser/?id=BB00022&paragraph=36&lang=original) introduces it with “and in the tradition,” immediately after a different saying about the point beneath *bāʾ*.
* **أنا النقطة تحت الباء**, “I am the point beneath *bāʾ*,” has a particularly close parallel in the **same volume**, [f. 74v, lines 13–14](https://content.staatsbibliothek-berlin.de/dc/1737970457-0152/full/full/0/default.jpg). There [BB00032 ¶78](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=78&lang=original) names ʿAlī, gives the saying, then continues ومنها ظهرت الموجودات, “and from it existing things appeared.” Compare [BB00014 ¶158](https://portlandiator.github.io/PI_browser/?id=BB00014&paragraph=158&lang=original). [BB00007 ¶192](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=192&lang=original) connects the other phrase on line 16, خرجت الكثرات, with that same point.

The questions differed and the readings cannot be pooled as votes. These parallels show usage elsewhere. “As ʿAlī said” could even refer back to the preceding words. No independent copy of this passage giving a continuation has been established here. Leave the space open.

## How unusual is the space?

The [plan](veil-plan.md) used the already inspected page to set the measurement. Across 274 body lines on [ff. 52r–59r](https://content.staatsbibliothek-berlin.de/dc/PPN1737970457/manifest), including headings and alphabet rows, **only f. 53v line 17** had an internal space reaching even a tenth of its page’s median line span. It also passed the planned one-fifth and three-tenths thresholds. The [35-pixel band](data/veil-rows.csv) gave 384 of 642 pixels (59.8%). A [23-pixel band](data/veil-spaces.csv) gave 384 of 641 (59.9%). Neither measure determines a word count.

The test requires ink on both sides. A column counts as inked if at least three pixels in the band have grayscale values below 123. On [f. 57v, lines 11–19](https://content.staatsbibliothek-berlin.de/dc/1737970457-0118/full/full/0/default.jpg), [BB00677 ¶¶68–73](https://portlandiator.github.io/PI_browser/?id=BB00677&paragraph=68&lang=original) announces names for heavens, gardens and springs but supplies lists only for days and acts. Line 12 ends early. Line 16 has only ثم ايام at the left. The script includes it explicitly because the automatic count missed it. Neither open end counts as an internal space.

To repeat the measurement, save the 15 original JPEGs in the [image register](data/veil-images.csv) as `eye-b3655-107.jpg` through `eye-b3655-121.jpg`. From this directory, with Pillow and NumPy installed, run [the script](veil_rows.py) with the image directory and an existing output directory.

```sh
python3 -B veil_rows.py "$IMAGES" "$OUT"
```
