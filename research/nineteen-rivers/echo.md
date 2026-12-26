# A changing echo after “bear witness”

On [manuscript p. 306, below the rule](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=332), the reader is asked to bear witness. Sky, earth, mountains, minds and waters enter a chain of paired expressions. Read الجبال نسفا وتنسفا and المياه جريا وتجريا. Each time, after و (“and”), the sound returns with a **ت** in front. The imagery moves from the scattering of mountains to the flowing of waters.

How long does this last? In the [Partial Inventory transcription, BH11741 ¶2](https://portlandiator.github.io/PI_browser/?id=BH11741&paragraph=2&lang=original), **sixteen pairs** show the exact change. Fourteen of them form one uninterrupted run. Reaching **nineteen** requires three allowances suggested by this very passage. The count concerns paired expressions. Some can be read as verbal nouns, and the handwriting does not establish nineteen finite verbs.

The [volume’s catalogue title](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=5) identifies writings of the Most Exalted Pen. [Entry 150](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=13) points to p. 306. This supports the traditional attribution to Bahá’u’lláh. We have one identified copy, with no secure composition date or named recipient here. The six-word inventory heading omits words visible before بسم. See the [earlier check of its last word](../order-clues/name-readings.md).

## What the program counted

The [nineteen rows](list/echo-series.csv) give both words, their neighbors and their values. The following numbers refer to those rows. The comparison counts written letters once, ignoring vowel marks and shadda. The value of ت is 400. The conjunction is excluded.

| Members | Reading in the inventory | What it takes to match | Change in value |
|---|---|---|---:|
| 1 | جلا و تجلّى | Allow final alif and yāʾ to alternate | +409 |
| 2 | ظهرا و تظهر | Allow a final alif to drop | +399 |
| 3–16 | شقّا و تشقّا through شهقا و تشهّقا | Prefix ت alone | +400 each |
| 17 | لألأ و تلألئا | Compare hamzas independently of their seats and allow final alif | +410 |
| 18–19 | شهدا و تشهدا then طلعا و تطلعا | Prefix ت alone | +400 each |

Thus a separate test for +400 regardless of spelling picks the same sixteen here. Its success in [the Báb’s *Book of Five Modes*](inside.md) has a different explanation. The relaxed spelling comparison does not change the numerical values.

A break in the grammar matters for counting. After الشهود and its pair comes **خدما و تخدما**, without a fresh noun or introductory و. Count this as pair 13 and there are only eighteen apparent subject groups. The preceding noun could serve twice. A copyist might have skipped something. No word has been supplied. Several pairs cross line endings, and no written numeral marks the end of this series.

Readers of the photograph agreed more readily on the repetition than on the details. A separate Claude Code reading also counted nineteen with this division. At the opening one reader saw a possible جمد وتجمد, another tentatively read جلّا وتجلّا. For the second pair an apparent final alif in تظهرا would change the strict count. In pair 12 one reading suggests تهدیا. In 17 the placement of hamza is uncertain. Even the noun read الكمال at the left edge before pair 19 is hard to resolve. These are readings of the same image. The table uses the transcription throughout, without repairing تشقا to تشققا or changing a doubtful ending to keep the pattern.

## Where it turns

After تطلعا the transcription gives الطلعة غنّا وكفّا and الحور رنّا ودفّا. The first forms from 14 and 15 return in order, with new partners. The last partner has also been read وفا. Then comes what looks like قالا, “the two said.” Who speaks is less clear. Five forms ending in ت follow. The transcription’s انعدمت and انهدمت recall the consonants of 11 and 6 in reverse order. The fourth, انجمدت, might read انخمدت. These uncertainties matter for interpretation. The [three nouns near the turn](three-names.md) lead to a separate comparison.

The [return-order test](resumption-plan.md) recognized the motivating return in a [diagnostic run](list/resume-example.csv). It required two uncommon words from different members to recur without their immediate neighbors, then sought a comparable passage in the same work. After excluding the motivating family, only [26 BH](list/resume-BH.txt), [14 BB](list/resume-BB.txt) and [64 AB](list/resume-AB.txt) families qualified in their respective tests. None reached the required 200. The [analysis](resumption.py) therefore reports no direction.

## Can the heading predict the change?

The [earlier search](motion.md) led to المظهّر المتظهّر in the heading. The [twelve-word prediction](motion-next-plan.md) missed. The next paragraph had already been read when the [longer test](echo-plan.md) was designed. Count disjoint pairs in the same paragraph, with attached or separate و and up to three words between pairs. The letter and direction must stay fixed. [The longest runs](list/echo-stats.csv) here have 14 pairs under strict spelling, 16 allowing changes of ending and 19 also allowing the hamza rule. Reducing the gap to two cuts even the flexible run to 13. The longest [other prefix run](list/echo-signals.csv) at gap three has four, in AB02177.

The first hundred words after the heading pair catch only eighteen of the nineteen flexible pairs. Outside the two motivating families, [53 indexed positions in 21 families](list/echo-markers.csv) yield **no coordinated tāʾ pair** in either direction within the hundred words before or after, even with both allowances. Looking backward from other series, [BB00005 ¶777](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=777&lang=original) has earlier changes in both directions for و. This gives no dependable rule for choosing a direction.

## Literary parallels

The Báb’s [*Qayyúmu’l-Asmá’*, chapter 24](https://oceanoflights.org/bab-joseph-024-ar/) has جلّى فتجلّى with ف where the inventory gives و. The [verse search](list/echo-verses.csv) also finds the splitting sky in [84.1](https://quran.com/84/1), scattered mountains in [77.10](https://quran.com/77/10) and gathered wild creatures in [81.5](https://quran.com/81/5). The later انكدرت recalls the stars in [81.2](https://quran.com/81/2). Those two echoes of sura 81 occur in reverse order. No single sura supplies a longer sequence of the subject–action pairs. The [search](echo_source.py) looks for letter sequences, so الغيب والشهادة repeatedly registers a noun where a verb was sought.

Across the inventory and 53 typed archive volumes, [the wording comparison](list/echo-parallels.csv) found short overlaps elsewhere, but no second occurrence of two neighboring pairs together or of the tested turn to dual speech. Neither isolated pair hit outside BH11741 has both word boundaries. This search uses the inventory’s spellings and ignores spaces. Different readings or unsearched copies could change the result.
