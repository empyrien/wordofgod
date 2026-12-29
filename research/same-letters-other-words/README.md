# Same letters, other words, and the missing half of a book

This study began as a search for a hidden series of letters. It found none. The search led to an unused list of the 361 names of the *Kitáb-i-Asmáʾ*, and that list led to a question about the book itself: why are half of its gates missing, and where are they?

**[Where the missing gates went](missing-gates.md)** is the main result. The copies compared here are empty at the same ten gates and stop at the same places, so they appear to go back to one incomplete set of leaves. Units XII–XVIII, most of what they lack, are reported in a manuscript in St Petersburg in the hand of the Báb's secretary. That manuscript is the next thing to read.

**[Two short lists of the 361 names](names.md)** agree at 345 places. The project's index is wrong at IV.18 and IV.19, where it repeats two names from unit I. IV.19 should be الأجزل. A rule that all names were different scored 4 of 6 and remains open.

**The letter search** is below. It has no unexplained result.

## The letter search

If a writer carries a fixed series of letters through a prayer, he can choose other words the next time and keep the letters. Two passages would then agree in their letters exactly where their words differ. The [plan](plan.md) (`42dec7bc`) compared all the original texts of the Báb and Bahá'u'lláh in the pinned collection this way, along four kinds of positions.

| Letters taken from | Segments above the threshold | Unexplained |
|---|---:|---:|
| Words of the form "by Thy …" | 13 | 0 |
| First word of each paragraph, first or second letter | 0 | 0 |
| Last word of each paragraph, first or second letter | 0 | 0 |
| The word after or before a recurring word | 332 | 0 |

Of the 345 segments, 279 follow the abjad order or the ا ب ت ث order for at least 80% of their length. These are the alphabetical prayers the project already knew. The other 66 are the same alphabets with a few words between, or the names of the months (*bahāʾ, jalāl, jamāl, ʿaẓama, nūr, raḥma …*) in different grammatical forms, or two copies of the 361 names. One pair joins the two authors: BH00004 ¶128 openly quotes the Báb's sequence in BB00365.

**How much could it have missed?** Planted series of 16 letters were found 79–95% of the time and series of 20 letters at least 92% of the time. Series of 10 letters were found 18–55% of the time. The search says nothing about a series used only once, a series with gaps, or positions not in the table.

**Departures from the plan.** I did not run the planned 10,000 shuffles for each segment, since every segment already had an ordinary explanation. I split the run into parts to shorten it, which does not change the scores. I sorted the 66 by their letters and words and did not set every pair side by side.

## Rerun

Set `PI` to the pinned `data/collection` folder. Python 3.9 and its standard library are enough.

```sh
cd research/same-letters-other-words
python3 -B scan.py test "$PI" P /tmp/run      # also Q1 Q2 R1 R2, and S1 S2 with parts such as 0/4
python3 -B scan.py control "$PI" P /tmp/run
python3 -B power.py "$PI" P /tmp/run
python3 -B collect.py /tmp/run
python3 -B index.py "$PI"
python3 -B browne.py && python3 -B witnesses.py && python3 -B gaps.py
```

[Every segment](segments.json) · [Thresholds and power](thresholds.json) · [Search code](scan.py)

## Plans, in the order they were committed

| Commit | Fixed before |
|---|---|
| `42dec7bc` [plan.md](plan.md) | any letters were extracted |
| `b92ab567` [thresholds.json](thresholds.json) | the real comparison |
| `3e54aaeb` [index-plan.md](index-plan.md) | the two lists were compared |
| `f6b78ccb` [distinct-plan.md](distinct-plan.md) | Browne's table was opened for these names |
| `0f805f02`, `94a403a7` [gap-plan.md](gap-plan.md) | the notes in BB00003, then the images of Bayanic A |
| `494f29a6` [gap-plan.md](gap-plan.md#a-third-forecast-the-manuscript-in-st-petersburg) | any list of the gates in the St Petersburg manuscript |

Done by Claude (Opus 5.6) in one session on 21 December 2026. No person or second reader has checked the manuscript readings.
