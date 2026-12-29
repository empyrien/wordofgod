# Who or what is left unnamed?

**Can the grammar around an unnamed term tell us whether it is a person or a thing?** Arabic and Persian offer a direct way to ask. In الى من آمن, “to whoever believed”, no noun is given, but **من** says that the missing term is a *who*. In بما نزل, “in what came down”, **ما** says that it is a *what*. We hide that choice, infer it from the surrounding grammar, and check it against the text. No word is proposed at any point.

Status on 24 December 2026: written before any result was seen. The script has not been run. The examples above are ours and are not citations.

## What carries over from the Báb’s example

| | Statement |
|---|---|
| Evidence | In the Commentary on the Verse of Light ¶13, as reported in [README.md](../shadow-words/README.md), the Báb compares two terms, names one and declines to name the other. |
| Evidence | The clues there included a number, a contrast and a Qur’ánic allusion. The proposed rule of changing one letter did not transfer. |
| Analogy | An ordinary “whoever” or “whatever” also leaves a noun unstated. It need not conceal anything. |
| Question | If grammar shows the role of the unstated term in ordinary cases, can it also help where the wording leaves the role open? |

The supplied notes include studies that predict a pronoun, a verb ending or a specific word. We found no test of this *who* or *what* choice in them. They summarize a larger register that we have not seen, so an earlier version may exist.

## The rule

**Arabic places.** Take من or ما directly after على, الى, في, عن, كل or جميع, and the joined forms بمن/بما, ممن/مما, عمن/عما, فيمن/فيما. An initial و or ف is allowed. These settings largely exclude من “from” and ما “not”. Skip من if it is written with *i*. Leave out لما and كما, which often mean “when” and “as”. Use records labelled Arabic, and skip paragraphs with clear Persian words or letters, because بما can mean “to us” in Persian.

**Persian places.** Use pairs that differ only in the hidden choice: هر که/هر چه and کسی که/چیزی که, joined or separate, with or without را. Leave out آنکه, which often means “that”.

**What the rule may see.** It sees the governing word and the grammatical shape of the next two words. A shape is a listed function word, an attached article, or a first letter and an ending. Nouns and verbs themselves are hidden. For example, after بما, the word كتبنا is seen only as “ending نا”.

**How it decides.** Count *who* and *what* in the training places for each combination of governing word and shapes. A sparse combination is pulled toward the broader one with a fixed weight of ten. There is nothing to tune.

## Which passages are used

* **Learn:** the Báb and Bahá’u’lláh, splits 0–2.
* **Test:** Bahá’u’lláh, splits 3–4. Arabic and Persian are separate tests.
* **Fresh wording only:** drop a test place if its governing word and next three words occur in training. Count a repeated test window once.
* **Prior cases:** leave out the whole family of all nineteen records cited in the supplied notes, including BB00046.
* **Explicit refusals:** keep every place within twelve words of a candidate refusal out of learning and scoring.

Earlier studies used this collection for other questions. The test passages are new to this rule, not to the project.

## What would count as success

The rival knows only the governing word. This matters because بما may simply be far commoner than بمن. The score is the gain in log probability for the choice the text makes, averaged within each family and then across families.

Each language needs at least 30 test families and 100 places of each kind. Otherwise it is reported as too few cases. It passes only if **all three** hold:

1. A sign-flip test over families gives p < .005, which allows for two languages.
2. The gain exceeds all 99 runs in which *who* and *what* are shuffled in training within each governing word.
3. The rule removes at least a tenth of the rival’s errors, averaged by family.

Two further runs are secondary: learning from the Báb alone, and testing on ‘Abdu’l-Bahá. The output also compares a rule that remembers the exact next word. If that rule does much better, vocabulary carries information that the grammar misses.

We expect one direction in advance. When the next word ends in نا, as in “what We wrote”, the doer is often already supplied, so the unstated term should more often be a *what*. The script reports this separately. The same ending can also mean “us” or “our”.

## Moving to places where the text does not say

**الذي** can mean “the one who” or “that which”. The script applies the learned rule to fresh الذي places with no noun before them. If there are enough, it selects 20 where the grammar shifts toward *who* and 20 where it shifts toward *what*, all from different families. They go into a shuffled packet with no scores.

Three readers of Arabic should work separately, before anyone opens the key. For each item they mark *who*, *what* or *cannot tell*, and say which words decided it. We count agreement between the rule and the majority. A tie or *cannot tell* is a miss. The threshold is **28 of 40**, which has a probability of about .008 if each item is an even chance. Read this result only if the Arabic test passes.

The script also lists candidate statements such as “We did not mention his name”, with the pronoun on the name and any nearby placeholder. This list is **unscored**. A person must read each passage before calling it a refusal. The search patterns are ours, will miss other phrasings and may catch ordinary sentences.

## What the text may leave uncertain

* Written ما can introduce an act: “for what they did” may mean “for their doing”. We code it as *what*, although no thing may be missing.
* كل من can mean “each of”, and rarely “eat of”. An unvowelled على can be the name ‘Alí. We require a final form that allows “upon”.
* *Who* can refer to God, a person or a group. The test does not distinguish them.
* Shapes come from spelling. An ending ه may belong to the verb’s object, a possessor or the word itself.
* Language labels are approximate, and quotations are not marked. Dropping shared windows removes only some of them.

For this reason `audit.tsv` contains up to 30 random places of each kind per language. A reader should check them before the result is interpreted. If fewer than 54 of 60 are coded correctly in a language, treat that language’s result as unreliable.

## Reading the outcome

| Result | What we may say |
|---|---|
| Arabic or Persian passes | In that language, nearby grammar helps show whether an unstated term is a person or a thing. |
| Only the shuffle or p-value check passes | There is a trace, but it is too small to guide a reader. |
| Does not pass | These shapes add no dependable help beyond the governing word. |
| The blind packet also reaches 28 | The rule transfers to wording that leaves the role open. |

None of these outcomes identifies the missing word, shows an intention to conceal, or produces a new passage. At most, a reader facing an explicit refusal would have a tested reason to look first for a person or for a thing.

## Running it

```
python3 -B test.py RAW OUT
```

OUT is a directory. The script uses `records.csv` and `forms.tsv`, checks its own small examples first, and uses fixed random seeds.

| File | Contents |
|---|---|
| `summary.json` | Results, counts, exclusions and input checks |
| `scored.tsv` | Every scored place with its original words and both probabilities |
| `cells.tsv` | What was learned from the governing word and first shape |
| `audit.tsv` | Random places for checking the labels |
| `packet.tsv`, `packet_key.tsv` | Blind items and their key, if there are enough |
| `refusals.tsv` | Candidate statements of not naming, for reading |
