# Does Bahá’u’lláh finish a sentence the Báb began, at a word each uses in only one work?

**Decision: propose one new experiment.** If it fails with working controls, retire this kind of join.

The question in its strongest untested form: *an earlier passage breaks off at a word. The same word occurs in one work by the later author. Read on from there. Is the result a connected new statement, and does it keep going?*

Nothing has been run. I could not execute code, and I have seen no corpus rows. How many such words exist is unknown.

## The rule

1. Take a normalized word found in **exactly one catalogue family by the Báb and exactly one by Bahá’u’lláh**, counting every copy. It must occur once in each family's main record.
2. Read the Báb's words up to and including it.
3. Continue with the words that follow it in Bahá’u’lláh.

No number, letter value or subject is used. The word itself is the address, and it has only one destination. The direction is fixed because only the later writer can complete the earlier one.

An invented example:

| | |
|---|---|
| Earlier text | سأل التاجر أخاه عن **مفتاح** الدار القديمة |
| Later text | وجدوا قرب البئر **مفتاح** الصندوق فحملوه إلى القاضي |
| Forward | سأل التاجر أخاه عن **مفتاح** الصندوق فحملوه إلى القاضي |
| Reverse | وجدوا قرب البئر **مفتاح** الدار القديمة |

Forward gives "the merchant asked his brother about the key of the chest, so they carried it to the judge". Reverse gives "they found near the well the key of the old house". **Both read well, and neither was intended.** A shared noun often makes a sentence by itself, so a readable join is not evidence. Only a difference between matched joins counts.

## Why this one

The nearest work I can see is listed below. I have only one line per series from [map.md](map.md), so a closer precedent may exist in studies that are not in this folder.

| Earlier work | Difference here |
|---|---|
| Word steps, such as the [9,257 paths](README.md) | Those give isolated words. Here both sides are intact phrases with one new join |
| Four-word chunks from unrelated works ([protocol.md](protocol.md)) | Those are joined in digest order. Here the word chooses the place |
| Equal-value titles linking Tablets (42) | The link was numerical |
| Words beside a quotation (263) | Shared quotations are excluded here |
| Refrains, inserted words, changed words (225, 282, 87) | Those need parallel texts |

## Comparisons

| Arm | Before the shared word | After it | What it controls |
|---|---|---|---|
| **Forward** | the Báb | Bahá’u’lláh | the claim |
| **Reverse** | Bahá’u’lláh | the Báb | same word, same two passages, same topic |
| **Ordinary** | the Báb | Bahá’u’lláh | same two works, joined at a word that occurs once in each but also in other works |
| **Intact** | one author | the same author | can the readers or the score recognize real prose? |

The ordinary word is the least widespread one available, so its rarity is as close as the two works allow. Topic, author and an easy noun can make forward readable. They should help reverse or ordinary about as much.

## Reading test: this decides

The script picks up to 24 shared words by digest, with no family used twice, and makes four 24-word cards for each. Fewer than 12 means the reading test cannot be done. Words 1–8 come before the join, **word 9 is the shared word**, and words 17–24 are held back.

Use the form, sorters and definition of agreement in [judgment.md](judgment.md), with these changes:

* **Readers:** two for each of the four decks, eight in all. No reader sees the same shared word twice.
* **Stage 1:** every reader is asked for the clause containing word 9. A pass needs the same statement from both readers, naming at least one word before 9 and one after it.
* **Stage 2:** show words 17–24 on every card. A pass needs the same link from a new word back to a word named in the stage 1 statement.
* A card passes only if it passes both stages.

| Result | Decision |
|---|---|
| Intact cards pass fewer than 18 of 24 | Cannot tell. With fewer cards, use `intact_passes_needed` in `result.json` |
| Intact is adequate, and forward does not beat **both** reverse and ordinary | Retire this kind of join. The reserve stays closed |
| Forward beats both | Open the reserve with new readers and only `ROLE` changed |

"Beats" means an exact two-sided sign test at 5%, paired by shared word. That takes at least six differing pairs, all in favor of forward. Both tests are required, so there is no choice of the better one. Report every card, including recognized quotations and awkward readings.

Families in splits 0–2 form the pilot and 3–4 the reserve. Pairs that cross between them are never used. The script counts the reserve but does not score or print it.

## Machine check: this does not decide

Readers can judge only a few joins. For up to 1,000, the script asks a narrower question: are the later words of a kind that tends to follow the earlier ones? Associations are learned from ‘Abdu’l-Bahá alone. The shared word is not scored.

* **Chance model:** each score is compared with eight other places in the same receiving work, which removes the work's general subject.
* **Two tests:** forward against reverse, and forward against ordinary.
* **Continuation:** repeat with words 9–16 on each side, none of which were in the first score. An effect that stops at word 8 may be local phrasing.
* **Dependence:** each family counts once. Signs are flipped by the Báb's families, then by Bahá’u’lláh's, and the larger *p* is reported. This is cautious but not exact.
* **Sensitivity:** the score must recognize real prose. It must also detect a planted effect in which every forward join behaves like its authors' own prose. Otherwise the answer is `cannot tell`. Plants at 25% and 50% show how rare an effect it could still detect.

This measures vocabulary, not meaning. If it disagrees with the readers, report both. It cannot open the reserve.

## What the pilot could not show

* **A miss is limited.** No passes in 24 still leaves an upper limit of about 14%. It counts against a rule that works often, not against a single deliberate case.
* **Uniqueness depends on spelling and edition.** An attached و or pronoun makes a separate form, and a dropped record could hold another occurrence. Check other copies before calling any lead unique.
* **Long works will supply more of the words.** `result.json` lists the largest families on both sides.
* **An allusion can look like a continuation.** Passages sharing three consecutive words, or a neighbor of the shared word, are removed. A loose paraphrase will survive and must be checked by a scholar.
* **New wording is not a new idea.** The three words at each join are checked against every record read. Whether the thought is new needs separate judgment.

**Evidence so far:** none for this rule. **Analogy:** commentators do explain a word from its use elsewhere. Nothing in this folder shows either author telling readers to join passages this way. Even a replicated result would leave intention and authority open.

## Running it

`python3 -B study.py RAW OUT`, with OUT new or empty. Settings are fixed at the top of the file, and artificial checks run first. `format.csv` was not in this folder, so the input layout follows the written description. Read `records_or_forms_dropped` before anything else. A large number there means the layout was misread or uniqueness is unreliable.

| File | Contents |
|---|---|
| `result.json` | Input digests, counts at each step, machine tests, size of the reading set |
| `items.csv` | One row per scored join, without source words |
| `key.csv` | Which card is which. **Keep from readers** |
| `private/cards.tsv` | Words 1–16 in the original script |
| `private/endings.tsv` | Words 17–24. Show only after stage 1 is locked |

If fewer than 12 families remain on either side, or a control fails, report that result. Do not loosen the spelling, length or rarity rules on this material.
