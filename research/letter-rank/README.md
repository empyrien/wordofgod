# Does the order of letters follow the order of rank?

In the letters الم at the head of the Qur’an’s second chapter, Bahá’u’lláh sees [‘Alí before Muḥammad](../letter-meanings/README.md), the name of the Báb. The letter of guardianship stands there before the letter of prophethood. This study asks whether the two authors usually keep to the order of rank when they explain letters, so that a reversal would be a sign. It also looks for other places where they draw a meaning from a letter’s place.

**Result: the test could not be made, but the search found a second passage of this kind, by the Báb.**

- **Too few cases.** Both readers found only four usable words by the Báb and one by Bahá’u’lláh. The protocol asked for five from each.
- **A second passage.** In a commentary on “Be, and it is” the Báb calls the Káf of كن the letter of ‘Alí and the Nún the letter of Muḥammad. “In the arc of descent” he turns this round.
- **He does not call this a name.** In الم Bahá’u’lláh says whose name the order gives. The Báb says nothing like that about كن.
- **It is no key.** If one word can be read in both directions, its order alone cannot show which person comes first. A search of Bahá’u’lláh’s texts in the collection found no mention of the two arcs.

No hidden message was recovered.

## The Báb on the two letters of كن

[BB00657 ¶¶20–21](https://portlandiator.github.io/PI_browser/?id=BB00657&paragraph=21&lang=original) first reduces all letters to two persons, Muḥammad and ‘Alí. Then, in my translation:

> All existence, unseen and seen, is those two lights and these two names. The Káf is the letter of ‘Alí and the Nún the letter of Muḥammad. When you regard the arc of descent, the Káf is the letter of Muḥammad and the Nún the letter of ‘Alí. The first is the Will and the second the Purpose.

| Way of looking | ك, first | ن, second |
| --- | --- | --- |
| No condition stated | ‘Alí | Muḥammad |
| “The arc of descent” | Muḥammad | ‘Alí |

Two readers who were not told what to look for both preferred this reading. Both also gave the other one, in which “the arc of descent” belongs to the first pair. The typed text has «بالكاف» where the sentence seems to need «فالكاف», “then the Káf”. The opposite arc, of ascent, is not named here, and giving it the first pair would be a guess.

**Is this the Báb’s own name?** The order ‘Alí, Muḥammad is that of his name, and five paragraphs earlier he says that God “made my name plain in the number of the Lord”. Both ربّ and علي محمد are 202. But he does not connect the two statements. Both readers answered that the passage does not say that the order of the letters gives anybody’s name. I leave it there.

The other sums in the commentary work too ([`after.json`](after.json)). “The meaning of the Há’ is the word Báb”: both are 5. The letters of علي and محمد are seven together, like the seven stages of creation, and the last of these, كتاب, ends in اب.

## The same device with Lám and Alif

In [BB00067 ¶28](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=28&lang=original) the Báb asks why denial comes before affirmation in “there is no god but God”.

| Arc | Order | Words | Meaning |
| --- | --- | --- | --- |
| Descent | Lám before Alif | لا | the dominion of Iblís |
| Ascent | Alif put first | الّا الله | the dominion of the family of Muḥammad |

The typed text says that the Alif comes before “God” (الله). One reader suspects a slip for “before the Lám” (اللام), which would make the reversal exact. The other keeps the text, with doubt.

He mentions the arcs at 16 places in 9 texts, four of them with letters named beside ([`arcs.csv`](arcs.csv)). In the same search Bahá’u’lláh’s texts have none.

## The planned test

[`screen.py`](screen.py) found 226 passages, 112 by the Báb and 114 by Bahá’u’lláh. Two readers read them all without knowing the authors or the question. The [ranks](meanings.csv) were God, Muḥammad, ‘Alí, Fáṭimah, the Imáms and their followers, and were fixed in the [protocol](protocol.md).

| Text | Word | Order of meanings | Pairs in order of rank | Reversed |
| --- | --- | --- | ---: | ---: |
| [BB00008 ¶60](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=60&lang=original) | اولئک | Muḥammad’s prophethood, his successors, the followers | 3 | 0 |
| [BB00067 ¶25](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=25&lang=original) | the Alifs of the Basmala | oneness of God, prophethood, guardianship | 3 | 0 |
| [BB00032 ¶73](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=73&lang=original) | a series of letters | lordship, guardianship | 1 | 0 |
| [BB00657 ¶21](https://portlandiator.github.io/PI_browser/?id=BB00657&paragraph=21&lang=original) | كن | ‘Alí, Muḥammad | 0 | 1 |
| [BH00020 ¶27](https://portlandiator.github.io/PI_browser/?id=BH00020&paragraph=27&lang=original) | الم | divinity, guardianship, prophethood | 2 | 1 |

For the Báb this is 7 pairs of 8. Even if the test had been allowed, it would have missed its limit (p = .049, adjusted .097). So the idea that order of rank is the rule is neither supported nor refuted. The one unit by Bahá’u’lláh comes from the commentary that raised the question.

**The two reversed words put ‘Alí before Muḥammad.** In each case the author remarks on the order himself. Two cases are too few to call this a habit.

## Other remarks on a letter’s place

Both readers found such a remark at nine places, eight by the Báb and one by Bahá’u’lláh ([`places.csv`](places.csv)). Examples:

- The last letter of محمد has to be Dál, so that the stage of earth is reached ([BB00014 ¶57](https://portlandiator.github.io/PI_browser/?id=BB00014&paragraph=57&lang=original)). This belongs with the [letters as elements](../letter-recipes/README.md).
- In the Basmala Sín follows Bá’, because Wáv (6) raised to the tens is Sín (60) ([BB00067 ¶24](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=24&lang=original)).
- Of the Alif between Lám and Mím Bahá’u’lláh says that it cannot be grasped by knowledge ([BH00020 ¶43](https://portlandiator.github.io/PI_browser/?id=BH00020&paragraph=43&lang=original)).

Each remark has its own reason. I see no common rule that could be carried to another text.

## Limits

- **BB00657 is known here from one typed text.** The catalogue names only a printed source for it, and no manuscript was seen. The reading of ¶21 depends on one letter, ب or ف.
- The screen needs the spelled-out names of letters and the usual words for the ranks. Letters written as single characters are missed.
- All readers were the same language model, Claude Opus 5.5, as the investigator. No person has checked the translations.
- I did not search the literature. The two arcs are an older idea, and others may have discussed this passage.

## What to check next

1. **A manuscript of BB00657**, for «فالكاف» or «بالكاف» in ¶21.
2. BB00067 ¶28 in a manuscript, for الله or اللام. The catalogue lists a Princeton copy (PR02, ff. 60–63).

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 screen.py COLLECTION
python3 score.py
python3 arcs.py COLLECTION
python3 after.py
python3 show.py COLLECTION BB00657 20 21
```

[`read-1.jsonl`](read-1.jsonl) and [`read-2.jsonl`](read-2.jsonl) are the readers’ lists ([instructions](reader-instructions.md)). [`units.csv`](units.csv) has the words used and [`result.json`](result.json) the counts. [`frozen.sha256`](frozen.sha256) has the hashes of the protocol, the instructions, the passages and the scorer from before the scoring, and at the end that of the protocol with its addendum.
