# Can the sum and the two letters find words?

**They pick out all five full quotations of the chapter in the Báb’s prepared texts.** They also select 14 other passages there and 43 in Bahá’u’lláh’s. Even counting the quotations, no work yields more than two following words. This rule cannot give a sustained new reading in the present collection.

## Remove the most helpful clue

One [letter about Friday](whole-phrase.md) identifies the value of **ضرب** with the chapter of Unity. Another [prayer](highest.md) names its two highest letters. We knew the common answer and had already seen the passages attaining a maximum of 100 in the Qurʾān. We [fixed this test](two-limits-plan.md) before checking for ṣād in the other matches and searching the two authors. We removed the chapter title, the command “Say”, the expected length, the order of the letters and the requirement to start or end at a verse boundary.

Start at every word. Read consecutive words of the same work and add their written values. Stop at 1,002 or as soon as that total is exceeded. At exactly 1,002, require the **two highest distinct letters** to be ق and ص, in either order, each present at least once. The Báb does not instruct us to run this procedure on arbitrary prose. It is our test of what information the observations carry.

| Condition | Qurʾān JSON | Simple Clean | Báb | Bahá’u’lláh |
|---|---:|---:|---:|---:|
| Sum 1,002 | 275 | 293 | 6,788 | 17,461 |
| No letter above 100 | 7 | 7 | 192 | 236 |
| Also include ق | 5 | 6 | 144 | 185 |
| Also include ص | **1** | **3** | **19** | **43** |
| Of those, one occurrence of each | 1 | 2 | 10 | 11 |
| Of those with both, 47 letters or longer | 1 | 1 | 6 | 2 |
| Full Q 112 | 1 | 1 | 5 | 0 |

The two extra matches in Simple Clean lie in Q 2:130 and Q 26:83–84. Both are seven-word fragments. They keep a qāf even after their first word is removed. Longer competitors outside the Qurʾān include [an invocation](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=2071&lang=original), [a list of persons with greetings](https://portlandiator.github.io/PI_browser/?id=BH01635&paragraph=5&lang=original) and [Persian prose](https://portlandiator.github.io/PI_browser/?id=BH01211&paragraph=8&lang=original). None of the 57 non-chapter matches in the work panels shares ten consecutive normalized letters with the chapter. This last comparison screens for direct reuse. It cannot detect every allusion.

### What the five successes are worth

| Inventory passage | First through last word in work | Tokens | Invocation immediately before |
|---|---:|---:|---|
| [BB00441 ¶4](https://portlandiator.github.io/PI_browser/?id=BB00441&paragraph=4&lang=original) | 67–81 | 15 | yes |
| [BB00012 ¶43](https://portlandiator.github.io/PI_browser/?id=BB00012&paragraph=43&lang=original) | 3109–3124 | 16 | no |
| [BB00012 ¶254](https://portlandiator.github.io/PI_browser/?id=BB00012&paragraph=254&lang=original) | 18759–18775 | 17 | no |
| [BB00041 ¶68](https://portlandiator.github.io/PI_browser/?id=BB00041&paragraph=68&lang=original) | 4582–4598 | 17 | yes |
| [BB00493 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00493&paragraph=3&lang=original) | 87–103 | 17 | no |

Splitting the two occurrences of **و** from the next word changes the token count without changing the letters. Two separate searches for the full letter string, with and without word boundaries, give exactly these five. A wider search anchored on the middle from **الله الصمد** through **له** and allowing a different beginning or ending finds the same five. More substantial variants can escape all three searches.

All five are occurrences of the same 47 letters. Once those letters meet the test in one place, they necessarily pass elsewhere. **This is a check on recognition across spacing conventions.** It does not give five independent confirmations. The Bahá’u’lláh panel has no exact full quotation of this form against which to measure recovery.

### What about the length?

Keep both letter conditions and replace 1,002 by each of 902 through 1,102. Rank 1 means no other total has as many matches. Ranks include ties at the less favorable end. See the [full comparison](data/limits-comparison.csv).

| Rank of 1,002 out of 201 | All occurrences | Distinct strings | At least 47 letters | Distinct strings of at least 47 letters |
|---|---:|---:|---:|---:|
| JSON | 150 | 150 | 4 | 4 |
| Simple Clean | 38 | 38 | 4 | 4 |
| Báb | 180 | 195 | 5 | 97 |
| Bahá’u’lláh | 152 | 151 | 146 | 145 |

The apparent concentration of long runs in the Báb’s texts largely disappears on counting each string once. Five of six are the same quotation. These ranks describe sensitivity to the total. They are not probabilities of intention.

## Can we read on?

We took just the first word after each match and preserved order within each work. Nineteen occurrences came from sixteen works of the Báb. Forty-three came from forty-one works of Bahá’u’lláh. All had a successor. Three works in the first group and two in the second gave two successors apiece. The rest gave one. In [BH01362](https://portlandiator.github.io/PI_browser/?id=BH01362&lang=original) the two positions are adjacent, 286–287, because the two matches overlap. In [BH00093](https://portlandiator.github.io/PI_browser/?id=BH00093&lang=original) they are words 2,696 and 4,151. Neither gives the required sixteen words and eight-word continuation. There was no eligible passage for a masked language judgment. No cross-work order is specified, so we did not join them.

## Check the result

Use Python 3.12, the [prepared original-language inventory](README.md#replay) in `RAW`, [Quran JSON 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) in `QURAN` and the [Tanzil project’s](https://tanzil.net/) Simple Clean 1.1 text in `SIMPLE`. We compared [this mirror](https://raw.githubusercontent.com/brainheart/quran-contabulate/master/source_text/tanzil/quran-simple-clean.txt) byte for byte. Its SHA-256 begins `228df2a717671aeb9d2ff573002bd28d`. The script checks the complete hash of the numbered lines, so a change to a site's header is immaterial. Keep the source text and its notice unchanged. No source corpus is included here.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/two_limits.py" "$RAW" "$QURAN" "$SIMPLE" "$O" "$O/private"
for f in comparison counts positions quotes streams
do
    cmp "$D/data/limits-$f.csv" "$O/limits-$f.csv"
done
python3 -B "$D/check_limits.py" "$RAW" "$QURAN" "$SIMPLE" "$D/data"
```

[Counts](data/limits-counts.csv) · [Positions](data/limits-positions.csv) · [Unfiltered quotations](data/limits-quotes.csv) · [Follower positions](data/limits-streams.csv). Words for review stay in the private output folder. The [separate implementation](check_limits.py) reads vocabulary values from the source, recalculates them, uses a moving window, then checks stretches bounded by forbidden letters. It reproduces all eleven numeric tables across both studies. To inspect the code, compare it with [the primary search](two_limits.py) and [the chapter calculation](highest.py).
