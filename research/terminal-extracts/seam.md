# Short works that also close longer works

Status: the rules and script are written, but nothing has been run. There are no corpus findings here. The only text consulted is `public.txt`, which holds BB00461, BB00674 and BB00675; `format.csv` was not in the folder, so the input layout follows the written description.

## Question

A held-out reading test assumes that its text is not also present elsewhere under another catalogue number. How often does a whole short work of the Báb (BB) or Bahá'u'lláh (BH) also stand at the end of a longer work from a different family?

## What the example shows

BB00674 is one paragraph. After normalization it has 34 tokens. The end of BB00461, paragraph 8, words 33 to 70, has 35.

| | BB00674 | BB00461 |
|---|---|---|
| Matched in order | 31 of 34 (0.91) | 31 of 35 (0.89) |
| Different words | حريرات, علّيات, يعطى | حریر, عینات, یؤتی |
| Extra word | | فی, before یوم الثلثآء |

The shared text begins inside a paragraph and runs to the last word of BB00461. So paragraph breaks alone would miss it, and an exact match would fail.

**Evidence:** two catalogue numbers share one passage, and the passage is the whole of one and the close of the other.

**Not shown:** which came first. The passage may have been appended to BB00461, extracted from it, or copied into both from elsewhere.

**Analogy only:** closing matter that travels separately is familiar in other manuscript traditions. That suggests where to look; it is not evidence about these works and is not used in any count.

## Rules fixed in advance

I had seen the example before choosing these values. The families of all three records in `public.txt` are therefore left out of the test and reported separately. The other values are judgements, not estimates from the corpus.

| Rule | Value |
|---|---|
| Short work | A whole BB or BH record of 20–250 tokens |
| Host | A BB or BH record from a different family |
| Host text outside the match | At least 20 tokens, and at least half the length of the short work |
| Match | At least 0.80 of the short work, and at least 0.80 of the host passage |
| Specificity | At least 6 shared four-word runs, each found in at most 4 families; these must be at least half of all shared runs |
| Terminal | At most 4 host tokens after the match |
| Initial | At most 4 host tokens before the match |

Four tokens is the length of the basmala. Rarity is counted over every panel, including 'Abdu'l-Bahá (AB), but AB works are neither short works nor hosts here.

**Normalization.** Compatibility forms are expanded. Vowel signs, hamza, madda, tatweel, joiners and punctuation are removed. Variant yeh, kaf and heh are merged, and ة is read as ه. A detached و, می or نمی is joined to the next word, so `و اجعله` equals `واجعله`. I took "infix" to mean these marks and detached particles. Detached به is left alone because it is also a complete Arabic word.

**Classes.** Each link gets one class, in this order:

1. `COMMON`: fails specificity, so probably a greeting, formula or widely repeated passage.
2. `WHOLE`: too little host text remains; the two records are near duplicates.
3. `CITED`: a citation word such as قوله, نازل or میفرماید stands in the 6 tokens before the match, or انتهی in the 4 after it.
4. `TERMINAL`, `INITIAL` or `INTERIOR`: by position in the host.

Direction is always short work > host. It records containment, not date or dependence. BB>BB, BB>BH, BH>BB and BH>BH are counted separately.

## Why the test is not circular

Matches are sought anywhere in the host. Length, similarity, rarity and host size are all judged without using position. If a passage occurs twice, the earliest of equally good places is taken, which works against a terminal result.

**Primary test.** Linked families are grouped, and each group has one vote: its longest match. If the passage could have ended at any paragraph end in the host that leaves room for it, the chance of a terminal position is the share of those ends that are terminal. These chances are combined exactly into a one-sided probability. Hosts with no alternative ending are left out.

**Mirror.** Terminal votes are compared with initial votes. Citation words can remove terminal matches more easily than initial ones, so this also leans against the hypothesis.

**Controls.** For each short work, the script takes the last words and the middle words of an unrelated longer work in the same panel, at the same length. Both go through identical steps.

- If control closings are terminal about as often as real short works, shared closing formulas are a sufficient explanation.
- `LONGER` marks a control that is part of a larger shared passage.
- A control closing classed `WHOLE` may be a genuine seam seen from the host's side.

I would call the pattern wider than the example only if all three hold:

1. The primary probability is below 0.01, with at least 5 terminal votes.
2. Short works are terminal more often than control closings.
3. Most of the sampled terminal contexts survive manual reading.

Otherwise the result is a list of cases to check, not a pattern.

## Outputs

| File | Content |
|---|---|
| `public/summary.csv` | Input checks, counts, tests, controls, sensitivity at 0.70, 0.80 and 0.90, and deduplication |
| `public/seams.csv` | One row per link: families, direction, class, paragraph and word coordinates |
| `public/groups.csv` | Families to keep together, with a suggested split |
| `private/contexts.txt` | Up to 28 quoted contexts, numbered, without class or pin |
| `private/key.csv` | Class, pins and coordinates for those numbers |

The public files contain no source wording. Coordinates count from 1 and refer to the written words in `forms.tsv`.

**Read first:** `exposed_example` in the summary should say `TERMINAL 31 8 33 8 70`. If it does not, look for the cause before using any other number. In particular, I cannot tell from here whether enough of its four-word runs are rare in the full corpus. Also check that `records_tsv_rows_agreeing_with_forms` equals the number of rows.

**Manual check.** Read `contexts.txt` without the key. For each item, record whether it is the same passage, a formula, a quotation, or undecided. Then open the key.

## Use for deduplication

- `short_families_not_independent` answers the main question: how many eligible short works share specific text with another family. Compare it with `short_families_eligible_not_exposed`.
- `short_families_with_partner_in_other_split` counts tests where the text may already have been seen in another split. These matter most.
- `independent_units_lost` is the reduction when each linked group counts once.

These figures are given for terminal links alone and for all specific links. Use the second set for deduplication: a shared passage is not independent, whatever its literary explanation. Keep each group in one split. If a host must stay in a different split, mask the listed coordinates. Do not delete either work on this evidence, and check large groups by hand, since links can chain.

## Limits

- Passages found in more than 4 families are treated as common, so a popular prayer that really was appended to many works will be missed. Candidates seeded only by runs found in more than 12 families are not listed at all.
- Works under 20 tokens or over 250 are not tested, nor are fragments that never survive alone.
- The corpus contains no Qur'an, hadith or older poetry for comparison. A short record may itself be a quotation. BB00675 may be one: from memory, not from these files, its lines resemble a known devotional poem, the Jaljalūtiyya. This needs checking.
- The citation words are a short list and will miss unmarked quotations.
- Quotations and prayers may favour closings for ordinary reasons. A low probability shows a preference for the end, not that anything was appended.
- Family IDs and paragraph breaks are taken as given.

## Running

`python3 -B check.py RAW OUT`

It uses the Python 3.9 standard library only. The file does not depend on its own name, so it can be run as `study.py`. It was written for the limits of 2 minutes and 1.2 GB, but neither has been measured; it prints CPU time and, where available, peak memory.
