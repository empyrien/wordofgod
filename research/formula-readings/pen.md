# The Báb’s example of a pen, read from the page

The example gives an **order**. A reader sees the ordinary Persian word for a pen, قلم, and is told to remember God by the letters of the object's name before using it. The following three names each begin with one of those letters.

| Written letter in قلم | Invocation | Approximate sense |
|---|---|---|
| ق | یا قدیر | O Powerful One |
| ل | یا لطیف | O Subtle One |
| م | یا ملک | O King |

This reading combines sources. [BB00468 ¶7](https://portlandiator.github.io/PI_browser/?id=BB00468&paragraph=7&lang=original) and the [typed companion to INBA 40](https://www.datocms-assets.com/74307/1662988736-inba_typed-bwc-040.doc) have **لا ملک** in the last position. We knew the example and the [earlier difficulty](../constraints/letters.md). The question is whether there is evidence on the page for reading the call **یا** a third time.

## How to check it

Open [INBA 40 p. 221](https://www.datocms-assets.com/74307/1659043373-inba_v040.pdf#page=223). Use the horizontal writing in the lower left. Ignore the diagonal text and start counting below the short centered heading.

1. Near the beginning of the **first line** is لا in لا اله. The two tall strokes join in a crossed shape.
2. On **line nine** the example قلم is near the left edge, followed by یا قدیر. The next name runs into the edge. The reading لطیف here relies in part on the transcripts.
3. At the **right end of line ten**, compare the first word with those two examples. There are **two dots below** the beginning and a single tall stroke, like یا before قدیر. I read یا ملک. Claude Code, shown the page and a crop without the transcription or either proposed reading, also read یا ملک. The mím of ملک is the letter it was least certain of. We saw the same photograph. That is one witness.

The handwritten reading is strong enough to try in a comparison. No source file was changed. There is a limitation even if the reading is exact. The example shows a way to go **from a word to invocations**. It gives no instruction to take a sequence of invocations anywhere else and work backward. It also does not specify a unique name for each letter. A [second example, stone](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=876&lang=original), illustrates the difference between a Persian letter and a corresponding Arabic initial.

## What difference does that one word make?

[Decision before rerunning](pen-plan.md) · [All expanded runs](data/pen.csv) · [Program](pen.py) · [Original test](../constraints/initials.py)

The original test requires three or more consecutive calls. It reproduced the earlier table exactly. Changing **just this one لا to یا** in a temporary comparison copy adds exactly one run in the Báb's writings, from 33 to 34. It is the only one where the initials of the whole run spell the preceding word. Word 16 is قلم and words 17–22 are the three calls. The 46 runs for Bahá’u’lláh do not change.

In a separate comparison we kept both original texts unchanged. We allowed joined calls where the proposed name is also attested after a separate call, an attached conjunction, or one instance of لا where a يا might have stood. We required the entire run. We did not choose whichever three names worked. The 37 series with the repeated prefix بك يا belong only to the original comparison.

| Other runs | Total | Exact word before | Any word within ten either side | Reversed or cyclically shifted, same ten words |
|---|---:|---:|---:|---:|
| Báb | 38 | 0 | 0 | 0 |
| Bahá’u’lláh | 9 | 0 | 0 | 0 |

The only match was the known pen example. This is a positive check that the rule detects a documented use and a failure to generalize it. Eight longer runs in six BB records yield at least 19 initials. Their eligibility is recorded regardless of whether the initials make sense. [The unspaced language test](unspaced.md) checks those eight runs for material that need not reproduce a nearby word.

Run with the [pinned original collection](../partial-inventory/snapshot.json) and a private output folder.

~~~sh
python3 -B research/formula-readings/pen.py "$COLLECTION" "$OUT"
~~~

[The other figures at the bottom of the same page](raised.md) · [Two prayers arranged in letters](night.md)
