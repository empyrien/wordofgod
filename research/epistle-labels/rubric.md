# Is ṣaḥífa the authors' name for a particular form of writing?

Written before any run of [`locate.py`](locate.py). Only `READING.md`, `map.md`, `plan.md` and `units.md` were read. The corpus was not available, so **there are no findings here**, only a question, fixed rules and a way to check them.

## Short answer

**Nothing in this folder shows it yet.** The one example supplied, BH00383 ¶6, says that two ṣaḥífas are one and should be gathered in one volume. That relates two documents. It does not say what makes a text a ṣaḥífa, or how a ṣaḥífa differs from a Tablet or a book.

Two different results could support the idea, and they should be reported separately:

1. **The author says so.** A passage states how ṣaḥífas are composed, or sets them apart from another kind of text.
2. **The usage shows it.** With the noun hidden, readers can still tell ṣaḥífa from other nouns.

## Evidence, analogy and recollection

| Statement | Status |
|---|---|
| BH00383 ¶6: «این دو صحیفه یکی است باید در یکجلد جمع شود» | Evidence, quoted in [`plan.md`](../one-volume/plan.md). Already known, so it is used only to test the script. |
| A ṣaḥífa differs from a Tablet as a letter differs from a chapter | Analogy. English "epistle" is a translation, not a definition. |
| A list of the Báb's works sorts them into books and ṣaḥífas | My recollection of general scholarship. It is not in this folder and I have not checked it. It suggested the label `counted_classes`, so finding that passage would be **recovery, not discovery**. |

## What the script counts

Ten nouns get identical rules: ṣaḥífa, risála, súra, khuṭba, waraqa (leaf), kitáb, lawḥ, tawqíʿ, muṣḥaf and Persian náma.

| Label | Requirement |
|---|---|
| **`counted_classes`** | Two different nouns, each with a number, within 12 words ("four of these and ten of those") |
| **`defined_against`** | One particular document, a relation word, and a second document |
| **`titled_against`** | The same, where the document is identified only by a title such as "the …iyya ṣaḥífa" |
| `paired` | A numbered, dual or "other" document with no relation word |
| `composed` | A particular document near a word for writing, naming or a number of chapters |
| `pointed`, `titled`, `plain`, `plural_general` | Census only |
| `scripture`, `fixed_phrase`, `vocative` | Set aside as false friends |

The first three are the core labels. Together with `paired` and `composed` they supply the reading contexts.

- **A particular document** has "this" or "that", a number, an ordinal, "other", or a verb of writing directly before it. "We sent down the Book" does not qualify, because the verb is also used of scripture.
- **Relation words** cover sameness, difference, likeness, commentary or translation, naming, one volume, before or after, and "not this but that". They must be within 6 words of the noun, or lie between the two nouns.

## Divine books and other false friends

| Looks like | Usually is | Handling |
|---|---|---|
| الصحف الأولى, صحف إبراهيم | Earlier scriptures | `scripture` |
| كتاب الله, or a noun beside Torah, Gospel, Psalms or Qur'an | A divine book | `scripture`; a noun with "this" is kept unless "of God" or similar follows |
| كتاب أحكمت آياته ثم فصلت | A Qur'anic formula, not a chapter plan | `scripture` |
| أهل الكتاب, أم الكتاب, اللوح المحفوظ | Fixed expressions | `fixed_phrase` |
| أيتها الورقة | A person addressed as "leaf" | `vocative` |
| كتب, سور, خطب without vowels | "Wrote", "wall", "matter" | Dropped unless a number precedes; الكتب is kept. Drops are counted. |
| كتابة | "Writing", not "his book" | Dropped |
| أين كتاب | "Where is a book", not Persian "this book" | Not read as "this" |
| الرسالة | Often "prophethood" | Still in the census; readers must mark it |
| "The crimson ṣaḥífa" | May be a title or an image | Not filtered; readers must decide |

## Reading the contexts

Read `private/contexts.tsv` before opening `private/key.tsv` or `coordinates.tsv`. Author, record and label are withheld. Document nouns appear as letters: ⟦A*⟧ is the noun in question, ⟦B⟧ is a different noun, `:2` marks a dual and `:+` a plural.

Two readers work separately. For each item, record:

1. **Level**, from the table below.
2. **Relation**, as one literal sentence: "A is … B".
3. **Speaker**: the author, a quoted source, a correspondent, a heading, or unclear.
4. **Guess**: is A ṣaḥífa, yes or no? Always answer.
5. **Recognised?** Say so if you know the passage or a title gives it away.

| Level | Meaning |
|---:|---|
| 0 | Not a document the author is identifying |
| 1 | A particular document, with nothing said about its making or its relation to another |
| 2 | How one document is composed, divided or named, with no second text |
| 3 | A stated relation between identified documents that would hold whatever they were called |
| 4 | A statement about the **kind**: ṣaḥífas counted as a class beside another class, contrasted with another noun, or given a rule of composition as ṣaḥífas |

**Only level 4 is a definition.** On the quoted wording, BH00383 is level 3. A chapter count for one ṣaḥífa is level 2, even if exact.

For each level 3 or 4 item, both readers then read the whole paragraph and a second witness. Record who is speaking and whether the noun itself varies between copies.

## Three comparisons

**1. Hidden noun.** Each ṣaḥífa context is matched, where possible, with one for another noun, using the same language and the closest label. Arabic agreement gives away gender (هذه or هذا), so **Arabic items are matched only with other feminine nouns**: risála, súra, khuṭba and waraqa. The Arabic test therefore says nothing about lawḥ or kitáb. Persian items can be matched with any noun.

`results.json` gives the score that fair guessing reaches at most 5% of the time. If an item is recognised, drop both members of its pair and recalculate with `pass_mark(n)`. Leave out items whose `match` is 0.

**2. Shared self-names.** `self_names.tsv` lists the texts that say "this ṣaḥífa" and the other nouns they use with "this". Overlap is a reason to look for interchangeable names. It is not proof, since "this Book" may mean a different book, and long texts have more room for both.

**3. One draw per text.** In each family with both nouns, one singular use of each is drawn by a fixed hash. The table counts which one refers to a particular document. **Ṣaḥífa against risála is the primary comparison**, for each author separately. The other eight are descriptive, and their p-values are not adjusted.

## What each outcome would mean

| Result | Conclusion |
|---|---|
| Both readers give level 4, in the author's voice | That author distinguishes the noun, in the respect stated there |
| No level 4, but both readers pass the hidden-noun test in both packets | Usage differs. No definition was found. |
| Levels 2 and 3 only, and the test is not passed | Ṣaḥífas are numbered, paired or composed, but the noun is not shown to name a form |
| A text plainly calls itself both ṣaḥífa and another noun | Evidence against an exclusive name, at least for that text |
| Mixed, or few items | Open |

Judge the Báb and Bahá'u'lláh separately. A definition by one is not evidence for the other's usage.

## Checks

- **Invented sentences.** Twenty short sentences test the labels on every run. I traced them by hand only.
- **Known notice.** BH00383 ¶6 must receive a core label. The relation words include some found in that notice, so passing shows only that the script works. Its family and passages matching it stay out of the comparisons.
- **Second copy of the corpus.** The ṣaḥífa count and record lengths are compared with `records.tsv` and `forms-index.tsv`. Small differences may come from spelling rules. Large ones need explaining first.
- **Copies.** Contexts on the same noun that share six consecutive words count as one passage, unless that run occurs in more than four families. Quote `passages`, not `hits`.
- **Reserved texts.** Passages found only in split 4 go to `private/reserved_contexts.tsv`. Read them after the first packet is settled and the rules are fixed.
- **BB00373.** [`units.md`](../ordered-pieces/units.md) sets this record and its family aside unread, without giving a reason. I kept that. To include it, empty `HELD` in the script.

## Limits

- Nearness is not grammar. A relation word may belong to another phrase, and the labels only choose what to read.
- A definition without "this", a number or a title is missed. So is one split across paragraphs, or one that uses a pronoun for ṣaḥífa.
- "This Book" in the census may refer to the Qur'an, the Bayán or another work.
- ورق without its ending, دعاء, زيارة, مناجات and تفسير are not counted as document nouns.
- Modern headings are not removed. Paragraphs of eight words or fewer are flagged.
- Titles may stay visible in the masked text, which is why recognition is recorded.
- ‘Abdu'l-Bahá appears in the census for comparison but not in the packets.
- `format.csv` was not in the folder, so the layout follows the written description.
- Changes made after seeing results belong in a second version, reported separately.

## Running it

`python3 -B locate.py RAW OUT`

The script has not been executed, and its running time and memory use are unmeasured. Read the output in this order:

1. `results.json`: `outcome`, `self_check`, `calibration`, then `cross_check`. No source wording.
2. `private/contexts.tsv`, then `private/key.tsv`, which has exact coordinates and the original text.
3. `census.tsv` and `passages.tsv`: every noun by author, with the same columns. `sahifa_forms.tsv` lists the spellings found.
4. `coordinates.tsv`: every ṣaḥífa by record, paragraph and word, plus the labelled contexts of the other nouns.
5. `self_names.tsv` and `private/titles.tsv`.

| `outcome` | Meaning |
|---|---|
| `self_check_failed` | Correct the script before using anything else |
| `not_calibrated` | The known notice was missed, so an empty result means little |
| `candidates_need_reading` | There are core contexts to read. This is not a finding. |
| `only_numbered_or_composed_contexts` | Only `paired` or `composed` contexts were found |
| `no_candidate_under_these_rules` | Nothing of this form was found. That is not proof that none exists. |

If no passage reaches level 4, say: "This census found no statement by the author that defines ṣaḥífa as a form of writing."
