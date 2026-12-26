# Do these works tell a reader where to put writing on a page?

Written before any run of [`arrangement.py`](arrangement.py). Only the notes in this folder were read. The original texts were not available.

## Answer so far

**Not shown.** The notes describe instructions to inscribe a sign, repeat words and read the parts of a circle in order. None quotes a sentence that puts two or more pieces of writing at two or more named places. The question is still worth asking, because several of these passages concern written objects and are only summarized here.

The script lists every passage in the supplied texts that fits a fixed description of such an instruction. Readers then decide what each one says.

## What the notes contain

| Passage | What is reported | Two texts at two named places? |
|---|---|---|
| BB00105 ¶13 ([seven signs](../seven-signs/README.md)) | A sign to be inscribed on a red Yemeni agate, with a drawing at "its form is like this" | No. One figure on one object. A drawing may show an arrangement that the words do not state. |
| BB00032 ¶¶65, 68, 77 ([circles](../alignments/circles.md)) | Instructions that distinguish a repeating figure from a row of letters | Unknown. Two units are described, but no places are quoted. **Read the original first.** |
| Three related instructions, and BH11677 ¶6 ([circles](../alignments/circles.md)) | Read the outer line, then the names, then the central prayer. BH11677 ¶6 gives nineteen repetitions. Its relation to the three is not spelled out. | Not as described. This gives an order of *reading* and a count. "Outer" and "central" may be the note's words or the text's. **Read the original.** |
| BB00461 ¶8, also BB00674 ([plan](../two-verses/plan.md)) | Asks for a first and a second verse | Not as described. These are ordinals. No place is reported. |
| Two copying directions ([map](../landscape/map.md), 32) | A later direction refers back to an earlier one | Unknown. The map reports a sequence. No text or coordinates are given. |
| Rashtí on placing mīm ([map](../landscape/map.md), 261) | Tells the reader where to put a letter | A different author. It shows only that such directions could be put into words. |
| BB00080 ¶¶14–15, BB00275 ¶8 ([products](../products/README.md)) | Persons compared to a ring on a hand, once with a verb of turning | No. This is a comparison. The note itself says no ring passage tells a reader to rotate letters. |

## Evidence and analogy

**Direct evidence** would be words addressed to a reader that name the pieces of writing and their places. The following are something else:

| Material | Why it is not an instruction |
|---|---|
| Nineteen signs keep their order in two circular designs, while none of the nineteen letters of the six-name line stays in place | It describes finished drawings. It gives no rule for making one. |
| Two texts put the Throne Verse before the names ([map](../landscape/map.md), 33) | Several circular layouts still fit. **A stated order does not fix a place.** |
| Half-lines side by side in BB00675, units in the order 23, 22, 40 on a page (252), an uncertain name in a margin (249) | These record what a copyist or editor did. |
| Four corners read by row and column (34), four forms on a square (209), a four by seven table (168) | The notes quote no direction to draw or read these shapes. The offsets in 209 did not supply a second square. |
| Six names on neighboring cells (78), larger rectangles of phrases (54) | Only two of five steps joined neighboring cells. None of 16,582 windows gave a larger rectangle. |

A shape found after looking at a page, a sum or a list should not be entered as an instruction, however exact it is. It may still be a fact about composition or copying. The word lists contain "circle", "square" and "temple" only as surfaces that a sentence may name.

## Telling them apart

The Arabic and Persian here is **invented** to show the grammar.

| Type | Example | Level |
|---|---|---:|
| Metaphor or theology | اكتب على لوح قلبك, or "the Outward" and "the Inward" as divine names | 0 |
| Prescription | كتب عليكم, "prescribed for you" | 0 |
| Copyist's or editor's label | كتب في حاشية الكتاب, "written in the margin of the book" | 0 |
| Direction to write, with or without a count | اكتب هذا الاسم تسع عشرة مرة | 1 |
| One text at one place | اكتب الاسم في وسط الخاتم | 2 |
| **Two texts at two places** | اكتب الاسم في وسط الدائرة والآية حولها | **3** |
| The same, with a stated order of writing | The same, joined by ثم, "then" | 4 |

Mark **D** if a passage describes an existing arrangement without telling anyone to make it. Mark **P** if it says to fold, turn, cut or erase a page. P would answer the broader question about acting on the page, but it is not placement.

Three questions settle most cases. Who is told to act? Which words are to be written? Does each place belong to the page, or to heaven, the heart, a throne or a person?

## The census

All records are searched. Marks are ignored in searching and kept in the contexts. A verb must be a command, a form with ل, a stated obligation or condition, or a Persian equivalent. The search covers 20 words before it and 40 after it, no further than the adjoining paragraphs.

- **Places** are margin, center, around, inside, outside, above, below, right, left, front, back, opposite, side, corner, start, end, turned, between lines and numbered lines.
- **Ordinary words need support.** "Above" must be followed by a surface, a work or a text noun, or refer back to one nearby. Words common in theology, such as ظاهر, باطن, اعلى, وجه and ظهر, need a preposition and a physical surface.
- **على, "on", is not counted as a place.** It is too common.

| Label | Rule |
|---|---|
| `paired_places` | Direction to write, two different places, each with its own text noun within six words |
| `two_places` | The same without two text nouns. This keeps passages that quote the words to be written. |
| `page_action` | Direction to fold, turn, cut, erase, wash, attach or hang, with a surface or book within four words |
| `reported_places` | A writing word that is not a direction, with two places |
| `within_a_work` | Two places named only within a book or tablet, which may be textual |
| `one_place`, `counted_writing` | One place, or a count and no place |
| `plain_writing`, `writing_only` | Counted in the results but not listed |

Verbs of putting, such as ضع and اجعل, count only with a physical surface and two places. Forms written with أ, probably "I write", are set aside and counted. So are words in closed square brackets or containing Latin letters.

Metaphor is **flagged, not removed**, because a real instruction might also mention a heart or a throne.

## Comparison

For each direction to write, the same search is run half a record away. A family counts once on each side. An exact two-sided test uses the families where only one side has two places, and needs at least six of them. It covers the Báb and Bahá’u’lláh together, in records of at least 200 words.

A small p-value would mean that place words gather near directions to write. **It would not show that any passage is an instruction.** One clear sentence matters more than the test, and the test cannot rescue an unclear one. Directions to *read* are searched the same way and reported beside it. ‘Abdu’l-Bahá’s texts appear in the counts and the candidate list only.

## Blind reading

`private/contexts.tsv` holds at most 60 passages in hashed order, without source or label:

| Group | Limit |
|---|---:|
| `paired_places`, then `two_places` | 34 |
| `page_action` | 6 |
| `reported_places` | 6 |
| `one_place` | 3 |
| `counted_writing` | 3 |
| `within_a_work` | 2 |
| Passages located in the notes, including both ring comparisons | 6 |

Passages that repeat a verb and four neighboring words are shown once. Families take turns. A reader who knows these works may still recognize a passage and should say so.

1. Two readers mark levels separately, naming the exact words for each text and each place.
2. A finding needs level 3 or 4 from both, with **the same pairs of text and place**. Record disagreements.
3. Open `key.tsv` only then. Read the whole passage, and check a second witness for the wording and any drawing.
4. State the result narrowly: for example, "this passage directs the making of a seal." It would not show that other works are to be rearranged, or that a hidden text exists.

If more than 34 passages qualify, the rest remain unread in `candidates.tsv`. A negative conclusion then has to wait until they are read.

## Outcomes

| Outcome | Meaning |
|---|---|
| `input_problem` | The files did not load as described. |
| `self_check_failed` | The rules fail on the fifteen invented sentences. Use nothing else. |
| `not_calibrated` | No writing word with a listed surface was found at BB00105 ¶¶12–14, where the notes report an inscription on agate. An empty result would mean little. |
| `candidates_need_reading` | There are passages to read. This is not a finding. |
| `no_candidate_under_these_rules` | No direction of this form was found. Others may exist. |

If a ring comparison is labelled as placement, `results.json` says so. That would be a sign that the rules are too loose.

## Limits

- **The script has not been run.** I traced the fifteen invented sentences by hand. They check the code, not how many real instructions it would miss.
- It will miss places expressed only by على, a drawing, an unlisted word, or an instruction spread over more than adjoining paragraphs. "Whoever wrote…" with a past verb falls under `reported_places`.
- ورقة can be a leaf or a title for a woman, هيكل a figure or a body, and حاشية a margin or a gloss. Expect false matches.
- An unbracketed modern heading would not be detected.
- The word lists come from general grammar, not from the corpus. `format.csv` was not in the folder, so column names follow the written description. Changes made after seeing results belong in a separately reported version.

## Running it

`python3 -B arrangement.py RAW OUT`

| Output | Contents |
|---|---|
| `OUT/results.json` | Outcome, checks, counts, comparison and input fingerprints |
| `OUT/candidates.tsv` | Every listed candidate with coordinates, matched words and flags, but no connected prose |
| `OUT/private/contexts.tsv` | The blinded passages, with blank columns for readers |
| `OUT/private/key.tsv` | Their sources and groups |

Give readers `contexts.tsv` before they see any other output.
