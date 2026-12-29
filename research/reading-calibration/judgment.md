# Did two readers understand the same words?

**Two readers agree when, working apart, they give the same statement for the same numbered words: the same predicate, subject and object, the same speaker, and the same sense. A continued assertion needs a second such agreement on new words, tied to the first at the same place.** Sharing a subject is not enough. Agreement counts as evidence only when it occurs more often than for the same words out of order and for the same opening with another passage's ending.

Nothing here has been tried. No reader was consulted, and `score.py` has not been run. The author of this protocol could not execute code.

## What the present plans settle

| Plan | Strength | What remains open for this question |
|---|---|---|
| [READING.md](READING.md) | Asks for agreement on "the relationships between words and on what was asserted". Allows open edges | A standard, with no test for when it is met |
| [design.md](design.md) | Fixes the order before reading. Charges for choosing the best of 24. Says plainly that phrase support "is not grammar" | Its program measures phrases, not readings. Readers must be "compatible", which is undefined. Vague readings are compatible with almost anything |
| [five-plan.md](five-plan.md) | Matches familiar joins exactly. Shows every ending, whatever the first answer. Asks for the same main assertion | Exchanged items mix six works, so they may also lose a common subject. Readers could favor the continuous item for its topic alone. "Same main assertion" has no rule. With only 12 pairs, the test needs at least six that differ, all one way |
| [protocol.md](protocol.md) | Best control on topic: both versions have identical words. No reader sees both. Sensitivity is tested before misses are interpreted | Compares how often versions pass, not what was understood. One person judges "the same main relation". No continuation. Recognition is self-reported |
| [plan.md](plan.md) | Separates a changed but readable thought from broken grammar. Has a code for "only a topic". Keeps people and models apart | Compares each reader with two prepared meanings, not with the other reader. Two answers coded `other` may differ completely. New words have no prepared meaning |

[map.md](map.md) shows why the gap matters. In series 223 both readers supplied the same wrong verb. In 277, seventeen of sixty orders received unanimous sentence judgments. In 230 one eight-word fragment could be read three ways. These are summary lines, and the studies behind them are not in this folder.

I keep three things from the plans: the 16 + 8 word format, identical words as a control, and matching on familiar joins. I add a definition of agreement and compare readers with each other.

## The three cards

Each passage is 24 written words, numbered 1 to 24. Words 1–16 are the opening. Words 17–24 are the ending.

| Card | Contents | What it tests |
|---|---|---|
| **W** written | The passage in order | Can readers share a continued assertion at all? |
| **X** exchanged ending | The same opening, then eight words from an unused passage of the same cell | How often do two readers agree on a continuation that was never there? |
| **L** word list | The opening words in alphabetical order, openly called a list | How often do shared vocabulary, habit and guesswork give the same statement? |

A **cell** is author, language and genre, for example `BH-ar-prayer`. The ending on X must also have the same strength of familiar phrase across words 16 and 17 as the W card, using the measure in design.md.

## What a reader enters

Positions are the written tokens as delivered. Attached conjunctions, prepositions, articles and pronouns belong to their token. Readers also write a literal gloss in whatever language they write best, and note any second reading. Notes are published and never scored as agreement.

| Cell | Entry |
|---|---|
| `verdict` | `C` connected, `U` connected with a doubt I cannot settle, `N` not connected, `M` no answer. On L, `C` means "I can propose a statement" |
| `span` | First and last word of the stretch that holds together. Always `1-16` on L |
| `pred` | The word carrying the content of the statement |
| `subj`, `obj` | The word naming the grammatical subject, and the object or first complement. `S` speaker or `A` person addressed, if not named on the card. `x` no word on the card fills the role. `?` undecided |
| `force` | `assert`, `ask`, `bid` (commands and prohibitions), `wish`, `call` (invocation or oath only) |
| `neg` | `y` if the statement is denied |
| `voice` | `0` for the main voice, or the position of the word that introduces the speech |
| `link` | Stage 2 only. `fill` completes something left open. `add` is a further statement sharing a named subject, object or addressee. `tell` describes an earlier word. `why` gives reason, purpose, condition, result or time. Add both positions: `add:3>18`. Otherwise `new` for an unrelated sentence, `revise` if the ending changed a named position in the opening |

**Which statement?** At stage 1, take the first independent clause whose predicate is shown. Pass over invocations and oaths unless there is nothing else. Use a subordinate clause only if its main clause is cut off. At stage 2, take the first clause of any kind whose predicate is among words 17–24. If there is none, take the earlier clause that the new words extend.

## The definition of agreement

Two answers to one card and stage are the **same** when all of these hold:

1. Both verdicts are `C`.
2. The two spans share at least three quarters of the stretch they cover together.
3. `pred`, `subj`, `obj`, `force`, `neg` and `voice` are identical, with no `?`.
4. Those entries name at least two different words on the card.
5. Both sorters (below) placed the two glosses together.
6. At stage 2, the tie is `fill`, `add`, `tell` or `why`, with the same kind and the same two positions.

A **shared fragment** is a *same* at stage 1. A **continued assertion** is a *same* at both stages. Everything else is reported by name and does not pass:

| Outcome | Meaning |
|---|---|
| `conflict` | Both read it, but at least one entry differs. The usual form of "same topic, different statement" |
| `open` | No contradiction, but a doubt, too few named words, or spans too far apart |
| `unlinked` | The new words are read alike, as a separate sentence or a revision |
| `one`, `none`, `missing` | One reader, neither reader, or an answer not returned |

The three-quarters line is a working choice. Fix it before reading.

### Hard cases

The examples are invented and only illustrate coding.

| Case | Rule | Example |
|---|---|---|
| Boundary | Edge words that need unseen text stay out of the span. Within 16 words, spans may differ by up to four. If a role is missing, enter `x`. Two `x` entries match but do not count toward rule 4 | A card opening mid-sentence can pass on its verb and object |
| Subject | Name the person, not the grammar. A verb ending, attached pronoun or omitted noun is recorded at the first word that names its referent | `1 كتب 2 المعلم 3 رسالة 4 إلى 5 أخيه 6 وأرسلها 7 مع 8 التاجر`. For word 6, "the teacher sent it" is `subj 2`. "The brother sent it" is `subj 5`. Both concern sending a letter, and the result is `conflict` |
| Speech | If a word of saying introduces a full clause on the card, code the first independent clause inside the speech. If the speech is cut off, code the saying. Assume `0` unless words on the card show a change of voice | `1 قال 2 الرجل 3 لابنه 4 افتح 5 الباب` gives `pred 4, subj 3, obj 5, bid, voice 1` |
| Ellipsis | An omitted word is entered at the word that supplies it. The clause counts as standing at its first named role. At most one word may be supplied. If nothing on the card supplies it, the verdict is `U` | `1 پدر 2 کتاب 3 را 4 آورد 5 و 6 مادر 7 قلم 8 را`. The second clause is `pred 4, subj 6, obj 7` |
| Verb phrases | With an auxiliary, copula or light verb (كان، است، شد، کرد), enter the word that carries the content | In نازل شد, enter نازل |
| Noun chains | First noun of an *iḍāfa* or *ezāfe*, first of joined nouns, first of a run of titles. Never a preposition or را | |
| Passive | The grammatical subject stays `subj`. "He created man" and "man was created" therefore conflict | Note such pairs separately. They are the nearest misses |

### Two languages

Positions and closed codes need no translation. The meaning of the words does. Two bilingual **sorters** receive the glosses for each card in random order, with the source words but no reader, card type or other entry. They put two glosses together only if one could replace the other in a translation without changing what is said to happen. Neighbors such as *praise* and *worship* stay apart. They ignore who acts on whom, which is already coded. If the sorters split, `sense` is `?`. Report how often they agreed.

Arabic and Persian cards are never paired with each other. An Arabic quotation in a Persian card keeps the same numbering and follows the speech rule. Correct each card's language by eye first, because the supplied labels are approximate.

## Procedure

1. **Freeze.** Record cells, numbers, salt, form, readers, model versions and prompts. No one may be both a reader and a custodian, sorter or author of the source readings.
2. **Draw.** Take one 24-word run per family, inside one paragraph, by SHA-256 order. Let the digest choose the starting word, so that awkward edges are represented. Do not skip a passage for its wording. Use at least 12 passages per cell and 36 in all.
3. **Label before reading.** The supplied record fields have no genre, so a custodian assigns it by hand. Mark `quoted` if five or more consecutive normalized words occur in another family, or if someone who knows the sources identifies scripture, tradition or verse. Drop a passage only if no matched ending exists, and count it.
4. **Choose readers.** Test everyone on ten practice passages not used again. They qualify in a language with the source's `pred` and `subj` in at least eight. Report how many were tried and their experience with this literature. Do not replace a reader because of later answers.
5. **Allocate.** Six readers, two per packet. Rotate the cards within each cell. Nobody meets a passage twice.

   | Packet | Passage 1 | Passage 2 | Passage 3 |
   |---|---|---|---|
   | A | W | X | L |
   | B | X | L | W |
   | C | L | W | X |

6. **Order.** The two readers of a packet use opposite orders. One starts with the block of lists and the other ends with it. Shuffle W and X together and separate cards of one cell where possible.
7. **Read.** Say that some cards join words from different places and must not be quoted as scripture. Lock stage 1 before showing words 17–24. Show the ending on every W and X card, including those judged `N`. Give no feedback. After all cards are locked, ask which were recognized.
8. **Sort**, then prepare the source reading. Two scholars with the full context fill the form for each W card. If they differ, that passage has no source reading.
9. **Score** with the frozen file. Publish every row and gloss.

## Decision

**Main result: pairs of human readers, passages neither quoted nor recognized.** Two paired comparisons, each a two-sided exact sign test at 5%:

* W gives a shared fragment more often than L.
* W gives a continued assertion more often than X.

Both must hold, with at least 24 passages in each. Requiring both means no correction for two tests. With 12 passages that all differ, 10 must favor W. Fewer than six differing passages can never reach 5%. Show the same table with quoted and recognized passages included. If the conclusion changes, call it unsettled.

Agreement can still be shared error. Report how many shared readings match the source reading. Below nine in ten, do not call the agreement understanding. That line is also a working choice.

| Result | What may be said |
|---|---|
| Both hold, and shared readings match the source | These readers recovered the same continued assertion from the order of the words, in these cells |
| Only the first holds | They share fragments. Continued assertion is not shown |
| Neither holds | This form and these readers do not separate understanding from guesswork |
| Only machine pairs succeed | Separate machine readings coincide. Human understanding is untested |

**Genre.** Report W, X and L for every cell with exact intervals. A miss may count against a new passage only in a cell with at least 12 W cards and a lower limit above one half, which takes 10 of 12 or 15 of 20. Litanies and lists may be well understood and still fail a test built on statements. If a cell points the other way, do not extend the result to it. Some cells may be impossible: [verify.json](verify.json) lists only four Persian works by the Báb in each of its two test splits.

**Machines.** Two sessions of one model are one reader measured twice. Score *two models* and *one model twice* apart from people and never pool them. L shows how often they guess alike, and the source reading shows how often they are wrong alike. Self-report does not detect memory. In a fresh session, after the answers are locked, show words 1–16 and ask for the next eight. Four consecutive correct words mark that passage `known` for that model. A model may not sort its own glosses.

**Order effects.** Compare acceptance in the first and second half of each reader's cards. This is descriptive. Reversed orders balance a steady drift but cannot remove every carry-over.

## Using it on a new passage

1. Apply the frozen reading rule. Build W, X and L from its output, where W means *the order the rule delivered*. Count every candidate made.
2. Shuffle these among the calibration cards, using the same readers. Score them in a separate file.
3. Report a shared continued assertion only if a human pair agrees at both stages and the calibration succeeded. Give the X rate beside it, with its upper limit. With 0 passes in 24 that limit is still 14%. Multiply it by the number of candidates to see how many chance passes are possible.
4. Repeat with a second pair of readers and an unread continuation before relying on it.

A candidate has no source reading, so its agreement can never be checked for shared error in the same way. This is the main limit on any claim about new words.

## Evidence and analogy

* **Evidence in this folder:** crossing phrases supported the genuine order in 62 of 552 and 71 of 540 written sets and in none of the exchanged ones (verify.json). That concerns phrases. It shows no reader's understanding.
* **Evidence this protocol could give:** what these readers share about continuous published prose.
* **Analogy:** passing from continuous prose to words selected at a distance, whose grammar may be looser. Sensitivity could be overstated.
* **Outside its reach:** intention, hidden design, novelty and authority.

## Weak points of this design

* It scores one statement per stage. Readers may agree on that and differ elsewhere. The published glosses show this.
* L is an unusual task. Beating it shows that order matters, not that everything was understood. A short familiar phrase in the opening can also produce a shared fragment, so the comparison with X carries more weight.
* Some exchanged endings will read well. That is the rate being measured, not a reader's mistake.
* The rules are strict. They will reject some pairs whom a scholar would call agreed. This affects all three cards alike, but it lowers sensitivity.
* Six readers support a statement about these passages, not about readers in general. A second set of six is a replication and should be scored separately.

## The scorer

`python3 -B score.py RAW OUT` checks its assertions on an artificial example and writes `example.tsv`, `example-scores.json` and `example-cards.tsv` to OUT. RAW is never opened. Add a third argument to score a real file as well.

The file is UTF-8, tab-separated, with one row per reader, card and stage:

`passage cell quoted arm pair reader kind turn stage verdict span force neg voice pred subj obj sense link known`

`arm` is W, X or L. `kind` is `human`, a model name, or `key` for the source reading. `turn` is the card's place in that reader's order. `sense` is a letter, equal within a card when the sorters put the glosses together. `quoted` and `known` are `y` or `n`. L has no stage 2. An `N` or `M` row holds `-` in every answer cell. The script stops if a reader met a passage twice, an answer is absent or a code is invalid.

In the output, `supported` is one comparison, `both_supported` is the pair of them for passages neither quoted nor recognized, and `a_miss_counts` is the genre rule. Only `two humans` decides. The example's 36 rows were written by hand to exercise the rules and are not findings.
