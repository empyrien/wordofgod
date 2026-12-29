# Calibrating the reading prompts on known prose

**Pilot plan. No reader has been tested, and the scripts have not been run.** The author of this plan could not execute code.

## Question

When words are picked out by jumping through a text, a reader is asked whether they connect. What does a "yes" tell us? We give the existing prompts three kinds of known prose:

| Shown | Label in `pairs.tsv` | What it is |
|---|---|---|
| composed | (none) | the story as written |
| rival | `different` | the same words in another order, readable, but saying something else |
| rival | `broken` | the same words in another order, nearly grammatical, with a failed connection |

For a `different` rival, "yes" is a correct answer to the prompts. They ask about connection, not about the original order. If readers accept these rivals, a "yes" means that a passage can be read. It does not mean that anyone intended it.

The register gives a reason to ask. `map.md` says of series 39 that "Four of eight highly ranked alternative orders passed the reading test", and of series 277 that "Seventeen of sixty orders received unanimous sentence judgments". Those are summary lines, and the studies behind them are not in this folder.

## Decks

`python3 cards.py . OUT` writes six decks of 24 cards. Each deck opens with one existing prompt, unchanged.

| Deck | Prompt | Words shown | Form |
|---|---|---:|---|
| K, M | `read.txt` | 12 | first, second |
| R, T | `second.txt` | 12 | first, second |
| V, W | `extend.txt` | 18 | first, second |

- Every story appears once in every deck. If one form shows the composed order, the other shows the rival. No deck contains both.
- Each deck has 12 composed cards, 6 `different` and 6 `broken`, split equally between Arabic and Persian.
- The allocation and card order come from a fixed seed in `cards.py`. Card numbers show only the position in the deck.
- Spelling, chunks and labels are used as given. The script stops if a word is lost, a deck is unbalanced or `OUT` is not empty.

## Procedure

1. Choose the number of readers before sending anything. Use the same number for every deck, at least two. Write it down with the seed.
2. Give each reader **one file** from `OUT/readers` and nothing else. No reader takes a second deck. For AI readers, use a new session with no access to this folder. The author of the stories, the two reviewers and the author of this plan cannot be readers.
3. Do not say how many cards are altered. Display Arabic and Persian from right to left. A person who reads only one of the languages answers those cards. The others count as missing, not as N.
4. Enter each returned line in the answers file exactly as received.
5. Give a coder who was not a reader the answers file and `OUT/coder/cards.tsv`, but not `OUT/private` or the decks. The coder sees what each order would mean, not which order was shown, and fills in `relation`.
6. Run `python3 grade.py OUT ANSWERS`. It prints a report and writes nothing. It also runs before coding and counts those answers as uncoded.

## File formats

All files are UTF-8, tab-separated, with one header line and no quoting.

**Answers (`ANSWERS`, one file, one row per returned line)**

| Column | Content |
|---|---|
| `reader` | a label for one person or one session |
| `kind` | `human`, or `ai:` followed by the model name |
| `deck` | K, M, R, T, V or W |
| `reply` | the returned line, unchanged |
| `relation` | the coder's entry, or empty. Keep the tab before it either way |

The `reply` keeps the form set by each prompt:

```
read.txt      ID|N    ID|Y|start|12|gloss    ID|U|start|12|gloss and doubt    ID|E|start|end|gloss
second.txt    ID|Y or U|start 1 to 5|reading and links    ID|N|0|point of failure
extend.txt    ID|Y or U|start 1 to 5|reading and link     ID|N|0|why it fails
```

Values of `relation`:

| Value | The answer gives |
|---|---|
| `composed` | the relations in `meaning` |
| `rival` | the reading or the failure described in `contrast` or by the reviewer |
| `both` | both, as alternatives |
| `other` | another account that covers every word in its span, or another point of failure |
| `unclear` | only a topic or isolated words, or too little to decide |

**Written by `cards.py`**

| File in `OUT` | Columns |
|---|---|
| `readers/K.txt` and five others | the prompt, a blank line, then card id and words. No header |
| `coder/cards.tsv` | `id meaning contrast mechanism caveat` |
| `private/key.tsv` | `id deck stage story lang type rival_label version joins text` |
| `private/reviews.tsv` | the rows of `ar.tsv` and `fa.tsv`, unchanged |
| `private/manifest.tsv` | `role file sha256`. `grade.py` stops if an output has changed |

`joins` lists the word positions after which a rival leaves the composed sequence.

`grade.py` stops and lists the lines to correct if a reader has two decks, a card is answered twice, or a card, deck, kind or relation is unknown. A Y, U or E line outside the prompt's limits is counted as invalid. Missing and invalid answers stay in the card counts.

## Reading the counts

**Primary comparison: the 18-word decks, Y answers.** Compare each kind of rival with the composed version of the *same stories*, then compare the two differences. Show U beside Y, never merged with it. Keep human readers and each AI model apart. Repeated sessions of one model are not independent readers.

**The 12-word decks say little about broken text.** Eight of the twelve `broken` rivals can pass as open fragments until word 13, so Y may be correct there. The guide lists seven of them, and the Persian reviewer adds P06. Only A07, A10, P02 and P04 fail inside the opening. The report separates these groups.

**A verdict alone does not settle what was accepted.** Y on a `different` rival counts as accepting the new thought only if `relation` is `rival` or `both`. If it is `composed`, the reader may have silently repaired the text.

We describe the result using these patterns. "Usually" means at least three quarters of valid answers and "rarely" at most one quarter. Both lines are working choices, not derived from data.

| Composed | `different` | `broken` | Description |
|---|---|---|---|
| usually Y | usually Y | rarely Y | The prompt accepts a changed but readable thought and notices faulty grammar. |
| usually Y | usually Y | usually Y | The prompt is too lenient. Y carries little information. |
| usually Y | rarely Y | rarely Y | Readers may be rejecting unexpected content. Check their stated reasons. |
| not usually Y | any | any | The prompt misses ordinary prose. Do not interpret the rivals. |

Report anything else as mixed. There is no significance test: 24 stories sharing a few constructions are too few, and answers from one reader are not independent.

## Reservations kept in the analysis

Both reviewers advised against freezing the key. The labels stay as given here, so the report prints each reviewer's label and caveat beside the results and repeats the counts for smaller sets:

- **Reviewer gives the same label.** Leaves out A09, P05, P07 and P08, which the reviewers call ambiguous. The Arabic reviewer wanted A09 withheld or given a new key. Nine `different` and eleven `broken` stories remain.
- **Least secure rulings also removed.** Leaves out A12, P02 and P04 as well. Nine `different` and eight `broken` remain.

If the conclusion changes between these sets, it depends on the key and should be reported that way.

Points for the coder and the write-up:

- `broken` means no connected reading that ordinary modern prose would accept. The reviewers list strained parses for several stories, including A02, A10, A12 and P08. A reader who explains one has made no mistake.
- A03 mainly changes sequence, A05 the speakers and P09 cause and sequence. They are weaker examples of a changed referent than A01, where giver and receiver change places.
- A01, A05 and P03 have natural rival endings. Do not expect readers to find them odd.
- In A01, A08, P03 and P10, "the first one named acts" gives the right answer in both orders. The relation table is repeated without them.
- The prompts allow a span to start as late as word 5, which can avoid an altered join. The report counts these cases. In the P02 rival, starting at word 5 drops پیش and leaves از آنکه, which I think could be read as "because". That would remove the fault. I had no reference to check this.
- `extend.txt` says an abrupt change to another sentence is not a connection. Some composed stories join their endings only with و, ولی or اما, so N on a composed card may reflect that rule.

## What this can show

**Evidence:** how these readers, using these prompts, treated 24 invented modern stories in two orders.

**Analogy only:** anything about the Arabic and Persian of the Báb and Bahá’u’lláh. Their register, period and conventions differ, and these chunks of three intact words are easier to join than words selected one at a time. The pilot cannot show that a passage is hidden, intended or new in their writings. Before the prompts are relied on there, the same comparison should be made with prose of that period, checked by qualified readers.
