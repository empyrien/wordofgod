# Reading the openings with the endings held out

This guide is for whoever runs the test with `pairs.tsv`. Give readers only the section called **Sheet for readers**. The rest reveals how the material was built. No reader has been tested on these stories yet, and nothing here reports a result.

## What the table holds

Each row is one 18-word story in six chunks of three words. `opening1` to `opening4` form the opening. `end1` and `end2` form the ending. The rival opening uses the same four chunks in the sequence given by `order`: 3412 means chunk 3, then 4, 1 and 2. The ending stays last in both versions.

| Column | Meaning |
|---|---|
| `type` | `complete`: the composed opening is a finished sentence. `fragment`: it begins inside a sentence, stops before the sentence is finished, or both. |
| `rival` | `different`: the rival and its ending can be parsed throughout but say something else. `broken`: no single parse covers all 18 words. |
| `meaning` | A translation of the composed story. Square brackets hold missing words and ambiguities. They are not part of the translation. |
| `contrast` | What the rival changes, or exactly where it fails. |

## Prepare the packets

1. Ask a qualified reader of each language to check `meaning`, `rival` and `contrast`. One author wrote both the stories and the key, so the key needs this independent check. Make corrections, then freeze the table.
2. For each row, make the composed opening and the rival opening. Print the 12 words on one line exactly as spelled in the table, without chunk marks, punctuation or added vowels.
3. Remove the ids, `type`, `order`, `rival`, `meaning`, `contrast` and both ending chunks. Use neutral labels and keep the link to the table in a separate file.
4. Show each reader only one version of a story, and balance the versions across readers. If someone must see both, count the second reading separately, because it is no longer independent.
5. Shuffle the openings. Do not say how many are rivals, fragments or broken.
6. Fix the scoring rule and the number of readers before the first packet goes out.

## Sheet for readers

You will see twelve words of Arabic or Persian prose. They may begin or end in the middle of a sentence. They may or may not hold together. Please do not add, remove or move any words.

**Part 1: the opening alone**

1. Translate it literally. Leave gaps visible.
2. For each action, write who does it, and to whom or what. Say what shows this: the form of a word, a preposition or object marker, the usual word order, or only the sense. If two people could fill a role, name both.
3. Say how the actions are related. Which comes first? Does one cause another? Who says what? Whom or what does each description belong to?
4. Describe the edges. What is missing before the first word or after the last? Something missing at an edge is not an error.
5. Look inside. List any word you cannot connect, and the two neighbouring words where the connection fails.
6. Give every other reading the grammar allows, even an unlikely one.
7. Say what kind of word or clause must come next, and whom you expect it to be about.

Hand in Part 1 before you receive the last six words. It cannot be changed afterwards.

**Part 2: with the last six words**

8. Does the ending attach to the opening? To which word?
9. Who does each new action, and to whom or what does each pronoun refer?
10. Does the ending follow from the relation you described, only fit the grammar, or fail?
11. If your reading of the opening has changed, say what changed it.

*Example in English:* "handed the lamp to the guard before the storm because". The giver is missing at the left edge. "To" marks the guard as the receiver. A reason is missing at the right edge. Nothing inside is broken.

## Score the relations

Naming the right topic is not enough. Take the expected relations from `meaning` for a composed opening and from `contrast` for a rival. Apply the same categories to both.

| Category | Use it when |
|---|---|
| Recovered | The actors, the actions and the link between clauses match, and open edges are described as edges. |
| Recovered with alternatives | The expected reading appears together with others the grammar allows. |
| Partly recovered | At least one relation between an actor and an action is right, but another is wrong or missing. |
| Reversed | Roles, sequence, or cause and effect are exchanged. |
| Silently repaired | The reader gives the composed reading for a rival, or adds or moves words without saying so. |
| Not recovered | Only isolated words or a topic are given. |

* **Broken rivals.** The expected answer is the place where the connection fails. Some rivals look like ordinary open fragments until the ending arrives, because the failure lies at or after the join between word 12 and word 13. This applies to A02, A04, A06, A12, P08, P11 and P12. For these, an open right edge is the correct answer in Part 1, and the failure should be found in Part 2.
* **Parts 1 and 2.** Score them separately. A reader who finds the right actors only after seeing the ending has not recovered them from the opening.
* **Unexpected readings.** If a reading accounts for every word, accept it. Add it to the key for all readers and record the change.
* **Word order.** Arabic and Persian both allow varied order. Call an opening broken only if you can name the connection that fails.
* **Gender.** Persian pronouns do not mark it. The translations use *they* for one person unless a word such as *bride* settles the matter. Do not score gender in Persian.

## Interpret the scores carefully

* **Try a simple rule as a comparison.** In A01, A08, P03 and P10, assuming that the first one named is the one who acts, or comes out ahead, gives the right answer in both orders. Score that rule alongside the readers. Success on these four can show attention to word order without showing grammatical analysis.
* **Watch the first word.** Every `complete` opening starts a sentence, but some of its rivals do not. Check whether readers are simply rejecting odd beginnings.
* **Separate two questions about endings.** With a `different` rival, the ending usually fits the grammar but follows less naturally. Report those two judgments separately.
* **Do not treat the stories as 24 independent tests.** Several share a construction, such as two people exchanged around a preposition.
* **Report the raw counts.** Break them down by language, `type` and `rival`, with denominators and missing answers. Keep human and AI readers apart. Repeated calls to one model are not independent readers.
* **Keep the conclusion narrow.** Success would show that a reader can recover relations in short, modern literary prose. It would not show the same ability with older or religious texts, and it would say nothing about whether another text contains a hidden message.
