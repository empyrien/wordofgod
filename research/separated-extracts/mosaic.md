# Short works made of separated extracts

Status: the rules and script are written, but nothing has been run or timed. RAW was not in the folder, so the input layout follows the written description. There are no corpus findings here.

## Question

Is any other short work of the Báb (BB) or Bahá'u'lláh (BH) mostly made of two or more extracts that stand apart in one longer work, in the same order or another?

## What prompted it

**Evidence, as reported in `plan.md`.** BB00675 is printed as two verses. The second half of each was found on different pages (3 and 7) of a modern text of the *Jaljalūtiyya*. I have not checked those pages.

**Analogy only.** Two verses taken from a poem suggest looking for prose works built the same way. They are not evidence that any exist. As far as the notes show, the poem is not in the corpus, so this example cannot serve as a positive control. BB00461, BB00674 and BB00675 are listed if they appear, but never counted.

## Rules fixed in advance

The values are judgements, not estimates from the corpus. I had seen `seams.csv`, which lists single shared passages, before choosing them.

| Rule | Value |
|---|---|
| Short work | A BB or BH record of 16–300 written words |
| Host | A BB or BH record from a different family, at least 1.5 times as long |
| Word match | The supplied normalized words must be identical; unknown words match nothing |
| Seed | 5 consecutive matching words, one more than the basmala |
| Extract | At least 8 exact words, with at least 3 rare seeds that no earlier extract used |
| Rare | Found in at most 3 families besides the short work's own, counted over every panel; at least half the shared seeds must be rare |
| Separate | The host passes over at least 20 more words than the short work does |
| Mostly | The extracts hold at least 60% of the short work |
| Needed | They hold at least 20% more of it than the best single passage does |

Small differences inside an extract do not split it, because the next exact run is close by in both works. A reworded middle does not count as a gap either. Only extra host words do.

## Classes

Each short work and host pair gets one class.

| Class | Meaning |
|---|---|
| `MOSAIC` | Meets every rule, with at least two separate places in the host that occur once each |
| `REPEATED` | Meets the rules, but too few extracts have a single location |
| `ELSEWHERE` | A longer record holds nearly as much of the text (within 10%) as one passage |
| `SINGLE` | One continuous passage is enough |
| `ABRIDGED` | One neighbourhood is enough, but short skips add up to 20 words or more |
| `WEAK` | Enough shared words, but rarity, separation or gain fails |

Two extracts that touch in the host but are exchanged in the short work count as one neighbourhood, so they are `SINGLE`.

## Alternative explanations measured

| Alternative | Check | Column in `links.csv` |
|---|---|---|
| One passage explains it | Best single passage in this host and in every other longer record | `single_pct`, `elsewhere_single_pct` |
| Another work serves as well | Other hosts that also qualify | `rival_mosaic_families` |
| The extracts travel together | Families that hold rare wording from every extract | `families_with_all_extracts` |
| The words fit in several ways | Equally good choices of exact runs | `equal_choices` |
| A refrain or invocation | Seeds in more than 12 families, or more than 20 times in one record, locate nothing; a repeated extract is not counted twice | `sites_placed_once` |
| The reversal is accidental | `REVERSED` only if no recorded placement gives the same order; `EITHER` if both do | `order` |

## Controls

All of these pass through the same steps as the real works.

- **Re-paired halves.** The first half of one work is joined to the second half of another of similar length, panel and language. Openings and closings stay in place, so this shows how often familiar formulas alone produce a match.
- **Exchanged halves.** Each real work is tested with its two halves reversed. A `SINGLE` work should stay `SINGLE`. If it becomes `MOSAIC`, the middle was probably reworded, and reversed cases among the real works need extra care.
- **Planted items that should pass.** Two extracts in order, two reversed, three in order, three rotated, and two with one word changed in each.
- **Planted items that should fail.** One continuous passage, the same passage with its halves exchanged, two extracts ten words apart, and extracts from two unrelated hosts.
- **Known single passages.** The 16 specific pairs in `seams.csv` should not become mosaics. They also show what exact matching loses to real spelling differences. They were chosen for being at least 80% alike, so they flatter the method.

## How to read the result

Check these first, in `summary.csv`:

1. `records_unusable` and `written_words_with_other_number` are zero or close to it. If not, the coordinates cannot be trusted.
2. Each planted kind that should pass is correct at least 90% of the time. Each kind that should fail has at most one error.
3. At least 12 of the 16 known passages are `SINGLE` or `ABRIDGED`, and none is `MOSAIC`.

If any of these fails, look for the cause before using the result. A miss on the third may mean only that exact words are too strict.

Linked families count once, however many records they contain. The script compares the number of groups among real works with the number among re-paired halves.

| `MOSAIC` family groups | Reading |
|---|---|
| None | No other example under these rules. This does not show that none exists |
| 1 to 6 | Cases to read. Even with no re-paired matches, the probability cannot fall below 0.01 |
| 7 or more, probability below 0.01, and most survive reading | The practice is wider than one example |

`SAME` and `REVERSED` are counted by group, for real works and re-paired halves. Reversal is of interest only if it is more common among the real works.

**Then read each case at its coordinates**, asking:

- Does the longer work quote the short one piece by piece? A commentary gives exactly this pattern: many extracts, same order, high coverage. The script cannot tell it from excerpting, so look for citation words before each extract.
- Could both works draw on a third source, such as the Qur'an, a tradition or a poem? None of these is in the corpus.
- Are the extracts whole sentences or verses, or fragments of formulas?

A match shows shared wording in a certain arrangement. It does not show who arranged it, which text came first, or whether the arrangement was deliberate, and it says nothing new about authorship.

## Outputs

All are in `OUT/public`. They hold catalogue numbers, coordinates and counts, with no source words. Paragraphs and words count from 1, as in `forms.tsv`.

| File | Content |
|---|---|
| `summary.csv` | Rules, input checks and hashes, controls, results, and sensitivity at 50–90% coverage and at 20, 50 and 200 words apart |
| `links.csv` | One row per classed pair, with the alternatives above |
| `extracts.csv` | Coordinates of each extract in both works, for `MOSAIC`, `REPEATED` and `ELSEWHERE` |
| `controls.csv` | Every planted item, and any re-paired or exchanged item that passed |
| `known.csv` | The 16 known passages |
| `mixed.csv` | Short works covered only by combining several host families |

`mixed.csv` answers a looser question and has no control. Use it only as a reading list.

## Limits

- Exact matching misses extracts whose words differ every few words, including differences in spelling or in detached particles. Counts are therefore more likely to be too low than too high.
- Passages found in more than 4 families in all are not rare, so extracts from very popular texts are missed.
- Extracts under 8 words, such as half-lines, cannot count. BB00675 itself might fail for this reason even if the poem were present.
- A work made from every other sentence may be classed `ABRIDGED` when each skip is under 20 words.
- Neighbouring extracts can overlap by a few words where the same words fit both.
- Re-paired halves test chance and formula, not editorial habits or shared sources.
- Family numbers are taken as given. An unrecognized copy in another family can look like a source.
- A short record whose `s_pin` differs from its `s_family` belongs to a larger family and may be a section, not a separate work. Records in its own family are never compared with it, so check them by hand.

## If exact words find too little

Fold spelling and join detached particles, as `check.py` does, and run that as a separate test with the same controls. Report both results. Do not change the values above after seeing the first.

## Running

`python3 -B mosaic.py RAW OUT`

It uses the Python 3.9 standard library only and does not need any other file from this folder.
