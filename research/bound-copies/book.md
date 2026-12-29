# Which other writings were to be kept together in one volume, book or sheet?

**There are no findings here yet.** The corpus, `units.py` and `format.csv` were not in this folder. [`leaf.py`](leaf.py) has not been run. I checked its invented sentences by hand only. What follows is the question, the fixed rules and a way to read the result.

## The question

BH00383 ¶6, as quoted in [plan.md](../one-volume/plan.md), says:

> فی‌الحقیقه این دو صحیفه یکی است باید در یکجلد جمع شود

"In truth these two epistles are one. They should be gathered in one volume."

1. Does either author elsewhere direct someone to copy, bind, collect or send two or more *identified* writings in one physical object?
2. When either author says that several writings are "one", what are they one *in*?

## How this differs from the earlier inventory

[units.md](../ordered-pieces/units.md) starts from a verb and two pieces of text. Its `joined_pair` label needs no physical object. This search starts from the object: a volume, book, sheet, notebook or parcel. The writings may be whole works, and no reading order is required. The two lists may overlap. Compare them by record and paragraph before calling a passage new.

## What the known sentence does and does not show

| Point | Status |
|---|---|
| Two epistles are to be gathered in one volume | Stated |
| They "are one" | Stated |
| They are one *because* they share a volume, or share a volume *because* they are one | Inference. The quoted words have no "because" or "therefore". |
| The singular verb است makes them a single text | Not shown. Persian commonly uses a singular verb with inanimate plurals. |
| The two should be read in alternation, or yield a third text | Not stated. Nothing here tests it. |

In ordinary Persian, یکی است can mean "are one and the same" or "are alike, amount to the same". That is general knowledge of the language, not a result from these texts.

## What could settle the meaning of "one"

| Possible sense | What would support it | What would not |
|---|---|---|
| One work in two parts or copies | A statement that one continues, completes or repeats the other | Adjacent catalogue numbers |
| One in subject or purpose | مضمون, مقصود or مطلب named as what is shared | Similar themes noticed by us |
| One in addressee or occasion | The same person or journey given as the reason | Two recipients who knew each other |
| One in standing | "Has the ruling of one", حکم | A shared general title |
| One as an object | "Make them one book", with no other claim of unity | A later manuscript that binds them together |

**The strongest evidence is in BH00383 itself**, in the sentences around the quotation. The script saves ¶¶5–7 in full. Next would be another letter about the same two epistles. The script lists paragraphs that have both names given in plan.md, Nabíl-i-Akbar and Muḥammad before ‘Alí, near a word for a writing. Usage in other passages is weaker. It shows what the expression *can* mean for the author, not what it means here.

## The rules

**Object.** Every hit needs one of these:

| Class | Words | Condition |
|---|---|---|
| Volume | جلد, مجلد, جزوه, کتابچه, دفتر, مجموعه, مصحف, کراسه, طومار | "one", "the same", a preposition, or a verb of making |
| Binding | تجلید, صحافی, شیرازه, الدفتین | The word itself |
| Sheet or book | کتاب, لوح, صحیفه, ورقه, ورق, صفحه, کاغذ, نسخه, رساله and similar | "one" with a preposition or a verb of making. "The same" counts only for words that are mainly physical. |
| Parcel | پاکت, صندوق, لفافه, بسته and similar | "one" with a preposition |

The third row is strict because these words usually name the text and not its material.

**Action.** Collecting, copying, binding, placing or sending, from 14 words before the object to 10 after it. Arabic forms cover imperatives, forms with ل, prohibitions, and imperfects after أن or ينبغي. Persian covers simple and compound verbs, and past stems after باید.

**Writings.** From 30 words before the object to 12 after it. They count as *specified* if they are numbered (دو لوح), dual (السورتين), "both" or "these two", or two separately identified titles or nouns. Two bare nouns, or a class such as "the Tablets", go under a weaker label.

**Spelling.** Arabic and Persian yāʾ and kāf, hamza seats, tāʾ marbūṭa and vowel marks are folded for searching. Cards keep the written forms. Joined forms such as یکجلد, دریکجلد, ایندو, هردو and جمعشود are divided, as are words with a zero-width non-joiner. All pieces keep the original word number.

## Labels

| Label | Meaning |
|---|---|
| `joint_specified` | Object, directive verb and specified writings. **The main candidates.** Prohibitions are included and marked `negated`. |
| `joint_unlisted` | The same, but the writings are only loosely identified |
| `object_only` | Object and directive verb. The writings may be in a pronoun or an earlier paragraph. |
| `one_texts` | Two or more writings said to be, or count as, one. No object needed. |
| `report` | A statement that this was done, not a recommendation |
| `place_only` | "In one place", with no material object |
| `many_volumes` | The reverse case: text spread over several volumes |
| `petition` | Addressed to God |
| `friend:…` | A likely figurative or technical use |
| `no_action` | An object with no relevant verb nearby |

## False friends

| Looks like | Usually is |
|---|---|
| جلد | Skin, or جلدة, a lash |
| ورقة واحدة | A leaf of a tree |
| لوح القلب, دفتر عالم | The tablet of the heart, the book of the world |
| یک جلد کتاب | One copy of a book, where جلد is a counting word |
| در جلد اول | A citation of volume one |
| اللهم اجعل … في كتاب | A prayer |
| كل واحد, یکی از | Each one, one of |
| واحد beside an ordinal or باب | Possibly the Báb's Váḥid, a unit of nineteen. Marked `vahid_unit?`, not removed. |

I left out سفر, بیاض, جنگ, سفینه and جوف. They can mean a book, notebook, anthology or enclosure, but are usually something else. Real instructions that use them will be missed.

## Checks

- **Invented sentences.** Twenty-seven run every time. Any failure sets the status to `self_check_failed`.
- **Known passage.** BH00383 ¶6 must receive both `joint_specified` and `one_texts`. I designed the rules knowing this sentence, so passing shows only that the script works on its own example. Its family is left out of the counts and cards. Copies of the passage elsewhere are marked and left off the cards.
- **Copies.** Hits sharing six consecutive words count as one passage, unless that run occurs in more than four families. Quote `passages`, not `hits`.
- **BB00373** and its family are skipped, following units.md.
- **‘Abdu’l-Bahá** is counted separately and never put on a card.

## Reading the cards

There are at most 50. Each label group has a fixed quota: 22 main candidates, 8 loosely identified, 8 on "one", 4 with an object only, 6 comparisons and 2 with no verb. Unused places are offered to the groups in that same order. Within a group a salted hash chooses the passages, and a second one shuffles them. No score or judgement of quality is involved. The cards do not show source, author, label or the word that triggered the hit.

Two readers should work separately and fill in `cards.tsv` before opening anything else.

**`level`**

- **0** No direction about writings
- **1** A direction, but no shared physical object
- **2** A shared object, but the writings are not individually identified
- **3** Two or more identified writings to go in one physical object
- **R** The same as 3, but reported as done and not recommended
- **N** The same as 3, but forbidden

**`one_in_what`** Use the passage's own words: part or copy, subject, addressee, standing, object, other, or **not stated**. "Not stated" is a useful answer. Leave it blank if nothing is called one.

Only level 3 answers the first question. For each, read the whole paragraph, identify the speaker and check a second witness. Many letters are in a secretary's voice.

**The cards are a sample, not the census.** If `summary.json` shows more main candidates than were drawn, read the rest in `private/all.tsv` after the blind stage, and report them as read unblinded.

## Reading the status

| Status | Meaning |
|---|---|
| `self_check_failed` | Correct the script before using any output |
| `not_calibrated` | The known passage was missed, so an empty result means little |
| `candidates_need_reading` | There are passages to read. This is not a finding. |
| `no_candidate_under_these_rules` | Nothing of this form was found. That does not prove there is none. |

## Limits

- Nearness is not grammar. A verb may govern something other than the object beside it.
- Writings named in an earlier paragraph are not seen. `object_only` is where such cases should appear.
- Titles are not looked up in a list. A work named without لوح, سوره, کتاب or a similar word is usually missed.
- "One" is recognized only as یکی or یک with a linking verb, as واحد, or in phrases such as در حکم یک. "The same as" and "no different from" are not searched.
- `respect` in the key lists nearby words such as مضمون or حکم. It is a pointer, not an interpretation.
- The word lists come from general grammar and these notes. Changes made after seeing results belong in a second version, reported separately.
- `records.tsv` and `forms-index.tsv` are not used. Running time and memory use are unmeasured.

## Running it

`python3 -B leaf.py RAW OUT`

Use a new `OUT` each time. The script stops if `cards.tsv` is already there, so that ratings are not overwritten.

| Order | File | Contents |
|---:|---|---|
| 1 | `summary.json` | Status, checks and counts. No source wording. |
| 2 | `cards.tsv` | Shuffled contexts with blank rating columns |
| 3 | `private/KEY.tsv` | Source, label and word positions for each card. Open after rating. |
| 4 | `private/anchor.tsv` | BH00383 ¶¶5–7 in full |
| 5 | `coordinates.tsv` | Every hit by record, paragraph and word, without wording. It reveals labels, so keep it from readers until they finish. |
| 6 | `private/all.tsv` | Every hit with its context |
