# Does either author tell a reader to use two identified pieces of text together?

Written before any run of [`units.py`](units.py). Only the notes in this folder were read. The corpus was not available, so **there are no findings here**, only a question, fixed rules and a way to check them.

## Short answer

**The earlier survey can be extended to this question.** Whether such an instruction exists beyond the known notice is open until the script is run and its contexts are read.

The target is a direction to a reader that identifies two pieces of text and says how they go together: first one then the other, each on its own day, or one joined to the other. The most useful case picks the two pieces in **different ways**, such as a range ("from his saying … to his saying") and an ordinal ("the third verse").

## Is this duplicative?

Partly for the Báb, and not for Bahá'u'lláh. I judged it different enough to continue.

| Earlier work | What it covers | What is new here |
|---|---|---|
| [`study.py`](study.py), [survey](survey.md) | The Báb only. One verb near one text noun, with a place or a linking word. | Bahá'u'lláh; two pieces in one direction; ranges; joining and transferring; negatives; assignment to days |
| [Seam study](seam.md) | Whole short works found inside longer ones | Nothing shared except the known notice |
| [Map](map.md), series 104 and 261 | Taking or placing letters | Letters are set aside under their own label |
| [Map](map.md), series 32 and 33 | A copying direction that refers to an earlier one; two texts that put the Throne Verse before the names | These may reappear. Treat them as known. |

Some of the Báb's passages will already be in the earlier `coordinates.tsv`. Compare by record and paragraph before calling any of them new.

## What the known notice shows

**Evidence, from the notes.** BB00461 ¶8 asks for a first and a second verse, with Thursday and Tuesday in the wording ([plan](plan.md)). BB00674 has nearly the same text, 31 of 34 words in order ([seam](seam.md)). That is one passage under two numbers, so it counts once. In one manuscript two rows of half-lines stand directly above it.

**Not shown.** Who wrote the instruction, who chose the lines, or that it is a general rule for reading. The plan leaves all three open.

**Analogy only.** A direction to write two lines on two days resembles a direction to combine two sources. The resemblance is why I looked. It is not evidence that other passages work this way.

## How a piece is identified

| Selector | Arabic | Persian |
|---|---|---|
| `range` | من قوله … الى قوله; من اول … الى آخر | از … تا … with a beginning, an end, an ordinal or a quotation |
| `ordinal` | الآية الثالثة; "the second" with its noun left out | آیه سوم; اولین آیه |
| `edge` | اول السورة, آخر السورة | اول سوره, آخر سوره |
| `named` | سورة with its name, آية الكرسي, فاتحة الكتاب | the same |
| `dual` | الآيتين | دو آیه |
| `other` | آية أخرى | آیه دیگر |
| `quoted`, `deictic` | قوله; هذه الآية | این آیه |

Verbs cover reading, writing, joining, transferring, taking, looking, beginning and ending. Arabic imperatives, forms with ل, prohibitions, and imperfects after an obligation or condition are generated with their endings and object pronouns. Persian includes simple verbs, compounds such as تلاوت نمایند, forms after باید, and negatives in ن and م. Detached و and می are rejoined, so spacing does not matter there.

**Distances.** The verb may stand up to 12 words from the pieces, and the pieces up to 25 words apart. A range may run 45 words between quotations and 15 otherwise.

## Labels

| Label | Meaning |
|---|---|
| `ordered_pair` | Two pieces and a direction, with order shown by "then" or "after", by rising ordinals, by separate days or prayer cycles, or by a verb of beginning or ending |
| `joined_pair` | Two pieces with a verb of joining or transferring |
| `listed_pair` | Two pieces, or a dual, with no order stated |
| `range_direction` | A direction to use one range |
| `single_join` | A verb of joining near one text noun |
| `negated` | "Do not …". The flag `except` marks "do not … except", which can be a positive rule. |
| `petition`, `first_person`, `statement`, `range_citation`, `letters` | False friends, listed in small numbers as comparisons |

## False friends

| Looks like | Usually is | Handling |
|---|---|---|
| الآخرة والأولى, "last and first" | The next world and this one | An ordinal needs a text noun nearby, and the pair is excluded |
| البيت الأول, "first line" | The House, or a household | Needs an ordinal or a word for poetry; أهل البيت and the like are dropped. **"The first House" still passes.** |
| أيتها | "O thou", not "its verse" | Removed |
| اكتب لي, اللهم اجعل | A prayer to God | `petition` |
| اقروا without a hamza | "They affirmed" | Dropped and counted |
| أكتب | "I write" | `first_person` |
| من; الي | "who"; "to me" | Dropped where the vowel signs show it |
| الحق, صل, ابدا | "The Truth", "bless", "ever" | Not searched as "attach", "join" or "begin" |
| از اول شب تا آخر شب | A stretch of time | Counted only |
| الآية الثالثة من سورة يس | One place inside another | One piece, not two |
| سورة يس … هذه السورة | A reference back | One piece |
| من قوله … الى قوله with no verb | An ordinary citation | `range_citation` |

## Checks

- **Invented sentences.** Twenty-three sentences, written for this purpose, test the labels on every run. I traced them by hand only.
- **Known notice.** At least one of BB00461 ¶8 and BB00674 ¶1 must receive a pair label. I have not seen their full wording, so this can fail. The families of BB00461, BB00674 and BB00675, and any hit grouped with them, stay out of the main counts.
- **Copies.** Hits sharing six consecutive words count as one passage, unless that run occurs in more than four families. Quote `passages`, not `hits`. A passage in both authors may be a quotation and is not two witnesses.
- **BB00373.** The record and its family are skipped before their words are examined. Parallels elsewhere are not detected.

## Reading the contexts

Read `private/contexts.tsv` before opening `private/key.tsv`. It has at most 276 numbered contexts, mixing candidates with false friends. Author, record and label are withheld. Words inside a quoted range are replaced by their number, for example ⟦12⟧, since the instruction is the object of study and not the quotation. Words after the closing الى قوله stay visible, because the end of that quotation cannot be found automatically.

Two readers should mark each context separately:

- **0** No direction to a reader
- **1** One piece, or no piece clearly identified
- **2** Two pieces, but no statement of how they go together
- **3** Two pieces from one source, with an order or a join stated
- **4** Two pieces from two identified sources, with an order or a join stated

Then mark whether the two pieces are picked out in different ways. **Only levels 3 and 4 with different selectors answer the question.** For these, read the whole paragraph and a second witness, and record who is speaking. Two suras assigned to two cycles of prayer may reach level 4 and still be ordinary devotional practice.

| Outcome in `results.json` | Meaning |
|---|---|
| `self_check_failed` | Correct the script before using anything else |
| `not_calibrated` | The known notice was missed, so an empty result means little |
| `candidates_need_reading` | There are passages to read. This is not a finding. |
| `no_candidate_under_these_rules` | Nothing of this form was found. That is not proof that none exists. |

If no passage reaches level 3 with different selectors in either author, say: "This census found no explicit instruction to combine pieces chosen in different ways." An instruction found in one author does not carry over to the other.

## Limits

- Nearness is not grammar. A verb within 12 words may govern something else. `listed_pair` will be the noisiest pair label.
- Directions split across paragraphs, numbers written as figures, and suras named without سورة are missed. So are two texts written out after a repeated "this verse".
- ل with a verb can mean "let him" or "so that he may". Both count as directions; the `moods` column shows `lam`.
- After a detached قوله the end of a quotation is unknown, so a verb inside it may be taken for a direction.
- Two pieces set side by side with no "and" can be mistaken for one inside the other.
- Modern headings and editorial words are not removed. Mark them 0.
- Counts are not rates and support no statistical test. The word lists come from general grammar and these notes. Changes made after seeing results belong in a second version, reported separately.
- `format.csv` was not in the folder, so the layout follows the written description. `records.tsv` and `forms-index.tsv` are not used.

## Running it

`python3 -B units.py RAW OUT`

The script has not been executed, and its running time and memory use are unmeasured. Read the output in this order:

1. `OUT/results.json`: `summary`, `self_check`, `calibration`, then `survey`. Counts only.
2. `OUT/private/contexts.tsv`, then `OUT/private/key.tsv`.
3. `OUT/coordinates.tsv`: every labelled passage by record, paragraph and word, with no source wording. This file can be shared, but readers should not see it before they finish.
