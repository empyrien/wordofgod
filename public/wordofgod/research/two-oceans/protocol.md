# Protocol: does the Báb’s rule of two oceans predict how Bahá’u’lláh explains a word?

Written on 13 December 2026, before any of the explanations to be tested was extracted or read.

## The question

In BB00654 the Báb gives a rule for reading all sacred books. What is said of God “in the ocean of names” is to be understood “in the ocean of creation” of His Manifestation in each age. He works it through on the first surah of the Qur’an ([earlier study](../missing-days/README.md)). Bahá’u’lláh often says in so many words what a term means: «مقصود از … » in Persian, «المقصود من …» in Arabic. Does the rule, applied mechanically to the term, give the meaning that he gives?

That the names of God apply to His Manifestation is a teaching both authors share. Agreement would therefore not show that Bahá’u’lláh used this text. The test asks something narrower: whether the rule, as a procedure, says **which** term gets **which** meaning, better than a plain reading does and better than answering “the Manifestation” or any other fixed mixture each time.

## What was seen before this was written

The whole of BB00654, which is the source of the rule. For Bahá’u’lláh only counts: in 4,099,335 words «مقصود از» occurs 336 times in 234 texts, and «المقصود من/في» with or without the article 179 times in 172 texts. «يعني» occurs 1,145 times and is not used. I know some of the famous explanations in the Kitáb-i-Íqán from general reading and expect agreement on words such as “resurrection”. A language model cannot unlearn that, so the prediction is made by a table and not by a reader.

## The rule as a table

Each row is taken from the paragraphs cited.

| Code | What the term means in its plain sense | Meaning the rule predicts | Source |
| --- | --- | --- | --- |
| G | God, a name or attribute of God, or something said to belong to God or be done by Him (face, hand, throne, meeting, coming) | M: the Manifestation, prophet or messenger himself | ¶¶5–9 |
| D | The Last Day, resurrection, judgement, the hour | A: the day, age or appearance of a Manifestation | ¶¶5, 9 |
| W | Worship, prayer, or asking help of God | O: obedience or turning to the Manifestation alone | ¶¶9, 12 |
| P | The path, or guidance | L: what is revealed through him, his Book, command or religion | ¶10 |
| B | Believers, the favoured, people of paradise | F: those who recognized or believed in the Manifestation | ¶¶5–12 |
| U | Unbelievers, the astray, those under wrath, people of the fire | N: those who did not accept him, or stayed behind in the earlier religion | ¶¶5–14 |
| X | Anything else: nature, places, people, objects, letters, food, law | no prediction | – |

Paradise and fire as places are not in the surah, so they are X. Their number is reported.

## Sample

`extract.py` takes every «مقصود از» and every «(ال)مقصود من» or «(ال)مقصود في» in Bahá’u’lláh’s texts (BH), with 25 words before and 60 after. Places whose 12 words after the marker are the same as an earlier place are dropped.

1. **Splitting.** A model reader marks for each place whether it explains the meaning of a term (and does not state a purpose, or use «مقصود» as a name for God), and copies out the term and the explanation. Places that are not explanations are dropped and counted. I check 30 places drawn at random.
2. **Terms.** Two readers who do not see the explanations, the author or the question give each term a code G to X by its plain sense.
3. **Explanations.** Two other readers who do not see the terms, the author or the question give each explanation a code: M, A, O, L, F, N, or T (God Himself), S (the soul, heart, knowledge or an inner state), Z (anything else, such as a named person, a place, or a plain thing). They may add a second code if the explanation gives two meanings.

The order is shuffled anew for each. Where two readers disagree on a term, the place leaves the main test. Where they disagree on an explanation, the place stays and counts one half for each code. Agreement is reported with Cohen’s kappa.

## Tests

The places tested are those with an agreed term code other than X.

1. **Is the rule specific?** Score = the share of places whose explanation has the predicted code. The explanations are dealt at random among the same places 99,999 times. This keeps the mixture of meanings, so a rule that only says “the Manifestation” every time cannot pass. Because one text can have many explanations, whole sets are also compared with one place per text (a separate line, not a test).
2. **Is the rule better than the plain reading?** The plain reading predicts that G is explained as T, B as F, U as N, W as O, P as L, D as a literal day to come (Z). For every place where the two predictions differ, count which is right. One-sided sign test.

Holm correction over the two. **A hit** is an adjusted p of .05 or less in both. **A miss** is anything else. If fewer than 20 places have a usable term code, the test is reported as not able to decide.

Before the explanations are coded, `score.py --power` estimates the power of test 1 from the term codes alone, for a rule right in 30, 50 and 70% of places.

## Reported without a test

- The result without the Kitáb-i-Íqán (BH00002), whose explanations are famous and may be known to the readers.
- Each code by itself.
- How many of his explanations the rule does not cover at all.

## What this cannot show

That he took the rule from the Báb. That kind of reading, with the Imam in the place of the Manifestation, is also old in Shí‘í commentary. A positive result would mean that the rule can serve to propose a meaning where Bahá’u’lláh gives none. It would not reveal hidden words.

## Addendum 1: the first sample is too small, and a second is fixed

Written after the splitting and the term codes, and before any explanation was coded or scored.

500 places gave 136 explanations. The two term readers agreed on 134 (kappa .93), and 119 of those terms are outside the rule. Only 15 places can be tested, where 20 were required. **By the protocol the first sample cannot decide.** I checked 30 of the 500 places and so have seen nine of the explanations. I have also seen the 17 terms that at least one reader gave a code other than X.

The second sample uses the marker left out before, «يعني», with «مراد» and «معنی / تفسیر / تأویل» of a saying. To keep the reading small, `extract_more.py` takes only places with a word the rule covers (a fixed list of words for God, the Last Day, worship, the path, believers and unbelievers) among the twelve words before the marker, or after it for the markers that precede their term. The choice looks at the term side only. That gives 287 places in 250 texts. I had seen only these counts.

Splitting, coding, tests and the passing rule stay as they are. Places are kept only if the term itself gets a code from G to U. The main test pools both samples, and the second is also shown alone. If a second-sample explanation shares five words in a row with an earlier one, it is dropped. If fewer than 20 places can be tested after pooling, the result is “not able to decide”.

## Addendum 2: a weakness of test 1, written before the explanations were coded

The term codes are in: 95 places can be tested, 41 of them G, 1 D, 24 B, 17 U, 10 P and 2 W. For B, U, P and W the rule and the plain reading predict the same meaning. Test 1 can therefore pass because “believers” are explained as believers, which says nothing for the Báb’s rule. The two readings differ only for G and D, and there test 2 decides.

So one more comparison is fixed now, outside the passing rule: **is the Manifestation a commoner meaning for terms about God (G) than for terms outside the rule (X)?** One-sided Fisher test on the share of places where both readers give M as the main code. `after.py` also gives test 1 for the G and D places with the plain reading’s predictions, as a comparison.

A correction to addendum 1: the 30 places I checked contained seven explanations and not nine. I have since checked 20 places of the second sample, 19 of them explanations.

## Addendum 3: a third sample, of Qur’an verses

Written after the main test was scored, and before any place of this sample was read. The main test is closed and its result stands: a miss.

On reading the 95 places I saw that most of them explain Bahá’u’lláh’s own phrases. The Báb’s rule is about reading the books of earlier ages. So this is a new test, of the same rule on quoted scripture. I know that the Íqán explains some verses about meeting God as meeting the Manifestation. I therefore expect the rule to do better here, at least in that book.

**Sample.** `extract_quran.py` finds every run of five or more words of the Qur’an in his texts, ignoring the long vowels in spelling. Runs whose first five words occur in more than eight texts are stock phrases and are dropped. A run is kept if a word for “meaning” («مقصود», «مراد», «يعني», «معني», «تفسير», «تأويل», «اراد») stands in the 12 words before or the 40 after. That gives 182 places in 109 texts, 38 of them in the Íqán. Only these counts were seen.

**Splitting and coding** as before, by new readers who are not told the question. The term is taken from the words of the verse. One verse can give up to three terms if its words are explained separately. Terms are coded G to X and explanations M to Z, by two readers each who see only their own list.

**Tests.** (a) Where the rule and the plain reading differ (G and D), the one-sided sign test of the main protocol. (b) Is M commoner for G than for X, both readers agreeing, by a one-sided Fisher test? Holm correction over the two. **A hit** needs both at .05. With fewer than 15 places coded G or D the test cannot decide.

**Reported without a test.** The same without the Íqán, which is the line that matters for whether the rule works outside a famous book. One place per text. And a lenient count in which A (the appearance or day of the Manifestation) also counts as right for G. That last count was suggested by the main test, where four terms about God were explained as His appearance.

## Addendum 4: results, and what was noticed afterwards

Main test: a miss. Verses: a miss. The scores were not changed after they were first computed. `extra.py` was written afterwards. It gives the plain reading’s own score, which addendum 2 promised and `after.py` left out, the lenient count on the main sample, and the power of the Fisher test.

Reading the cited places in context showed one wrong split. Q114b gives the outward sense of “the promised day”, which the Íqán reports and then corrects. It had counted in favour of the rule. It is left in, so the rule’s four places in the sample of verses should be three.
