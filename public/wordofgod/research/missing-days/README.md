# A search for the missing days, and the Báb’s rule of two oceans

The printed Book of Five Modes lacks five of the seventeen days named in the Báb’s [register](../day-register/README.md). I searched his other texts for pieces of them. None was found. The one candidate turned out to be something else that matters more to this project: a text in which the Báb gives a rule for reading and works it through, line by line.

**Result.**

- **No piece of a missing day was identified.** No text in the collection opens with the names of days 8, 13, 15 or 16, apart from one section of a visitation. One commentary has the name of day 10, but it is unlike the known pieces.
- **The Báb states a reading rule.** The same words have one meaning “in the ocean of names”, where they speak of God, and another “in the ocean of creation”, where they speak of God’s Manifestation in that age. In BB00654 he reads the first surah of the Qur’an this way for each age and says that all books are to be read so.
- **It is an open rule of interpretation and not a cipher.** It changes whom a passage is about. It gives no hidden words.
- **One link to Bahá’u’lláh is direct.** BB00654 puts David before Moses. Bahá’u’lláh reports being asked several times why the Báb did so, and he answers.

## The search and the test

[`find.py`](find.py) looked for the names of days 8, 10, 13, 15 and 16 after «بسم الله», and for one fixed phrase of each of the five modes. Those phrases find 41 of the 59 known pieces tested. Fifteen texts have the name of day 10, «الأعظم». Only [BB00654](https://portlandiator.github.io/PI_browser/?id=BB00654&paragraph=1&lang=original), a commentary of 1,842 words, has the length of a piece.

The [protocol](protocol.md) was written before I had read more than its first lines. The test compares letter groups inside words, with opening formulas removed. All twelve known commentaries, each left out in turn, resemble the other eleven more than 95% of the Báb’s other texts do.

| Comparison for BB00654 | p |
| --- | --- |
| As planned, against 261 other texts | .61 |
| As planned, against 17 texts of the same late style | .78 |
| On the commentary score alone, chosen afterwards | .29 |

The planned comparison was badly built. By its rule the known commentaries would have failed too, so only the last line carries weight. There BB00654 scores 0.083, and the lowest of the twelve known commentaries scores 0.101. It also lacks the rule about “that Letter”, which four of the twelve known commentaries have. Two letters with the same divine name, BB00243 and BB00264, also missed. This speaks against BB00654 as the commentary of day 10. It does not exclude it, because the text repeats the words of one surah again and again, which the known pieces do not.

## The rule of two oceans

BB00654 opens by saying that all books from God are one book, as the sun of every day is one sun. Then, in my translation:

> I will teach you the essence of the explanation in one surah of the Qur’an, so that you may grasp by it all the books, from the beginning that has no beginning to the end that has no end. ([¶3](https://portlandiator.github.io/PI_browser/?id=BB00654&paragraph=3&lang=original))

In the ocean of names, he goes on, God has always had the names the Merciful, the Lord and the King. But this knowledge “does not settle and does not profit you” until it is seen in the ocean of creation ([¶5](https://portlandiator.github.io/PI_browser/?id=BB00654&paragraph=5&lang=original)). He then rewrites the surah for the Psalms, the Torah, the Gospel, the Qur’an, the Bayán, and the ages after it. The pattern stays the same:

| The surah | In the ocean of creation |
| --- | --- |
| In the name of God | in the name of the Manifestation of that age |
| the Merciful, the Compassionate | mercy of grace to believers, mercy of justice to others |
| King of the Day of Judgement | king of the day of his appearance, until the next one |
| Thee alone we worship | thee I obey, joining no one to thee |
| those whom Thou hast favoured | those who believed in him |
| those who have earned wrath, those astray | the people of the books before, who stayed behind |

For the day of the Bayán the name is “Nabíl after ‘Alí”, that is ‘Alí-Muḥammad, the Báb, since نبيل and محمد are both 92. For the next age it is Him Whom God shall make manifest, and those who stay behind are then people of the Bayán and of the Qur’an ([¶12](https://portlandiator.github.io/PI_browser/?id=BB00654&paragraph=12&lang=original)). At the end he says: “the meaning of all the books is like this” ([¶19](https://portlandiator.github.io/PI_browser/?id=BB00654&paragraph=19&lang=original)).

**He uses the rule elsewhere too.** In 651 texts the ocean of names appears 67 times in 13 texts, and the ocean of creation 35 times in 12. The clearest case is the commentary on the Temple of Religion, on the words “Glorified be God”:

> … God is sanctified above the praise of what He has created, if you look in the ocean of names. And if you travel in the ocean of creation, the meaning of that word is that Him Whom God shall make manifest is sanctified above the praise of what He has created. ([BB00027 ¶48](https://portlandiator.github.io/PI_browser/?id=BB00027&paragraph=48&lang=original), [photograph, p. 14](https://bayanic.com/lib/scan/sacred/Point/Din/Tafsir/TFS14.jpg))

[`rule.csv`](rule.csv) has nine places where he gives both readings, and [`oceans.csv`](oceans.csv) has every place. In one he says that on the day of Him Whom God shall make manifest the ocean of names is the better of the two ([BB00005 ¶1099](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1099&lang=original)).

**Bahá’u’lláh does not use the pair.** In 11,661 texts he has the ocean of names 32 times, often with a ship sailing on it, and the ocean of creation never. I searched for those words only. That the names of God are applied to His Manifestation is a well-known teaching of both, so finding it in his writings would not show that he took it from this rule. I therefore did not count such passages as a test.

## David before Moses

BB00654 takes the Psalms first and then “the day of Moses”. Bahá’u’lláh writes that the people of the Bayán had asked several times about this: David, who has the Psalms, came after Moses, but the Báb mentioned him before Moses, against all the books. He answers that one should not object to the One whom God has adorned with the greatest infallibility, and should accept what appears from him ([BH00018 ¶28](https://portlandiator.github.io/PI_browser/?id=BH00018&paragraph=28&lang=original)). ‘Abdu’l-Bahá later explained that [there were two Davids](https://www.bahai.org/library/authoritative-texts/abdul-baha/additional-tablets-extracts-talks/366110884/1), one before Moses and one after. Neither names the text of the Báb that was meant.

| Order | Places in the Báb’s texts |
| --- | --- |
| David, then Moses | BB00003 ¶5166, BB00005 ¶¶1483 and 1487, BB00063 ¶13, BB00066 ¶28, BB00118 ¶20, BB00193 ¶12, BB00654 ¶¶5–7, BB00680 ¶5 |
| “Between Moses and David” | BB00005 ¶¶673 and 1054 |
| Unclear | BB00015 ¶27 |

So this was no slip in one tablet. He says it in eight texts, and it is the David of the Psalms that he means. Two give the same time for it: 500 years from David to Moses and 500 from Moses to Jesus, once in words (BB00118) and once as “the number of the name المتين”, which is 500 (BB00680). The Book of Five Modes has both orders. The [print of ¶1054](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj318.jpg) agrees with the typed text, so only an older copy can show whether a scribe changed the order there. [`david.csv`](david.csv) has the passages.

## The date of BB00654

The catalogue places it in the Isfahan period, 1846–47. It is probably later. It speaks of those who “were given the Bayán” as a book, of the Point of the Bayán, of Him Whom God shall make manifest and of the first Váḥid, and it opens with a doubled divine name. Of 651 texts only this one and the Book of Five Modes, of 1850, have all five ([`dating.csv`](dating.csv)). The four texts with four of them are from Mákú and Chihríq. BB00063, the other Isfahan text with several of them, may also be late.

## Limits

- **BB00654 was read only as a typed text.** The catalogue’s link to its manuscript is dead. The folder that seems to replace it has eight pages of other texts. The typed surah lacks the second “the Merciful, the Compassionate” and has other slips.
- The photographs checked are BB00027, pp. 13 and 14, and one page of the print of BB00005. The scan of BB00027 is a modern copy.
- The rule, the passages on David and the date were all noticed after the tests. No p-value belongs to them.
- The translations and the table of the surah are a language model’s, Claude Opus 5.5. No person has checked them.
- I found no earlier discussion of this rule in BB00654 in one web search. I have not searched the Persian literature. Another, early commentary by the Báb on the same surah (BB00032) is well known and should not be confused with it.

## What to check next

1. A manuscript of BB00654, to confirm ¶¶3, 5 and 19 and to see what stands beside it.
2. A fair test of the rule across the two authors. (Done in another form: [the rule does no better than a plain reading](../two-oceans/README.md).) Take a verse that Bahá’u’lláh explains clause by clause. Let a reader who has not seen his explanation apply the rule, and another apply a plain reading. Then let judges who do not know which is which compare both with his text. The rule is useful only if it does better than the plain reading, since the teaching behind it is shared.
3. BB00005 ¶¶673 and 1054 in an old copy: which prophet stands first?

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md). Typed volumes can be added after it for `find.py`. *Added 18 December 2026:* [`candidates.csv`](candidates.csv) was made with ten, in this order: INBA 29, 3, 62, 69, 53, 67, 82, 86, 91 and 1 (its part of the Book of Five Modes), as listed in an [earlier coverage table](../ya-source/coverage.csv). Four of them have a fixed phrase: INBA 29, 3, 82 and 1. Without them the file has only the texts of the collection.

```sh
python3 find.py COLLECTION TYPED_VOLUMES
python3 likeness.py COLLECTION
python3 after.py COLLECTION
python3 oceans.py COLLECTION
python3 dating.py COLLECTION
```

[`candidates.csv`](candidates.csv) has the texts with a fixed phrase, [`scores.csv`](scores.csv) the likeness of every text, and [`result.json`](result.json), [`after.json`](after.json), [`oceans.json`](oceans.json) and [`dating.json`](dating.json) the totals. [`frozen.sha256`](frozen.sha256) has the hashes of the protocol and the script as they stood before the test was run. The addenda were written afterwards.
