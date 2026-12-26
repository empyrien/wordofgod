# Reading undotted words in order: final plan

Fixed before any run. No output or reading has been seen. This replaces `plan.md` and `study.py`. `final.py` was written without a shell, so it has been checked by reading only.

**Question.** Keep only the words of a paragraph that are written entirely in undotted letters, in their original order. Do they read as one connected Arabic or Persian passage across the words left out, more often than matched forms from the same paragraph do?

`dotless.md` describes a prayer that avoids dotted letters. `verse.md` describes texts that alternate dotted and undotted words, and finds shuffles alone an unconvincing comparison. Neither reads the undotted words of ordinary paragraphs as a sequence.

## 1. Letters and words

| Label | Letters |
| --- | --- |
| Undotted | ا آ أ إ ٱ ء ؤ ئ ٴ ح د ر س ص ط ع ك ک گ ل م و ه ھ ہ ە ۀ ۂ |
| Undotted only as the last letter of a word | ي ی ى |
| Dotted, the complement | ب ت ث ج خ ذ ز ش ض ظ غ ف ق ن پ چ ژ ة ۃ, and ي ی ى before the last letter |

This carries the rule in `old.py` over to written forms. Gaf is undotted. A hamza seat is undotted anywhere, including a ya with a separate hamza mark. Ya is undotted only at the end of a word. ة stays dotted, because `old.py` does not permit it. Vowel marks, tatweel and joiners are ignored.

- An undotted word has only undotted letters. A dotted word has only dotted letters. Mixed words are passed over in both tests.
- A word with a letter outside the table is unresolved and never selected. `summary.json` lists such letters by code point.
- Numerals, punctuation and empty cells keep their place number but are not words. They are never selected or shown, and they do not count as interruptions.

Undotted words are the primary test. Dotted words are a secondary test with their own examples, decks and counts.

## 2. Choosing examples

An example is every undotted word of one paragraph, in order. It must have 8–16 words and at least three separate interruptions, so at least four unbroken runs. There is no window, start or stop to choose.

1. Remove BB00432, BH00002, BH00012 and BH00031, with every other work in their families.
2. Order the eligible paragraphs by SHA-256 of `1357556|pin|paragraph`, lowest first. The seed is the draft's.
3. Go up the list. Take a paragraph if its panel has room, its family has not been used and its string is new. Strings that differ only in vowel marks or letter variants count as the same.
4. Stop at 14 BH, 10 BB and 6 AB. Repeat separately for dotted words.

Readability, the words that follow and the availability of a control play no part. A panel that runs short stays short.

## 3. Forms

Each example gives up to six strings with the same number of words, all from its own paragraph.

| Form | How it is made |
| --- | --- |
| `candidate` | The selected words in their original order |
| `shuffle` | The same words in a hash-chosen order, different from the candidate, reversal and run swap |
| `reversal` | The same words from last to first |
| `run_swap` | Two unbroken runs, chosen by hash, change places. Every run stays whole |
| `prose` | Consecutive words of the paragraph from a hash-chosen start |
| `spacing` | The candidate's exact pattern of gaps at a different start in the paragraph, if it fits |

No words come from other works. A form that cannot be made is counted as missing, and the example stays.

## 4. Cards and readers

- Each distinct string is one card. Its random-looking six-digit number depends only on the string and the seed. If several forms give the same string, the key keeps a row for each and the card's result counts for each.
- No deck holds two forms of the same example, because a reader who has seen the words in one order cannot judge another order fresh. Undotted cards fill decks 1–6 and dotted cards decks 7–12, with the forms spread evenly. `summary.json` counts any clash. None is expected.
- Each deck goes to two independent readers. They get a copy of the deck and `instructions.txt`, and nothing else. A reader takes one deck per class at most, undotted first, so twelve readers are enough.
- Nobody who has seen this plan, the key or the withheld words reads cards. If readers are model sessions, each session is new and has no access to OUT. The report says who or what the readers were.
- Save the readings unchanged and record their SHA-256 before anyone opens the key. There is no discussion, third reader or second attempt. Marks count as given. Glosses are quoted but never used to change a mark.

## 5. Comparisons

A card **passes** if both readers mark Y or U. It is **clear** if both mark Y. If a card lacks two valid marks, leave out its pairs and count them.

Pair each candidate with each other form of the same example. Count four outcomes: both pass, candidate only, form only, neither. The comparison is the candidate-only count against the form-only count. Give the same table for clear cards. A pair that shares one card is a tie by construction, so count it separately.

- **Main comparison:** undotted candidates against `run_swap`, BH and BB together. A run swap keeps every word and every phrase that was already unbroken. It changes only how phrases meet across interruptions.
- **Also reported:** the other four forms, each panel, the two readers' marks cross-tabulated, and the dotted class. AB is a literary comparison and is not pooled with BH and BB.
- **Check on the readers:** if fewer than half of the prose cards in a class pass, that class is uninformative, not negative.
- **Wording:** the report may say the words "were readable in order more often than in the matched forms in this sample" only if candidate-only exceeds form-only for `shuffle`, `reversal`, `run_swap` and `spacing`. Otherwise it says the sample does not show this.

## 6. The next six words

The withheld words are the next six of the same class in later paragraphs of the same work. They are fixed for every example before any reading. If the work ends first, the shorter list is kept.

When all readings of a class are saved, take every candidate that passed. The program has already made its follow-up cards. Each shows the candidate's words followed by six more:

| Version | Last six words |
| --- | --- |
| `next` | The true next six |
| `next_shuffled` | The same six in another order |
| `next_elsewhere` | The next six of another example in the same class and language, from the same panel if possible |

Use the key to pull only those candidates' cards from the follow-up decks, `next-01` to `next-03` for undotted and `next-04` to `next-06` for dotted. Two new readers judge each card under the same instructions. No reader sees two versions of one example.

A candidate **continues** if its `next` card passes and neither alternative does. Report all three results for every candidate that reached this step, and the four-way counts of `next` against each alternative. List a candidate with fewer than six further words as untestable, and note any missing alternative.

## 7. Replay with the draft's letters

The scan repeats with the literal sets in `study.py`, where گ, ئ and every ي or ی are dotted and every ى is undotted. All other rules stay the same. For each class and panel, `summary.json` gives the paragraphs scanned, removed and eligible under each table. It then pairs the two results for every remaining paragraph:

- `same_words`: eligible under both, with the same words
- `other_words`: eligible under both, with different words
- `primary_only`, `draft_only` and `neither`

It also counts how words move between labels and how the chosen examples would fare under the draft's sets. The replay makes no cards.

## 8. Software check

Before reading RAW, the program weaves two artificial sentences, one of undotted words and one of dotted words, so that each interrupts the other. It must recover both exactly, word for word and place for place. It then builds the matched forms and the next six words from the same text and checks them. `summary.json` shows the woven and recovered strings. This tests the software only, and the sentences appear on no card.

## 9. Running it

```
python3 -B final.py RAW OUT
```

OUT must be absent or empty. The two blank lines in RAW are skipped and counted. The program stops without writing anything if a check fails, if a paragraph appears twice with different text, or if `records.csv` lacks one of the four earlier works.

| File in OUT | Contents | Who sees it |
| --- | --- | --- |
| `summary.json` | Settings, counts, software check, and SHA-256 of the design, RAW and every other output | Public |
| `public/coordinates.csv` | Example ID, form, and the pin, paragraph and place of every word in every first-round form. No text or card numbers | Public |
| `private/cards/deck-NN.tsv` | Card number and written string | Readers |
| `private/key.csv` | Card number, deck, example ID, form and source. No text. An `ellipsis` of 1 means the edition marks an omission in that paragraph | Nobody until the readings are saved |
| `private/withheld/next_six.csv` | The next six words and both alternatives, with coordinates | Nobody until section 6 |
| `private/withheld/next-NN.tsv` | Follow-up cards | New readers, section 6 |

## 10. What the result can say

The counts describe this sample, with no p-values. They say nothing about intention, hidden text, authorship or authority. Two readers finding a connection does not show that the author put it there.

Undotted words include الله and many particles, so a string can sound devotional in any order. The corpus has been studied before, so the examples are new to this rule but not unseen. The test covers the edition's spelling, not a manuscript's. Formulae and quotations noted by readers are listed beside the counts, and nothing is removed because of them.
