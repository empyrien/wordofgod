# Can one side of a paired text be read by itself?

**A list survives being reordered. A reading does not.** If a text is folded into two leaves and one leaf carries a message, we should be able to lift that leaf away, read its clauses in order, and lose the sense when we turn its middle around. That is the prediction we test.

The geometry becomes a direction for reading only when words mark the places. In the Báb's third prayer, a reader finds the letters because a petition formula keeps returning. The number nineteen describes the result. It does not tell the reader where to look. So we let repeated formulas divide the text and choose no numbers or shapes.

Written 24 December 2026, before any run. The program has not been executed.

## What the sources support

I read two study reports, [six.md](../letter-streams/six.md) and [commentary.md](../constraints/commentary.md). I did not read the Tablets themselves or the manuscript images.

| Kind of support | What it is |
|---|---|
| Direct, as reported in six.md | Nineteen petitions each come in two halves. The first halves and the second halves **both** carry the full sequence of initials. This rests on one Princeton copy, and later readers differ on an initial in groups 4, 5 and 10. |
| Direct, as reported in commentary.md | The construction of the temples fixes letters, values, eleven lines and nineteen figures. The passage gives no rule for choosing among words of equal value. Bahá'u'lláh cautions against assuming that such works concern *jafr*. |
| Analogy (mine) | If each half carries the initials in order, each half of some other paired text might carry **clauses** in order. |
| Conjecture | Such a leaf might say something that the running text does not say. |

**Neither file reports a direction from the Báb to read selected words or clauses.** The directions reach letters, values and names. This is therefore a study of how paired prose reads, prompted by the prayer. It does not carry out an instruction of the Báb.

There is one important difference. In the prayer both halves use the same verb, اسالك. We require two different formulas, because then the words say which leaf a clause belongs to. With one formula, the investigator would have to count odd and even.

## The rule

1. Join a work's paragraphs in order. A **formula** is any two adjacent words within a paragraph that recur in the work. Compare spellings without vowel signs, hamzas or Persian and Arabic letter variants.
2. Find formulas A and B that take strict turns: A … B … A … B …, for at least seven rounds. B occurs exactly once between one A and the next.
3. A **limb** runs from one formula up to the next. Each limb has 4 to 24 words, including at least two found in no other limb of its leaf. This stops a fixed refrain from counting as a second leaf.
4. In each work take the longest such alternation, then the earliest. Use its first seven rounds that satisfy step 3.
5. **Read A1 A2 A3 A4 A5.** Skip every B limb. Change nothing inside a limb. A6 and A7 are held back.

Seven rounds give five limbs to read and two to withhold. The number has no other significance.

An invented example:

> **At dawn** the baker lights his oven. **By night** the miller counts his sacks. **At dawn** he carries loaves to the gate.

The leaf reads "At dawn the baker lights his oven. At dawn he carries loaves to the gate." In the running text "he" could be the miller. In the leaf he is the baker. **A word that gains a new owner at a join is the exact kind of new statement we are looking for.**

## Three versions of every passage

| Version | Order | What it tests |
|---|---|---|
| Leaf | A1 A2 A3 A4 A5 | The rule |
| Turned | A1 A4 A3 A2 A5 | The same words, intact limbs and outer limbs. With both ends fixed, this is the only order that breaks all four original steps. |
| Straight | A1 B1 A2 B2 A3 | The simpler rule: keep reading. It also shows whether readers can follow known prose from these places. |

Each version goes into a different deck. Every deck mixes all three kinds, so its number reveals nothing.

## Material

* Main records only, up to 12 works each from the Báb, Bahá'u'lláh and 'Abdu'l-Bahá, then any panel up to 36. A fixed hash sets the order of choice.
* **Fewer than 24 works is insufficient.** The program still writes the cards, but they are a pilot and support no conclusion.
* The twelve works cited by catalogue number in the guide, map or evidence files are excluded. They are listed in `study.py`. Others, such as the Friday prayers, appear in the map without a number and cannot be excluded this way.
* A passage sharing twelve consecutive words with an excluded work or an earlier choice is skipped as a copy.
* Split 4 is not searched. It is reserved for a repeat with the same rule.

The map lists related work on refrains (225), rectangles (34, 54) and separated additions (282). I read only those one-line entries. None is used as support.

## Reading

Use three new readers for each deck, nine in all. No reader sees two decks, this plan, the program, the coordinates or the key.

1. **First sheet.** The reader gives a literal reading, quotes the words around any break, picks one of the guide's four descriptions and notes any quotation. These answers are saved.
2. **Second sheet.** The reader sees two further limbs, X and Y, and chooses which comes next. For the leaf and the turned version these are A6 and A7. For the straight version they are B3 and B4. Both begin with the same formula, and an independent coin toss sets their order.

The majority choice of three readers is the answer for a card. If the text gives no clue, it is right exactly half the time.

## What would count

With 36 passages, **24 correct** are needed (one-sided probability .033). With 24 passages, 17 are needed. The program reports the figure for the actual number. Leaf and turned are compared on the passages where only one of them is answered correctly, using a one-sided sign test at .05. For example, 5 to 0 or 7 to 1 would pass.

| Result | Conclusion |
|---|---|
| Straight falls short | The readers or passages cannot support the test. Stop there. |
| Straight passes, leaf falls short | No evidence that a leaf carries its own order. |
| Both pass, leaf does not beat turned | The fifth limb alone may give away the sixth. Treat the leaf as a list or as local continuity. |
| Both pass and leaf beats turned | The order of the leaf matters. Repeat unchanged on split 4. |

**Even the last result would not show a second text.** Ordinary prose that moves forward can keep its direction when alternate clauses are removed.

What the passages say is a separate question. A leaf is put forward for discussion only if at least two of its three readers independently call it a connected fragment or coherent passage, quote no break, agree on who does what, and choose A6. For each one we then:

* print the whole leaf with its joins and a literal reading
* check at each join whether a pronoun, verb or description has a different owner than in the source
* say whether the resulting statement already appears in the source
* report the number of turned cards that meet the same standard.

Deciding whether an owner has changed is an analyst's judgment and will be labeled so. All cards are reported, including failures. No limb, spelling or order is repaired.

## Limits fixed in advance

* Some alternations will be accidental, with formulas made of ordinary short words. The formulas and run lengths are kept so this can be checked.
* A formula marks where a limb starts. It does not guarantee a grammatical clause.
* Thirty-six passages can miss a small effect. Comparisons between authors are descriptive only.
* The readings depend on this transcription and its word divisions.

## Files and audit

Run `python3 -B study.py RAW OUT`, where OUT is new or empty.

| Output | Contents |
|---|---|
| `cards/` | Three shuffled decks for the first sheet |
| `withheld/` | The matching second sheets |
| `private/key.json` | Version, limb order, correct answer and formulas for every card |
| `coordinates.csv` | Paragraph and word positions of all fourteen limbs, with no text |
| `summary.json` | Status, counts, required score and file hashes |

Before releasing a deck, check that `status` is `ready`, that the word totals agree with `records.csv`, and that a few limbs match the source at the listed coordinates. Send the first sheets only. Then return the saved answers, the key and the summary for analysis.
