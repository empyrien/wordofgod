# When "in it" follows "which", do we know what "it" is?

**The first parser confused two questions: whether the pronoun agrees with الذي or التي, and which noun they describe.** This proposal keeps only clauses where the grammar leaves little choice of noun, then asks new readers to check them without seeing the rule.

Written 24 December 2026, after the first audit failed and before anything in split 4 was read. [revised.py](revised.py) has not been executed. I have not seen the corpus. The original [design.md](design.md) and [study.py](study.py) are unchanged, and their result stands: no cards were justified.

## What the failed audit shows

Both readers accepted 33 of the 40 relative clauses in split 0. The same seven fell short for each.

| Clauses | What stands before الذي or التي | Could gender have caught it? |
|---|---|---|
| R13, R19, R26 | A verb. The clause means "the one who" and describes no earlier noun. | No, there is no noun to compare |
| R18, R31 | The second noun of a pair, as in سنّة الله. The clause describes the first. | Yes, but only by checking the noun |
| R01, R36 | The second noun of a pair, with both nouns masculine | No |

**In all seven, the pronoun agrees with الذي or التي.** The program therefore counted agreement in every one. Its 110 right out of 118 shows that two small words match each other. It never tested the noun.

Two more points come from the same notes. Both suggested the new rule, so neither is evidence for it.

* All 16 clauses with فيه or فيها, "in it", were accepted. So were 17 of the other 24. Sixteen out of 16 could still come from a rule that is right only 83% of the time.
* Nine accepted clauses have a noun without the article, such as مقام الذي. By form alone this could also mean "the station of the one who". The readers settled it from context.

## The rule

> He sat **in the house** *which* | *in it* were his father's books.

| Step | Requirement | What it is meant to exclude |
|---|---|---|
| 1 | The clause finder in study.py accepts the clause | Same lengths, paragraph limits and Persian filter as before |
| 2 | The word before الذي or التي has the article and at least three more letters | Verbs, and "the station of the one who" |
| 3 | A preposition governs that word directly: في من الى على عن, or attached بـ لـ كـ. هذا ذلك هذه تلك may come between. | The second noun of a pair, as in "the door of the house which" |
| 4 | فيه or فيها is the very next word | Titles such as "the One to Whom" or "by Whom", and pronouns deeper in the clause |
| 5 | No visible gender disagrees | Links that agreement can rule out |

Clauses are dropped if their wording also occurs in another main record, as in the first study. Each work supplies at most one clause.

By construction, this rule rejects all seven failures. That counts for nothing. It also rejects many good links. At most eight of the 40 audited clauses could meet it (R07, R12, R14, R16, R21, R30, R34, R38), and the notes do not show whether a preposition came first.

## False matches that could remain

| Possible error | Example in English | What could reveal it |
|---|---|---|
| The clause describes a noun farther back | "a letter from the city, in which he wrote" | Gender if the nouns differ, otherwise a reader |
| "The one in whom" begins a new phrase | "He saw in the garden the one in whom he trusted" | A reader |
| The word only looks as if it has the article, like الواح, "tablets" | "in tablets of the one in whom" | A reader |
| من means "who" and a verb follows | "who met the one in whom" | A reader |

Step 3 excludes one kind of error but can admit the first kind in this table. That is why the rule needs a new audit.

## Agreement is a constraint, not evidence

| Question | How it is checked | What it can show |
|---|---|---|
| Does a visible gender disagree? | A noun in ـة, or one after هذا or هذه, is compared with الذي or التي | It can reject a link. Agreement cannot confirm one, because many other nouns would agree too. |
| Does the noun matter once gender is equal? | See below | The noun and "in it" belong together as a group. No single link is proved. |
| Is this link right? | Readers, without the rule | The only direct evidence |

**The comparison with gender held equal.** Splits 1 to 3 show how often "in it" follows each noun. In split 4, each link is paired with a clause of the same gender from another work, where the noun is also governed by a preposition but "in it" does not follow. The program asks which of the two nouns was more often followed by "in it" before. Gender cannot help, because it is the same in both.

The result counts only if a one-sided sign test gives p ≤ .05 twice: with all pairs, and without the commonest noun. Otherwise one familiar phrase, perhaps "the day in which", could explain it. Even a pass is ordinary word association. Days and places are things one can be "in".

## Protecting split 4

The script first reads splits 1 to 3. It stops with split 4 unopened if any of these holds:

* Fewer than 40 works per split, on average, have a link.
* Fewer than 20 works per split, on average, have a comparison passage.
* Among works where the noun shows its gender, الذي or التي disagrees in more than 5%. Similar errors would then be likely where gender is hidden.

I cannot predict whether enough works will qualify. If they do not, that is the result, and split 4 stays available.

## The separate audit

If split 4 is opened, the script writes `reader/passages.md` with up to 40 links and 20 comparison passages in mixed order. In the comparisons, "in it" follows a definite word that may be an adjective or the second noun of a pair. The right answer there is often an earlier word.

The Arabic is unaltered apart from two marks. An invented example:

> و جلس الرجل القديم في البيت [الذي] {فيه} كتب والده منذ سنين طويلة

Readers are not shown a proposed answer. They write which word is described, whether the pronoun refers to it, any other word that would fit, their reason, and the source if they know it.

* **Readers.** Two people who read classical Arabic, working separately. They should not have written the earlier notes or seen this folder. Give them only the `reader` folder. The files do not say who wrote the earlier notes, which agree on 39 of 40 entries. If AI readers are used, report "masked AI readings", not a human audit.
* **A link is right** only if both readers name the noun the rule chose, answer yes for the pronoun, and give no other word.
* **Pass mark.** 38 of 40. The earlier mark of 36 was too easy: a parser right 33 times in 40 would reach it about 15% of the time, but 38 only about 2%. With 30 to 39 links, `summary.json` gives the equivalent mark. The script writes no packet with fewer than 30 links or 10 comparison passages, or if more than 1% of the works differ from records.csv in word count.
* **Check on the readers.** In at least one comparison passage, a reader must name or allow a word other than the nearest. If none does, they may simply be copying the nearest word, and the audit is not interpreted.

A pass at 38 of 40 would mean the rule is probably right at least 85% of the time in works like these. It would not mean that every link is right.

## What may be said afterwards

| Audit | Same-gender comparison | Conclusion |
|---|---|---|
| Passes | Passes | The rule usually finds the noun, and the link involves more than gender |
| Passes | Fails | The rule usually finds the noun. The program found nothing beyond gender. |
| Fails | Either | The rule is not reliable enough to rejoin passages. Stop. |

After split 4 is opened, no word list, length or threshold changes. A further rule would have no unused material here to test it on.

None of these results would restore the reading cards. Only 13 works had usable "but" or "because" pairs, and this rule does not change that. Nor would they bear on a hidden text. They concern how ordinary Arabic clauses attach.

## Limits

* The links may come from a few nouns of time and place. The summary reports how many different nouns are in the audit.
* Short nouns such as السرّ are missed, as are nouns with a possessive, such as اسمك, and nouns followed by an adjective.
* ـة and the demonstratives reveal only some genders. The 5% check therefore sees only some errors.
* A passage shows at most 25 words before the cut, so an earlier noun may be out of view.
* The aggregate counts for splits 1 to 3 were known when this was written. No text from them was seen.
* The transcription is not checked against a printed edition or manuscript.

## Run

`python3 -B revised.py RAW OUT`, once, with study.py in the same folder. It first tests the rule on seven invented sentences.

| Output | Contents |
|---|---|
| `summary.json` | Status, reasons for stopping, all counts, file hashes |
| `links.csv` | Every classified clause, with positions |
| `pairs.csv` | The same-gender comparisons, if split 4 was opened |
| `reader/` | Passages and a blank answer sheet |
| `private/key.csv` | Sources and the rule's choices. Keep closed until both answer sheets are saved. |

Read `status` first. `study_py_is_the_version_first_run` should be true.
