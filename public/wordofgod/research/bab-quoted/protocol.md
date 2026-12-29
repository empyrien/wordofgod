# Protocol: whom does Bahá’u’lláh find in the Báb’s words?

Written on 14 December 2026, before any passage in the sample was read.

## The question

In the *Persian Bayán* II.2 ([BB00001 ¶148](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=148&lang=original)) the Báb forbids all explanation of his book except one kind. Everything in it that is “of the exalted” is to be referred to Him whom God shall make manifest and his Letters of the Living, and everything else to “the gates of his fire”. The [study that found this](../hidden-claims/README.md) took it to mean that the rule tells a reader *whom* the book speaks of.

Bahá’u’lláh quotes the Báb often. Does he read the quoted words as the rule says? And does the rule do better than the plain sense that the words have where the Báb wrote them?

If it does, it is a reading rule of the Báb’s that demonstrably works on Bahá’u’lláh’s side, and it can be used to propose whom a passage means. It would not reveal hidden words.

## What was seen before this was written

The rule itself, and earlier studies here that discuss a handful of such quotations. From general reading I know that Bahá’u’lláh quotes the *Bayán* to prove his own claim, and I expect many quotations that already speak of the Promised One in the Báb’s own text. Those cannot decide anything, since the rule and the plain sense agree on them. For the sample only counts were seen.

## Sample

`extract.py` compares every text by Bahá’u’lláh in the pinned collection with every text by the Báb, under the spelling rule of the [changed-word study](../changed-word-reading/README.md).

- A match is eight or more words in a row that are not in the Qur’an, not in more than four of the Báb’s texts and not in more than twelve of Bahá’u’lláh’s. Matches at most 25 words apart are one quotation. A text of which more than half is the Báb’s words is a copy and is left out.
- A place enters the sample if it shares at least ten words and has a word such as “he said”, “sent down” or “the Point” among the forty words before it.
- Each paragraph of the Báb’s counts once. If it is quoted in several places, one is drawn at random. This gives **124 places in 57 texts**.
- For comparison, quotations of the Qur’an in the same texts, found by five or more words in a row and the same words of saying: as many from each text as it has quotations of the Báb, where it has that many. This gives **68 places**.

## Reading

Four model readers, started afresh, none of whom is told the question, the rule or the purpose. The instructions are in [`reader-instructions.md`](reader-instructions.md).

- **Two readers of the sources** see the Báb’s own text around each of the 124 passages. They say whom or what the passage is about there, and whether it praises, blames or neither. They are not told that anyone quotes it.
- **Two readers of the uses** see Bahá’u’lláh’s text around all 192 places in mixed order. They say whose words are quoted, whom or what the writer takes them to be about, and by what means. They can recognise the Qur’an. They are not told that the source matters.

## Predictions

| Tone in the source | The rule predicts | The plain sense predicts |
| --- | --- | --- |
| praise or affirmation | D, the Manifestation now present or to come | the code the source reader gave |
| blame or denial | E, those who reject or oppose him | the code the source reader gave |
| neither | no prediction | – |

The rule also allows the Letters of the Living, or believers (V), for praise. This wider form is reported beside the main one and is not a test.

## Tests

A place can be used if both readers of the uses find that words are quoted from the Báb or from an unnamed writer, and neither says that the writer leaves the application open (N). With two readers on each side there are four combinations for a place. Its score is the mean over the four.

1. **Is the rule better than the plain sense?** Score for a place: 1 if only the rule is right, −1 if only the plain sense is right, 0 otherwise, averaged. One-sided sign-flip test, 99,999 draws, over places with a score other than 0.
2. **Is the rule specific?** The mean share of places where the rule is right, against the applications dealt again at random among the same places 99,999 times. A rule that only ever says “the Manifestation” cannot pass this. One-sided.
3. **Does he do this more with the Báb than with the Qur’an?** Share of places applied to D or E, the Báb’s words against the Qur’an’s, with the labels dealt again within each text. Two-sided.

Holm’s correction over the three. **The rule is supported only if tests 1 and 2 both have an adjusted p of .05 or less.** Anything else is a miss. If fewer than 20 places have a score other than 0 in test 1, it is reported as not able to decide.

After the source codes are in and before the uses are scored, `score.py --power` estimates how often test 1 would succeed if the rule were right at 50, 60 and 70% of the places where the two predictions differ and the plain sense at 20%.

## Reported without a test

- Agreement between readers, as Cohen’s kappa.
- Results without the *Kitáb-i-Badí‘* (BH00004), which supplies 30 of the 124 places, and with one vote for each of Bahá’u’lláh’s texts.
- How often he explains the Báb’s words by letters or numbers, or by giving a word a new meaning. I read every such place in full. These are the places a future key should be tried on.

## What this cannot show

That Bahá’u’lláh used this chapter. A writer who claims to be the Promised One would apply such words to himself in any case. The sample also leaves out paraphrase, short quotations and works of the Báb that the collection lacks.
