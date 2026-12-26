# Does agreement put two halves back together, or does the thought?

**Agreement can choose between two halves only when their genders differ.** This study measures how often that happens in Arabic works by Bahá'u'lláh. It then asks whether readers can still rejoin halves when agreement gives no help.

Written 24 December 2026, before any run. [study.py](study.py) has not been executed. These are published texts, so nothing here searches for a new reading.

## Is there scope for a controlled reading?

| Where the text is cut | After hiding names and gender | Scope |
|---|---|---|
| After الذي or التي, "the X by which" | The hidden noun was the link. Most "by which" clauses would fit. | None. Used as a control. |
| After لكن, بل or لأن, "but", "rather", "because" | The contrast, correction or reason remains. | Possible, if at least 40 works qualify. |

I have not seen the corpus, so I cannot say whether 40 works will qualify. The script counts them and writes cards only if every condition below is met.

## What prompted this

| Point | Source | Kind |
|---|---|---|
| With names hidden, readers were right in 14 of 15 answers where a gender still showed, and in 2 of 9 on the other prayer passages. | audit.md | Evidence, noticed after the answers were seen |
| P01 and P07 had the same visible opening but different continuations. All six answers were wrong. | audit.md | Evidence from two passages |
| Some readers chose the more regular wording without using the opening. | audit.md | Evidence from three passages |
| The first "by it" after الذي or التي usually agrees with the noun before it. | Arabic grammar | General knowledge, checked here |
| Bahá'u'lláh's prose may behave like the pilot prayers. | None | Analogy, tested here |
| A clause after "but" may be recoverable from what precedes it. | None | Conjecture |

The pilot used rows of the Báb's light prayers, where a changing name is followed by "all of it". This study changes the author, the works and the grammatical link. I read only the one-line entries in map.md. None reports this cut, although 197 and 203 concern agreement in familiar formulas.

## An invented example

> He looked at the **house** *which* | *in it* (masculine) were his father's books.
> She sat under the **tree** *which* | *on it* (feminine) birds sing in the morning.

Swap the parts after the bar and both pronouns are wrong. Agreement has found the right halves without knowing what a house or a bird is. Had both nouns been masculine, it could not have chosen.

> The gardener watered the roses every day, **but** | the well was dry by summer.

Here a reader might expect some obstacle. That is the kind of link the second part looks for.

## Hypotheses

1. **Form.** When one clause is masculine and the other feminine, the nearby pronoun picks the source arrangement in at least 80% of works. This is ordinary grammar. Passing shows that the parser can see it, and nothing more.
2. **Limit.** Agreement never separates two halves of the same gender. This is true by construction, so it is not tested. The script reports how many halves in a work remain possible after agreement has been used.
3. **Content.** Readers rejoin halves cut after "but", "rather" or "because" when agreement, names, shared roots and length cannot help.

## Works and clauses

* Main records, panel BH, language ar, at most one pair of each kind per work.
* Split 0 is used only to audit the parser. Splits 1 to 3 supply the test. **Split 4 is not used** and is kept for a repeat.
* The six BH works cited by number in this folder are excluded, with their families. Others, such as the Friday prayers and the Long Healing Prayer, are named without a number. Add their numbers to `EXCLUDED` before the first run or accept that they may each supply a pair.
* A paragraph is set aside as Persian if it contains پ چ ژ گ or one of كه را از است در.

| Rule | Setting |
|---|---|
| Opening | 5 to 12 words before the cut, within the paragraph |
| Second half | 6 to 10 words after it, ending before the next cut word |
| Relative clause | الذي or التي standing alone, after a word that is not a particle or pronoun |
| Pronoun | One of ten prepositions with ـه or ـها, within three words of the cut |
| Shared wording | Dropped if eight consecutive words, or the five around the cut, occur in another main record by any author in splits 0 to 3 |
| Pairs | Same work, no overlap, chosen by a fixed hash |

The shared-wording rule removes stock formulas, copies and quotations of the Báb that match exactly. A paraphrase will escape it.

## Part 1. Agreement alone, by program

For two clauses, add one point for each pronoun that agrees with its opening and subtract one for each that does not. Compare the source with the exchanged arrangement. The result is right, wrong or silent.

| Comparison | Question |
|---|---|
| One masculine and one feminine clause | Hypothesis 1. Petitions and other prose are also shown separately. |
| The same works, using the first pronoun 11 to 22 words after the cut | Is the effect local? If this does as well, the passage simply keeps one gender. |
| Two successive clauses of any gender | How often can agreement decide in material not chosen for it? |
| All relative clauses in a work | How many halves does agreement leave for one opening? |

## Part 2. Cards for readers

| Card | What is visible | What it checks |
|---|---|---|
| form (12 works) | Relative clauses of opposite gender, names hidden, gender shown | Can readers use agreement? Only pairs the program already gets right are used. |
| neither (40 to 48) | Relative clauses of the same gender, names and gender hidden | Do topic, style or memory give the answer away? |
| thought (40 to 48) | Clauses after the same joining word, names and gender hidden | Hypothesis 3 |

**Hiding gender takes two steps, because Arabic usually leaves the masculine unmarked.** Blanking feminine words would itself reveal them.

1. Replace with ▢ the pronouns and demonstratives, the endings ـه ـها ـة ـت, and an initial يـ or تـ. Also hide listed names, any word after يا or ايها, and the two words before a relative.
2. On *neither* and *thought* cards, accept a pair only if both second halves show the same kinds of person, number and gender in the source spelling, have equal length, and share no root with either opening.

A root counts as shared if two words have three strong letters in the same order, or a two-letter root closes the longer word. This removes some unrelated words too.

**Each pair is used twice.** One deck shows the first opening and the other shows the second, with the same two choices. A reader who just prefers one choice gets one right and one wrong, which counts for nothing. A fixed draw decides which deck gets which opening. A pair is *right* if both cards are right and *wrong* if both are wrong. If neither opening matters, these are equally likely, even when one session answers a whole deck.

Use six readers, three per deck, and take the majority. No session sees both decks, this page or the key. Readers first give a literal reading, one sentence on what they expect next, and any source they recognize. They save these before seeing the choices.

A card is significant at one-sided .05. For example, 5 of 5, 9 of 11 or 17 of 24 decided pairs would pass. A majority that is right on 65% of cards would get about 42% of pairs right, 12% wrong and 46% split. The script prints the resulting chance of passing with 40 works.

## Form, content and thought

| Level | Evidence required |
|---|---|
| Form | The pronoun picks the half. No reader is needed. |
| Content | *Thought* cards pass and *neither* cards do not. |
| Thought foreseen | The sentence written **before** the choices also picks the right half. Two judges without the key match it to X, Y or neither, and must agree. Count these answers in the same way. |

**Choosing the right half is recognition. Only the last level is evidence that the opening conveyed what came next.**

## When to stop

Conditions marked ✓ are applied by the script, which then writes no cards.

| Stop if | |
|---|---|
| More than 1% of the studied works differ from records.csv in word count | ✓ |
| Split 0 supplies fewer than 40 clauses of either type for the audit | ✓ |
| Fewer than 30 works have a pair of opposite gender, or fewer than 80% of them are right. Silent pairs count against. | ✓ |
| Fewer than 40 *thought*, 40 *neither* or 12 *form* works | ✓ |
| Counting blanks or repeated small words rejoins the halves, or does the reverse (two-sided p ≤ .0125, for four checks) | ✓ |
| Fewer than 36 of 40 clauses are parsed correctly in either audit list. Unclear counts as no. | By hand, before any card is released |
| More than 25% of pairs are recognized, or fewer than 30 *thought* or 30 *neither* pairs remain after removing those. A pair is recognized if any reader names its source or supplies its next words. | On the first sheets, before the second are given out |

**No threshold, word list or length is loosened after a run.** A corrected parser is a new study with its own name, tested on split 4. If too few works qualify, that is the result.

## What the results would mean

| form | neither | thought | Conclusion |
|---|---|---|---|
| fails | any | any | Readers missed a visible cue. No conclusion. |
| passes | passes | any | Something other than agreement gives the halves away. Do not interpret *thought*. |
| passes | fails | fails | Nothing beyond agreement was found. A small effect could have been missed. |
| passes | fails | passes | Content helped. Call it a lead unless *thought* also beats *neither* on right against wrong (one-sided Fisher test, .05). |

Even the strongest result would show only that connected prose stays connected when its gender is hidden. It would say nothing about a second text or an intention to conceal one.

## Limits

* The word lists are short. لكن with an attached pronoun, and names not listed, are missed.
* A verb prefix after و ف ل or س stays visible, as do broken plurals and some vowel marks. Matching in step 2 reduces these clues without removing them.
* Blanks make reading harder, so failure may reflect the masking.
* A second half may stop in the middle of a clause.
* AI readers may remember these texts without saying so. The *neither* cards are a partial check.
* *Neither* and *thought* cards differ in grammar as well as in content.
* The strict matching favors longer works, which supply more pairs to choose from.

## Run and check

`python3 -B study.py RAW OUT`. It uses `records.csv` and `forms.tsv` and does not need the other two files. It first tries the rules on the invented house and tree sentences and stops if any fails. [test.py](../paired-leaves/test.py) imports an earlier `study.py` that is not in this folder, so keep the two apart.

| Output | Contents |
|---|---|
| `summary.json` | Status, obstacles, all counts, hashes |
| `clauses.csv`, `works.csv`, `pairs.csv` | Every clause, work and pair, with positions and no text |
| `audit_sheet.md` | Up to 80 clauses from split 0, with text |
| `cards/`, `withheld/`, `private/key.json` | Only if no obstacle was found |

Read `obstacles` first, then `how_far_works_got`, which shows where works dropped out. Complete the audit sheet before opening `cards/`.
