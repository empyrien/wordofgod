# When one text explains another, where does it resume?

**A test is possible for one part of the question. In a phrase-by-phrase explanation we can ask whether the writer returns to the very next words of the text being explained. We cannot yet say how to weave two texts that no one has already joined, so `weave.py` does not do that.**

`weave.py` has not been run. The folder holds plans and one earlier script, with no source texts and no `format.csv`. I have not seen an authentic pair, and nothing below says that one exists. The script looks for them.

## What can be tested

Call the text being explained **A**, the added words **B**, and the text that holds both **H**.

| Question | Can it be tested? |
|---|---|
| Does H take A's phrases in order, returning each time to the next words? | Yes, if A survives as a separate record |
| Where does A pause? | Yes, in the pairs that pass the first test |
| How much of B belongs at each pause? | Only where B also survives separately. The script lists such cases |
| How should two unrelated texts be woven? | No. Nothing in A says how much of B to give |

The last row is why no new text is produced. Any choice of amounts would be ours.

## The proposed rule

> Give a phrase of A. Give B's words on it. Return to A at the next word, without skipping or repeating.
> Pause A before a joining word. Do not pause after a word that needs another to complete it, such as a preposition or "he said".

An invented example, for illustration only:

| Voice | Words | Literal reading |
|---|---|---|
| A | الكتاب نور للقارئ | The book is a light for the reader |
| B | يعني أنه يهدي من يقرأ | that is, it guides whoever reads |
| A | ومفتاح الباب في يده | and the key of the door is in his hand |
| B | أي أن الفهم إليه | that is, understanding is up to him |

Pausing after في would leave "in" without "his hand". The two voices stay labelled, so B's words are never presented as A's.

## How a pair is found

1. Two records from different families share at least four uncommon runs of four words.
2. H contains four phrases of A, each at least three words long. Each phrase begins where the last one stopped, or one word later.
3. At least three and at most about 300 other words stand between neighboring phrases.

These four phrases are the **opening**. All the evidence for choosing a pair must lie inside it. The fifth phrase plays no part in the choice.

## The test

After the opening, which comes first in the next 300 words of H: the next words of A, or another phrase put in their place?

| Comparison phrase | What it rules out |
|---|---|
| Up to nine phrases from later in A | H quotes A here and there, without following it |
| Up to nine phrases from other works by the same author in the same language | The words are simply common |

The opening is identical in every comparison. The replacement phrases are the closest available in word frequency, and each gets the same two chances (the exact word or one later). Three-word runs found more than twenty times are excluded on both sides.

**The deciding test** uses the later phrases of A and a two-sided sign test at 5%. Works connected through any family count as one group. At least six groups must differ. The two questions about pauses are read only if this passes, in the order given above. They compare the places where A stops with places inside its phrases, from the fourth phrase onward.

**What would count against the rule:** the next words of A arrive no earlier than later phrases do. Finding fewer than six groups is a lack of evidence, which is a different result.

**Can the search see a woven text at all?** The script cuts up to 60 known works into phrases, places another work's words between them, and searches for the result. It must recover the next step in at least 80%. The same phrases in reverse order must pass in no more than 5%. These artificial texts are never written out.

## Quotations and copies

| Concern | Treatment |
|---|---|
| Copies of one work | Pairs within a family are never compared |
| H is a longer version of A | If more than 70% of the opening is A's wording, it goes in a separate `version` row. An unbroken match over 120 words is treated as copying |
| Both quote a third text, such as scripture | If at least half of the opening's three-word runs occur in a third family, it goes in a separate `third_source` row |
| Small differences between editions | One or two added words, or one missing word, do not end a phrase |
| Familiar wording restored by a typist | [Series 123](map.md) found this in six of 32 resolved cases. Check a manuscript before relying on any single pause |

Only the remaining `own` pairs decide the result. H families in split 4 are counted and left unexamined, for testing any revised rule.

## Reading the pairs

Shared order does not show who used whom. A may be a set of extracts from H. **The rule can be called an instruction for weaving only after readers agree that B is about A.**

1. Two readers work separately from `openings.tsv`. For each opening they choose one: *B explains A*, *H expands A*, *A is an extract from H*, *both use another text*, or *unrelated*. They note who is speaking in each part and any quotation they recognize.
2. Lock those answers, then open `continuations.tsv`. Ask whether the return to A is grammatical and whether B's next words concern the new phrase.
3. Repeat the sign test on the `own` groups both readers marked *B explains A*, using `score_later` in `chains.tsv`. Average within each group. Above 0.5 favors the rule. At least six groups are needed here too.

The passages are continuous published wording from H, with original marks and in the original order. The one exception is a labelled row giving A's own next words for comparison.

## What a result would mean

| Result | What may be said |
|---|---|
| The search fails its check on known cases | Nothing about the texts |
| Fewer than six groups | Too few pairs of this kind in this collection |
| The deciding test fails | H does not reliably return to A's next words |
| It passes, and the pauses do not | H follows A in order. Where to pause is unknown |
| All pass, and readers confirm the relation | A documented way of explaining a text in these works |

The last result would describe a known kind of commentary. It would not show a hidden text or an intention that other works be combined. To go further we would need several cases in which **both** A and B survive separately. The script lists any under `H_made_from_two_extant_records`. A rule for B's amounts could be proposed from some of them and tested on the rest.

**Evidence** here means the order of matching words, the comparisons and the readers' separate judgments. Applying the pattern to two texts that were never joined would be **analogy**.

## Limits

* Phrases of one or two words are missed, so a word-by-word commentary will not be found.
* A must be in the collection. Commentary on scripture or on a questioner's letter is visible only if another record contains the same passage.
* Paraphrase and spelling differences break a chain.
* If B happens to begin with the same word that comes next in A, the pause is placed one word late.
* The word lists for pauses are short, and attached و and ف are recognized only roughly.
* The thresholds are judgments made in advance. None was fitted to the texts.
* [map.md](map.md) mentions related work: alternate clauses in series 283, and a page named `two-streams` in series 39. Those pages are not in this folder, so I could not check for overlap.

## Running it

`python3 -B weave.py RAW OUT`

OUT must be new or empty. The script first checks itself on a small case worked out by hand.

| File | Contents |
|---|---|
| `weave.json` | The finding, each test, counts, settings and input digests |
| `chains.tsv` | Every examined pair, with positions and scores and no source words |
| `openings.tsv` | Up to 40 openings in the original script, one per group. `own` groups come first, and any `third_source` groups fill the remaining places |
| `continuations.tsv` | What follows those openings. Keep it closed until the first readings are locked |

CPU time is printed at the end. Neither time nor memory has been measured.
