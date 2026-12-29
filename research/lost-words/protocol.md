# Protocol: does Bahá’u’lláh quote words of the Báb that no known text has?

Written on 14 December 2026, before any of the passages was read.

## The question

Bahá’u’lláh often says that the Báb “said” or “sent down” something and gives the words. An [earlier study](../bab-quoted/README.md) looked only at quotations that match a text of the Báb’s in the collection. This one starts from the other side. It takes the places where Bahá’u’lláh names the Báb as the speaker, and asks which of the quoted words are missing from every text of the Báb’s that can be searched here.

Such words may be a piece of a work that is lost or not typed, or they may be a free wording of a text we have. This study tries to tell the two apart. If a piece of the first kind is found, words of the Báb are recovered from Bahá’u’lláh’s text. That is the plain sense of “an additional passage”, and no cipher is involved.

## What was seen before this was written

Only counts: about 440 places with a title of the Báb’s near a word of saying, and the sizes of the two authors’ texts. The collection has texts for 651 of 660 works by the Báb, about 1.64 million words where the catalogue counts 2.06 million. So about a fifth of his catalogued words are not there, beside works that the catalogue does not know.

## Places

`extract.py` looks in all 11,661 texts by Bahá’u’lláh in the pinned collection.

- **The Báb.** One of his personal titles (the Point of the *Bayán*, the Primal Point, the Most Exalted, the Herald, “My previous Manifestation” and the like) with a word of saying or sending down at most 14 words after it or 4 words before it. The words “in the *Bayán*” alone do not count, since they also mean “in explaining”.
- **The Qur’an, for comparison.** The word *Furqán* or *Qur’an*, or “He says, exalted be He”, with a word of saying in the same distance.
- Places less than 60 words apart are one place. Where the 60 words after the cue are the same in several texts, one is kept, the first by catalogue number, and the others are counted.

## First step, by script

If eight words in a row among the 90 after the cue stand in a text of the right source, the place is **found**. The right source is the Báb’s 651 texts for one kind and the Qur’an for the other. Spelling rules are those of the [changed-word study](../changed-word-reading/README.md).

## Second step, by readers

All remaining places of the Báb’s, up to 260, and 120 of the Qur’an’s are drawn at random and mixed. Two model readers, started afresh, read each place. They are not told the question, or that anything has been searched. They say whose words are given, whether they are given as his words or only reported, and where they begin and end ([instructions](reader-instructions.md)).

A place goes on if both readers name the expected source, both say that words are quoted, and the stretch that both mark has six or more words. Only that common stretch is used.

## Third step, by script

For each stretch `match.py` finds the most similar place in the right source. The score is the share of its words that stand there in the same order, in a window a third longer than the stretch. To know what chance gives, 2,000 stretches of Bahá’u’lláh’s prose without a cue within 100 words are scored in the same way, against the same source, in four classes of length (6–9, 10–14, 15–24, 25 or more words).

- **Found**: at least .6 and above the 99th percentile of chance.
- **Not found**: at or below the 95th percentile of chance, or below .4.
- **Unclear**: anything else.

## Tests

1. **Are the Báb’s words missing more often than the Qur’an’s?** The Qur’an is complete, so whatever is “not found” there is free quotation or a fault of the method. Share of not found among all places with quoted words, those of the first step included (weighted up if a sample was drawn), Báb against Qur’an. The kinds are dealt again among texts 9,999 times. One-sided, limit .05. **If this fails, the study has no evidence that quoted works are missing**, whatever single cases look like.
2. **Is a missing stretch a fixed text?** For each stretch not found, the same script looks for it in Bahá’u’lláh’s other texts. A stretch that stands in two or more of his texts with a score of .8 or more, in different surroundings, is listed as a **candidate**. The number is compared with the number for Qur’an stretches that were not found. This is descriptive.

## Afterwards

I read every stretch not found in full and look for it in the other typed texts of the Báb’s in the local folder, in the Qur’an and among well-known traditions. Each is reported with its place. Any that speaks of letters, numbers or a way of reading is reported separately, since a rule of that kind would matter most to this project.

## What this cannot show

That words missing here are missing everywhere. Many manuscripts of the Báb’s are not typed. It also cannot show that a quotation is exact: Bahá’u’lláh may quote from memory, and typed texts have faults.
