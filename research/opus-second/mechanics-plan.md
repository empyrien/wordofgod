# What makes three invented pairings so productive?

Follow-up plan by Claude Code Opus 5.6, December 2026. [Report](report.md) · [Review](review.md) · [Shared grammar](shared-grammar-plan.md)

This was written after every result of the study was known, and before any program for it exists. It uses the searched part only. It changes no count, level, rank or outcome.

Pairings 11, 16 and 28 give 139, 100 and 105 passages. None of the other 96 gives more than nine. These three are also the only ones that join ك, “your”, and ه, “his”, at the end of a word. My report named a change of pronoun inside set phrases as the likely cause. This plan tries to break that explanation.

## Is it already answered?

Only in part.

- **The match is known, the cause is not.** Six more pairings join the two letters only before the last letter, and they give 0 to 4 passages. So the cut described below will probably work, and it is the least informative step.
- **The total amount of choice is not the reason.** All 99 were matched on how many words have a lexical twin. Choice at the ends of words was not matched.
- **The check without grammatical replacements** took the real shapes from 75 to one. The review gives no figures for these three pairings. The full output, `review/lexical.json`, appears to store whole paths, so I have not read it. The shared-grammar plan does not take this link apart either.

## Three explanations

| Explanation | What it says |
|---|---|
| **Structural** | Any join at the end of a word does this if it offers enough changes. It does not matter that the letters are pronouns. |
| **Inflection** (mine) | Both letters are endings of the same words. A whole sentence can pass from “your” to “his” and stay ordinary Arabic. |
| **Recurring phrases** | A few stock phrases exist in both forms and are counted wherever they occur. |

## The intervention

Take the three pairings and change only how letters are joined at the end of a word.

| Version | At the end of a word | New searches |
|---|---|---:|
| As run | ه is joined to ك | 0 |
| **Cut** | ه stands alone | 0 |
| **Root letters** | ه stands alone. ب د ر س ل و form one group, or in pairing 28 ب ر س ع ق ل و | 3 |
| **“His” and “my”** | ه is joined to ي instead. In pairing 16 this brings in ض and ظ, which already stand with ي | 3 |
| **Only this link** | ه is joined to ك, and every other letter stands alone everywhere | 0 |

The root letters are all the Arabic letters that stand alone there in that pairing and end none of the endings in my affix rule. They make 15 or 21 new links in place of one. That favours the structural explanation on purpose.

Two versions need no new search. Removing links only takes choices away, so any text left after the cut was possible before it, with the same score. The cut therefore needs only the saved paragraphs that reached T in that pairing. The single link needs only those that reached T in all three.

**Score.** The count of test C: different passages at T = 22, with the frozen rule and the same checks. The line is nine, the highest count among the other 96. For each version I also count the running words that have more twins than in the cut version. The root letters are a fair rival only if they reach at least as many words as ك and ه do. If not, the structural explanation stays open.

**Phrases.** These come from the saved passages of the three pairings. A phrase is four words in a row of the second text, at least one of them changed. Nine phrases are chosen one after another, each time the one found in most of the passages not yet covered. Ties go to the phrase met first in catalogue order. If nine phrases held every passage, counting each phrase once would make the pairing ordinary.

## What I expect

| Comparison | I expect | How sure | Against me |
|---|---|---:|---|
| Cut | At most 9 in each, and 95% of the 344 gone | 95% | More than 9 in any. The link is then not the whole cause |
| Only this link | 10 to 100, perhaps 50 | 85% | 9 or fewer. My report’s “enough for a hundred passages” was then too strong |
| Root letters | At most 9 in at least two | 85% | Half the original count or more in at least two. The cause is then structural |
| “His” and “my” | More than 9 in at least two | 65% | 9 or fewer in at least two. Inflection in general is then not supported |
| Phrases: passages left without the nine | More than 9 in each | 75% | At most 9 in each. Recurring phrases are then enough |
| Phrases: share covered by the nine | At least half | 55% | Less than a quarter. My report’s “inside set phrases” was then wrong |

The root letters and “his” and “my” carry the weight. My explanation stands only if the cut and both of these come out as expected, and more than nine passages are left without the nine phrases. If only “his” and “my” fails, the effect belongs to “your” and “his” alone, and the phrase count shows whether a few phrases carry it. Results between the stated limits are undecided and will be called that.

## Checks and cost

- Unedited, pairing 28 must return its 105 saved passages. One cut pairing is also searched in full and must agree with the short route.
- The program imports the frozen modules unchanged and needs only Python 3.9. It reads the searched panel and the saved results, and writes to a folder of its own. It is tried on invented text first.
- It prints and saves numbers only, never a word, a phrase or a place.
- There are eight full searches at about five seconds each. I expect less than two minutes. After four minutes it stops, and I report that.

## Limits

- **Chosen after the fact.** I picked these pairings for their high counts and then looked for something they share. With hundreds of possible links, a shared one can turn up by luck. The check uses the same texts, and a T that these three pairings pushed up. It tests a mechanism on this material. It is not independent confirmation and has no p-value.
- **Letters are not grammar.** The study writes ة as ه and ى as ي, and all three letters can belong to a root. “Your”, “his” and “my” are shorthand.
- **More than one difference.** Pronoun endings may crowd together, as in a prayer, where root letters do not. A low count for the root letters would not say whether the crowding or the fit with neighbouring words does more.
- **“My” may be too rare here.** A low count for it would limit the claim. It would not refute inflection for “your” and “his”.
- **My choices.** Four words, nine phrases and the line of nine are not derived from anything deeper.
- **Scope.** The real shapes do not join ك and ه. Nothing here can explain their 75 passages, and nothing bears on a second text or its meaning. That these letters are pronoun endings is elementary grammar. The result would describe my controls and no more.

Every version is reported, whatever it shows. No other letter, link, pairing, level or phrase length will be tried. If the explanation holds, the three pairings still stay in the comparison. They would show what one grammatical ending does under this rule.
