# Protocol: instructions to read letters or numbers

Written on 13 December 2026, after the places had been found and counted and before any of them was read.

## Question

The [study of hidden things](../hidden-claims/README.md) found that the authors almost never say that a hidden meaning is to be found by letters. It asked for a wider search. Does the Báb or Bahá’u’lláh anywhere tell a reader to take letters or numbers out of a text? If so, out of what, by which steps, and is the result given? Only an instruction that can be used on an ordinary passage, and whose result is not already stated, would give a reading rule for the project’s question.

## What I knew before

I have seen counts of places and of the words that matched, and no place. I know the passages of earlier studies: the [number riddles](../number-riddles/README.md), the [recipes of the elements](../letter-recipes/README.md), the [called letters](../name-code/README.md), the verses of Akhláṭí and the Báb’s [letter answers](../bab-answers/README.md).

## Sample

[`extract.py`](extract.py) takes two kinds of place from the Partial Inventory collection.

- **Command.** One of a fixed list of Arabic or Persian commands and conditionals for taking, counting, adding, dropping, multiplying, reversing, writing or looking, with a letter, a number, a dot or a letter’s name within four words after it. In Persian the letter may also stand before.
- **Place.** “First”, “last”, “head” or “middle” next to a word for a letter, or “the beginnings” or “the ends” of words, verses or lines.

A new place must be at least 40 words after the last, and repeated wording is dropped. This gives 263 places: 216 in 83 texts of the Báb, 47 in 34 of Bahá’u’lláh. The order is shuffled and the author is not named. The list was widened once after the first count and before any place was read, to leave out words that only look like letters, such as “eye”, and to add the second kind.

**How much does it catch?** [`recall.py`](recall.py) counts how many paragraphs that earlier studies cite for a letter or number reading hold a place of this sample. It is run before the readers’ files exist.

## Reading

Four readers, two for each half, follow the [instructions](reader-instructions.md). They are not told the author or the tests. They are the same language model as the investigator. A code counts when both give it. I read in its context every place that either reader calls an instruction.

## Counts and tests

1. **The two authors.** Share of texts in the sample with at least one instruction, Fisher’s exact test, two-sided. The texts are few and of different kinds, so this says little about the authors’ intentions.
2. **Does the sum come out?** For every instruction with a stated result, the steps are carried out with the standard abjad. It is a count without a p-value.
3. **A trial of any rule found.** A rule qualifies when both readers code the source `passage` and the reach `general`, and I can state it without a choice of my own. It is run on Bahá’u’lláh’s [39 sentences](../asked-sentences/answers.csv) with known answers. A hit is the key term of his answer in the output. The comparison gives each sentence the key terms of the others, 9,999 times, one-sided. Holm’s correction is made over test 1 and all rules tried.

## What counts

- **A hit** is a qualifying rule with adjusted p < .05 in the trial. It would then be tried on fresh texts.
- **No qualifying rule** is a miss for the idea that the authors teach a reader to draw a further text out of an ordinary one. The list of what they do teach is then the result.
