# Why ask forgiveness after these names?

The answer after the last word of the chapter is not a new verse. At [p. 36, lines 7–9](https://bayanic.com/lib/scan/sacred/Point/Tablets/taba36.jpg) the speaker says **بلى إنك أنت الله الواحد الأحد الفرد الصمد**, then asks forgiveness for mentioning God this way. Immediately before that, the quoted chapter had used **الله**, **أحد** and **الصمد**. The speaker has added two titles, **الواحد** and **الفرد**. Only the second one crosses the [two limits in the explanation](highest.md) that follows.

| Name in the reply | Approximate sense here | Total value | Highest letter |
|---|---|---:|---:|
| الله | God | 66 | ل · 30 |
| الواحد | the One | 50 | ل · 30 |
| الأحد | the Unique | 44 | ل · 30 |
| **الفرد** | the Single | 315 | **ر · 200** |
| الصمد | the Self-Sufficient | 165 | ص · 90 |

The last name exceeds 90 **as a word**. The comment makes better sense as a comparison of letters. The [inventory’s extra phrase](https://portlandiator.github.io/PI_browser/?id=BB00041&paragraph=69&lang=original) about naming would help delimit this list. We cannot see it in the reproduction. Expand the scope to the entire reply and **أنت** already contains ت (400). Continue to **أستغفرك** and غ (1,000) appears too.

A plausible reading is that the speaker enacts the contrast between his own manner of praise and the chapter’s exceptionally restrained language. But he never points to **الفرد** by name. The [preceding paragraph](https://portlandiator.github.io/PI_browser/?id=BB00041&paragraph=68&lang=original) already asks forgiveness three times for mentioning God. The following words broaden the request to all that the speaker has said. This gives a second reading. Any human description falls short.

## A successful guess that taught us less than it seemed

We knew the name. Following the [plan](one-name-plan.md), we covered one word between **الواحد الأحد** and **الصمد**. Readers had to return a single written word or abstain. The chapter was visible. The direct question was whether the explanation about letters helped.

| Context supplied to fresh Claude Code sessions | Correct word |
|---|---:|
| Through the request for forgiveness, no explanation | 4 of 4 |
| Shorter explanation following the image | 2 of 2 |
| Longer inventory reading | 2 of 2 |

**The ordinary formula was sufficient.** All [13 instances with exactly one intervening word](data/one-name-gaps.csv) in the two prepared panels have **الفرد**. Ten are in eight families in the Báb’s panel and three in three families in Bahá’u’lláh’s. The very [opening of this prayer](https://portlandiator.github.io/PI_browser/?id=BB00041&paragraph=2&lang=original) already gives it. Ibn Ṭāwūs transmits the same four names together in [Iqbāl al-aʿmāl, vol. 3, p. 201](https://najafdesertlibrary.com/book/%D8%A5%D9%82%D8%A8%D8%A7%D9%84-%D8%A7%D9%84%D8%A3%D8%B9%D9%85%D8%A7%D9%84/v/3/p/201). Reversing the final two also occurs, once in [each](https://portlandiator.github.io/PI_browser/?id=BB00190&paragraph=2&lang=original) [panel](https://portlandiator.github.io/PI_browser/?id=BH00387&paragraph=2&lang=original). Omitting the intervening word gives 10 and 12 occurrences. One cannot infer a missing word until one knows there is a gap.

Four further sessions got the intact passage without any suggested name. All four pointed out the rāʾ of al-Fard. Some also explicitly pointed to the tāʾ of **أنت**. These were two prompts on two readings of one passage. One question invited examination of any numerical claim. The other asked about the words following the quotation. This is evidence for the readability of the interpretation, not a vote establishing the author’s intent. See [conditions and hashes](data/one-name-readers.csv).

## Can this be a rule against a divine name?

**No.** The [very next paragraph](https://portlandiator.github.io/PI_browser/?id=BB00041&paragraph=70&lang=original) cites **لله الواحد القهار** (Q 40:16), another divine description containing rāʾ. The Báb also uses **الفرد الأحد الصمد** in a [prayer in the Bahá’í Reference Library](https://www.bahai.org/fa/library/authoritative-texts/the-bab/selections-writings-bab/8) in language recalling this chapter.

Of the 13 four-name invocations, only this one has **أستغفرك** in the next ten words. Among the five complete recitations of Q 112 found in the [quotation test](two-limits.md), only this same case has the plea within ten words, followed in the local passage by a discussion of letters and number. Adding wāw or fāʾ to the plea did not produce another. The [counts](data/one-name-counts.csv) include the exact form, optional preceding wāw on the first title, individual words and comparators. The broader number and letter matches use fragments within forty words. They overcount other senses.

There is also positive evidence for these distinctions. [BB00067 ¶6](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=6&lang=original) says **لن يعرف بالعدد** (“He will not be known by number”) just before a string of names including al-Fard. [BB00016 ¶44](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=44&lang=original) and [BB00003 ¶3761](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3761&lang=original) discuss the name in connection with a point and numerical ranks, without the same objection. The latter two deserve separate study. All [proximity candidates](data/one-name-number.csv) are retained, including unrelated words.

The modest conclusion is local. The prayer points to a difference in the letters we can verify. The jump from that difference to a particular explanation for seeking forgiveness is our interpretation. **No missing name required arithmetic to restore.**

## Check the result

Use Python 3.12 and the same [prepared originals](README.md#replay) in `RAW`. The private directory contains the text windows. Do not distribute it with these tables.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/one_name.py" "$RAW" "$O" "$O/private"
for f in counts gaps limits list number sites
do
    cmp "$D/data/one-name-$f.csv" "$O/one-name-$f.csv"
done
```

[Letter-by-letter comparisons](data/one-name-list.csv) · [Invocation and recitation locations](data/one-name-sites.csv) · [Window locations for the parallel search](data/one-name-limits.csv). These last positions are indexed in file order starting at one for the [reader review](data/highest-readers.csv). The two central positions are 37 and 38. The reader tables record judgments of the listed sessions, not computational regenerations.
