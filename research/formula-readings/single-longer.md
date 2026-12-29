# The one longer formula in Bahá’u’lláh’s panel

**The first predicted word fails.** The three divine titles even in this unusual combination do not compel a particular next clause.

| Passage after الحي المهيمن القيوم | First eight words |
|---|---|
| [Prediction recorded before opening the surrounding text in this test](single-longer-plan.md) | الله الذي لا إله إلا هو القاهر الظاهر |
| [Arabic Bayán alternative](https://afnanlibrary.org/d/inba_v043/?page=12) | الله الذي لا إله إلا هو الملك السلطان |
| [Bahá’u’lláh’s actual wording](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668204/1#509435920) | قل لو تجسّسوا في السّموات العلى وما فيهنّ |

The second line takes the next clause of the Arabic parallel, which itself has the shorter pair. In the Tablet the new clause asks if anyone searching heaven and earth could find a creator other than God. [NLAI BH1, p. 259, lines 1–3](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=285) and [the other facsimile, first page, left column](https://bayanic.com/notes/bahaTest/pg1.jpg) preserve **قل لو تجسسوا** at this point. The latter marks the break with dots. The [official Arabic text](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668204/1#509435920) keeps both clauses in one paragraph. A paragraph boundary does not explain the failure. No claim of an autograph or precise date rests on these copies.

The [catalogue text](https://portlandiator.github.io/PI_browser/?id=BH11278&paragraph=11&lang=original) also has a shorter profession in ¶3. The comparison was at ¶11, chosen by the presence of الحي before reading the continuation. Some other research has searched the corpus, so “blind” would be too strong. The outcome can be checked against commit `2d4eb8e9`.

## What explains the actual words?

Asked for possible Qurʾānic parallels without being told the sources, Claude Code 928 singled out [40:16](https://quran.com/40/16) and [35:3](https://quran.com/35/3). Both are useful comparisons.

* **لمن الملك اليوم**, “To whom belongs sovereignty today?”, is verbatim. The Qurʾān answers immediately with لله and two titles. The Tablet inserts a response before لله, then describes the dominion of the heavens and earth in God’s grasp and affirms His unity.
* **خالق غير الله**, “a creator other than God”, occurs inside a question in both texts. The wording of the question differs. This is a plausible echo with less specificity.

These are observations after revealing the words. They cannot score as the prediction. The [two earlier Báb passages](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=351&lang=original) on [different subjects](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3908&lang=original) share **له الخلق و الأمر من قبل و من بعد**, followed by the profession and all three titles. The nine preceding tokens in that spelling, counting each separated و, do not occur in that sequence here.

## Full check

Working first from **لا إله إلا هو**, require the two titles, allowing الحي immediately before them. There are [478 instances](data/longer-all.csv) after the spacing audit. The count includes different appearances of textual relatives. These are occurrences, not independent trials.

| Panel | Matched passages | With الحي | At least 8 words left | Predicted continuation | Arabic alternative | Both sides of blessing test |
|---|---:|---:|---:|---:|---:|---:|
| Two Bayāns together | 7 | 3 | 7 | 1 | 1 | 1 |
| Other Báb records | 253 | 3 | 250 | 0 | 0 | 0 |
| Bahá’u’lláh | 218 | 1 | 210 | 0 | 0 | 0 |

For the [independent blessing comparison](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=15&lang=original), the ordered phrases before and after the profession are both present in the source. Elsewhere **neither side** is found within the specified windows. No further site even gives the common six-word lead-in to the two predicted completions. Short or incomplete excerpts cannot rule out a continuation beyond the last available word. None of the seven longer cases runs out of words.

The token-only screen fails to recover the three source examples. The Persian transcription joins **الحيالمهيمن** and **هوالقاهر**. The Arabic transcription has **الاهو**, **يسبحله** and **حروفالسبع**. The joined screen recovers all three without changing a consonant. The [table](data/longer-summary.csv) shows both screens. One leading conjunction is allowed on each tested phrase. An isolated و is skipped and the spacing check also allows a word joined to a neighbor. The public table retains locations and hashes of the next available fifteen normalized tokens. The reader can inspect the text locally.

[Five copies of the four verses](nineteen.md) · [Exact decision rules](single-longer-plan.md) · [Code](single_longer.py) · [Claude Code review fingerprints](data/longer-readers.csv)

## Check the result

Use Python 3.12 with the [prepared inventory](README.md#replay) in `RAW`. The output directory includes private excerpts for checking against the sources. Keep these local.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/single_longer.py" "$RAW" "$O" "$O/private"
for f in all summary
do
    cmp "$D/data/longer-$f.csv" "$O/longer-$f.csv"
done
```
