# Does a repeated "when" take up an unfinished sentence?

Method for [short.py](short.py). **No result yet.** Both files were written before any data were seen. The author of the script could not run it, so it is untested.

## Question

A long "when" clause can lose its thread, so the writer says "when" again and then gives the answer:

> **When the messenger came**, bearing the letter they had awaited, and they had long been asking for news, **so when the messenger came**, they turned him away.

(Invented example.) The second "when" adds nothing. It tells the reader to go back to the first and carry on. But this looks almost the same:

> **When the messenger came**, they turned him away. **When the messenger came** again, they let him in.

Here the first sentence was finished. A reader who joined the two would be wrong. **How often does the repeated opening mean the first thing, and how often the second?**

## Basis, and what was known beforehand

These Qur'an references are from memory. Check them in a printed text before use.

| Passage | Pattern |
|---|---|
| 2:89, *lamma ja'ahum ... fa-lamma ja'ahum* | A true return. Grammarians explain the repetition by the length of the clause between. |
| 2:11 and 2:13, *wa-idha qila lahum* | Same opening twice, both sentences finished |
| 81:1-14, *idha ... wa-idha ...* | Many conditions waiting for one answer. Unfinished, but not a return. |

They show that the device exists in Arabic. They say nothing about how often the Báb or Bahá'u'lláh use it.

I read READING.md, seam.md, seam.py and terms.md. Those studies concern repeated phrases at least 40 words apart and "let us return". This one covers 4 to 39 words.

**Persian is left out.** I could not justify in advance a Persian form whose answer is marked clearly enough to test.

## Rule

1. Read Arabic records of the Báb and Bahá'u'lláh in splits 0-3, one paragraph at a time.
2. Find neighbouring openings with the same particle, *idha* or *lamma*, with 4 to 39 words between them.
3. Sort them by two facts only:

| Group | Word after the particle | Second opening | Role |
|---|---|---|---|
| **target** | same | bare or with *fa-* | the proposed instruction |
| **and** | same | with *wa-* | look-alike: parallel sentences |
| **other** | different | bare or with *fa-* | look-alike: a new condition |

*Idha* written with tanwin, or followed at once by a reply word, means "then" and is skipped. *Lamma* needs a connective or a written shadda, because a bare لما is usually *li-ma*. Each passage counts once, however many copies exist.

## What the script measures

This part covers *idha* only. Its answer often begins with *fa-* joined to a function word (فإنه, فلا, فقد). The script has a fixed list of these **reply words**. *Lamma* has no comparable marker, so it goes to readers only.

The words are kept in order. The script looks for a reply word between the openings, then in the same number of words after the second one, stopping at any third opening.

| Reply word found | Score | Suggests |
|---|---:|---|
| Only after the second opening | +1 | the first sentence was still waiting |
| Only before it | -1 | the first sentence was finished |
| Both or neither | 0 | nothing |

The target average is compared with each control, within the same author and distance band (4-9, 10-19, 20-39). Each family counts once per group. Intervals are 95%, from resampling families.

**Can it see a return?** Real single sentences are cut after four words, and the text that stood before them is moved into the cut. These planted cases must score above both controls.

## Decision, fixed in advance

| `answer` | Condition | Meaning |
|---|---|---|
| `COULD_NOT_TEST` | Under 30 families in any group | Too few examples |
| `TOO_WEAK` | Planted cases not above both controls | A negative would mean nothing |
| `NOT_SHOWN` | Target not above both controls | No sign of an instruction. A wide interval still leaves room for one. |
| `LEANS_TO_RETURN` | Target above both controls | Worth reading. Not yet reliable. |

The script cannot return "reliable". A reply word is a clue to an answer, not proof of one. Only readers can settle that.

## Blind reading

**When it is justified:** for *lamma* in every case, and for *idha* unless the answer is `NOT_SHOWN`.

`packet.csv` lists up to 12 triples per particle: one target, one "and" and one "other", matched by particle, author and distance, all from different families.

**A coordinator who will not judge** prepares the items:

1. Take words `from_word` to `to_word` of the paragraph in `forms.tsv`, counting non-blank words from 1.
2. At `second_opening`, remove the attached و or ف, or a separate one just before it, and put `[ ]` there **in every item**, even if nothing was removed. This hides the clue being tested.
3. Add the three Qur'an passages as practice, prepared the same way.
4. Keep `packet-key.csv`, `cases.csv` and `summary.json` closed.

**Two readers of Arabic** work separately. For each item they give a literal reading, choose one label, and write down **the word that begins the answer to the first opening**.

| Label | Meaning |
|---|---|
| F | The first sentence is finished before the second opening |
| R | It is unfinished, and the second opening takes it up again |
| C | It is unfinished, and the second opening adds another condition |
| N | Not this particle, or unclear |

An item is a return only if both choose R **and name the same word**. Smoothness does not count, since both halves are the author's own prose and will always sound smooth. A reader who mislabels a practice passage is replaced before the packet is opened.

| Verdict | Condition |
|---|---|
| **Reliable** | At least 80% of targets are returns, and targets beat "and" items within triples (exact two-sided sign test, 5%) |
| **Occasional device** | The sign test passes, but fewer than 80% are returns |
| **Not an instruction** | The sign test fails |
| **No verdict** | Fewer than 15 triples. Report the readings only. |

Drop a triple from the sign test if both readers mark its target or its "and" item N, and report how many were dropped. These targets stay in the 80% count as non-returns. Give *idha* and *lamma* separately as description. Report AI readers apart from human ones.

## Held-out cases

Split 4 is skipped without being scored, listed or used for lookups. The output gives only its paragraph count. After the study verdict is written down, run once:

`python3 -B short.py RAW NEW_OUT holdout`

It uses the same rule and drops copies of study passages. One split may be too small to decide anything. If so, say that and leave the rule alone.

## Familiar, editorial or new?

| Question | Where to look | Caution |
|---|---|---|
| **Familiar grammar?** | `families_with_opening`: how many families use this particle with this word | A high number means a common opening, not a borrowing |
| **Literary dependence?** | Readers note any Qur'anic or other quotation they recognize | The script has no outside texts. A quoted return belongs to its source. |
| **Editorial convention?** | `connective_in_copies`: whether copies of a passage disagree on "and" | If they often do, the clue belongs partly to copyists or editors |
| **Already found in one piece?** | `joined_words_elsewhere`: the three words before the first opening, then the second opening and the four words after it | "Not found" means only that this exact wording was not found |

**This method cannot uncover an unknown text.** Every word is already printed, and the sentence after the second opening already stands by itself. At most, a return shows which earlier clause it belongs to. That would be a finding about composition, with no bearing on hidden meaning or authority.

## Limits

* Reply words also begin new sentences ("for indeed ..."), and many answers have none.
* فان can also be the word for "perishing". An *idha* meaning "then" but written without tanwin can slip through.
* Returns that change the following word are missed. So are those with another opening of the same particle between, or too near the end of a paragraph.
* "And" items may include chains of conditions, which also delay the answer. That makes the test harder to pass.
* Planted interruptions are cruder than real ones, so `target_effect_as_share_of_planted` is a rough guide, not the share of true returns.

## Running and output

`python3 -B short.py RAW OUT`

It reads `records.csv` and `forms.tsv`. OUT must be new or empty and outside RAW. The script first checks itself on Qur'an 2:89 and three small invented cases, and stops if any fails. No source wording is written.

| File | Contents |
|---|---|
| `summary.json` | Answer, comparisons, counts |
| `cases.csv` | Every pair with its location. Word numbers start at 1. |
| `packet.csv` | Shuffled items for readers |
| `packet-key.csv` | What each item is |
