# Are the Báb’s letter meanings a key to Bahá’u’lláh’s?

The Báb often says what a letter stands for: “the Dál is His nearness”, “the Wáv is guardianship”. Collected, these sayings look like a key. I collected them all with a fixed search and tested the key on the letters that Bahá’u’lláh explains.

**Result: no. It is not a fixed key, even for the Báb himself.**

- **The key fails.** Of 26 letter meanings in Bahá’u’lláh’s texts it gives one. Chance alone would give about five.
- **The older Shí‘í key fails too.** It gives none of the 26.
- **The Báb gives one letter many meanings.** Alif has 56 in his texts and Há’ 30. Only 84 of his 318 meanings come back in a second text of his.
- **Both authors say why.** Each explains the same letter again “in another station”.
- **One passage does use letters as a key, and says so.** Bahá’u’lláh reads the order of the Báb’s name, ‘Alí before Muḥammad, from the letters الم at the head of the Qur’an’s second chapter. I found this while checking places. It was not a prediction of the test.

So the Báb’s letter meanings should not be used to spell out a letter that Bahá’u’lláh leaves unexplained.

## The test

[`extract.py`](extract.py) found 643 passages by the Báb and 546 by Bahá’u’lláh that name letters close to one another or to a word for “letter” or “meaning”. Two model readers read every passage, shuffled and without the author’s name. They wrote down each letter that stands for something, and its meaning ([instructions](reader-instructions.md)). Of the 482 meanings found by either reader, both gave 385. Only those are used.

The [protocol](protocol.md) was fixed before any of Bahá’u’lláh’s passages was read. Chance was made hard to beat. Many meanings begin with their own letter, so chance also draws words that begin with that letter. The second test sets the Báb’s key against the meanings in two traditions of the alphabet, the tradition of the Basmala and the saying on the word ‘abd.

| Test | Result | p | Adjusted p |
| --- | --- | ---: | ---: |
| 1. Is the meaning in the Báb’s key more often than by chance? | 1 of 26, against 5.0 expected | .999 | 1 |
| 2. Is the Báb’s key right more often than the traditional key, both cut to the same length? | neither is ever right | 1 | 1 |

A hit needed both. The one match is Alif for the oneness of God (الأحدية), in [BH00020 ¶40](https://portlandiator.github.io/PI_browser/?id=BH00020&paragraph=40&lang=original) and [BB00014 ¶79](https://portlandiator.github.io/PI_browser/?id=BB00014&paragraph=79&lang=original).

Other ways of counting agree. One unit per text gives 1 of 11. Counting what either reader found gives 7 of 41 against 8.8 expected. Matching by root consonants gives 5 of 26 against 6.9 ([`result.json`](result.json)).

**How firm is it?** If the key were right half the time, the test would have shown it 96 times in 100. If it were right 30% of the time, only 37 times in 100. The true share is unlikely to be above 17%, if the 26 meanings are taken as separate cases.

## The same letters in both authors

| Letter | Bahá’u’lláh | The Báb, in the most texts |
| --- | --- | --- |
| ا | divinity, oneness, the white earth, completion, rising, making manifest | appearance, fire, Muḥammad, command, will |
| ل | guardianship (two texts), hidden knowledge, establishing | banner, kindness, link, ‘Alí |
| م | prophethood, the reality of Muḥammad, the Giver, the four pillars | glory (four texts), Fáṭimah |
| ه | the hidden, the eye of the temple of letters, the family of the cloak | unity (four texts), spirit, gate |
| و | the manifest, the creation of the heavens | guardianship (four texts) |
| ن | the bounty of love | light (three texts), will |

The sharpest contrast is guardianship, ولاية. For Bahá’u’lláh “the Lám is the letter of guardianship”. The Báb gives that meaning to Wáv, the letter it begins with, in four texts, and to Lám in none of the meanings collected. He does once call Lám the letter of ‘Alí, which is close in sense ([BB00008 ¶6](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=6&lang=original)). The test counts words and not ideas, so it misses that.

**Both say that a letter has more than one meaning.** The Báb writes of the Wáv that “this letter has many stations” ([BB00010 ¶135](https://portlandiator.github.io/PI_browser/?id=BB00010&paragraph=135&lang=original)). In one commentary Bahá’u’lláh explains الم three times over, each “in a station” of its own ([BH00020 ¶¶27 and 40](https://portlandiator.github.io/PI_browser/?id=BH00020&paragraph=27&lang=original)).

**The Báb is not random either.** When his meanings are dealt out again within each text, 32 of 318 come back in another text by chance, against the real 84 (p = .0001). Most of that is the habit of using a word that begins with the letter. For the 178 meanings that do not, it is 28 against 20 (p = .04, noticed afterwards and not corrected).

## A name read from three letters

In his Commentary on the Disconnected Letters, Bahá’u’lláh gives a rule for الم and then uses it. In my translation:

> … by the Lám the guardianship of His guardian, for the Lám is the letter of guardianship, if you but knew it, and by the Mím the prophethood of His beloved, for it is the letter of prophethood … And He put the letter of guardianship before the letter of prophethood, that those who have hearts may testify that this is good news … that He who comes after Muḥammad puts, in His mighty name, the name of guardianship before the name of prophethood, as you know in “‘Alí before Muḥammad”. ([BH00020 ¶¶40–41](https://portlandiator.github.io/PI_browser/?id=BH00020&paragraph=41&lang=original))

| Step | What he says |
| --- | --- |
| Key | ل is guardianship, so ‘Alí. م is prophethood, so Muḥammad. |
| Order | In الم the Lám stands before the Mím. |
| Reading | ‘Alí, then Muḥammad: ‘Alí-Muḥammad, the Báb |

The passage stands in two copies I could check: [the print, Má’idiy-i-Ásmání 4, p. 68](https://reference.bahai.org/fa/t/b/MAS4/mas4-68.html), and the manuscript [INBA 36, p. 227](https://afnanlibrary.org/d/inba_v036/?page=228). Both agree with the typed text in the words quoted, apart from a small difference in one verb in the manuscript.

This is the clearest case so far in this project of an author giving a key, an order and the name that results. It is an open reading, printed long ago, and no hidden message was recovered by this study. Three cautions apply.

- **It cannot be tested further on the Qur’an.** Eight chapters open with both letters (الم six times, المص and المر), and Lám comes first in all of them. There is no case in which the order could have gone the other way.
- **The Báb’s reading of the same letters is different.** For him الم is Muḥammad, ‘Alí and Fáṭimah, in that order ([BB00008 ¶6](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=6&lang=original)). The two agree on Lám and not on Mím.
- **The name was known beforehand.** He explains why the letters fit it. He does not say that a reader could have found it from them.

## Limits

- **Few places.** Bahá’u’lláh seldom explains letters. Most of his 546 passages only use letters as short forms of people’s names and places, or name the Káf and Nún of “Be”. Ten of the 26 meanings come from one commentary. The protocol asked for at least 10 texts and there are 11, three of which have only a saying that he quotes from Shaykh Aḥmad (“the Alif is completion”). Without it there are 23 meanings in 8 texts, still with one match.
- **The search misses some places.** The letters of the Temple in the Súriy-i-Haykal, which he addresses one by one, are not among the meanings. They were [tested before](../order/temple-plan.md): two of four initials and one of four words agreed. Letters written as single characters are missing too.
- **Model readers.** All readers were copies of Claude Opus 5.5, so their agreement is not that of two people. I checked all 23 of Bahá’u’lláh’s passages with a meaning and 28 of the Báb’s 318. Some choices are open to doubt, such as “the eye of the temple of letters”.
- **Typed texts.** Apart from the passage on الم no manuscript was consulted. At least one of the Báb’s words looks like a typing error (قبر for Ṣád).
- The traditional key was copied from a [web edition of Ma‘ání al-Akhbár](https://thaqalayn.com/chapter/28/1/24). The wording on ‘abd is the one the Báb quotes.
- I checked the manuscript page myself, knowing what it should say. The translations are the model’s and no person has checked them. I could not open Stephen Lambden’s page on this commentary, which may already discuss the passage.

## What to check next

1. Whether Bahá’u’lláh or the Báb reads a name from the order of letters in any other place. The pattern to look for is a letter called “the letter of” something, followed by words for before and after. This has since been [searched](../letter-rank/README.md). The Báb gives the two letters of كن to ‘Alí and Muḥammad, in both directions, and does not call it a name.
2. Two people who read Arabic could mark the passages in [`passages.csv`](passages.csv).

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 extract.py COLLECTION
python3 score.py COLLECTION
python3 after.py
```

[`reading-1.tsv`](reading-1.tsv) and [`reading-2.tsv`](reading-2.tsv) hold what each reader wrote, [`bab-key.csv`](bab-key.csv) the Báb’s meanings with their texts, and [`tested.csv`](tested.csv) the 26 meanings tested. [`frozen.sha256`](frozen.sha256) has the hashes of the protocol, the instructions, the scripts and the passages as they stood before the reading. The addendum was added to the protocol later.
