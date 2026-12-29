# Does the variable word of a litany read down the column?

**No answer yet.** The rule and [`source.py`](source.py) are written, but nothing has
been run. RAW and `format.csv` were not in this folder, so the input layout follows the
written description and the field names in `records.csv`. There are no findings about the
texts here, only a question, a frozen rule, placebos and a way to check them.

## Question

Many Tablets of the Báb and of Bahá'u'lláh are litanies: a long run of short paragraphs
that open with the *same* words — «يا من», «سبحانك», «قل», «أشهد», «ای» — and then differ.
The repeated opening is the refrain; the first word **after** it is the one the author had
to choose afresh each line. Call the ordered list of those chosen words the **spine** of the
litany.

Read straight down a column of margins and you normally get a list — six nouns because the
refrain asks for a noun, as [`READING.md`](../../READING.md) warns. The question here is narrower:

> In some litanies, does the spine read as a **connected secondary phrase** in the original
> Arabic or Persian — not a list, but words that actually go together?

Two claims, and the first can hold without the second:

1. **Attestation.** Consecutive spine words are, more often than reordering them would give,
   pairs the authors elsewhere wrote *adjacent*. That is a fact about collocation, measurable
   without reading.
2. **Reading.** A human who knows the register reads the spine as one connected stretch.

Claim 1 is what the script decides. Claim 2 is left to readers, from masked packets. Neither
would establish deliberate encoding, authorship of a hidden layer, or any authority. A spine
that merely rhymes, or merely lists, is the expected result and is itself worth recording.

## Evidence, analogy and provenance

| Statement | Status |
|---|---|
| Litanies with a fixed opening and a variable following word are a common form in both authors. | Attested convention. The rule keys on it but does not presuppose a hidden message. |
| «Take the word that varies inside each occurrence of a refrain.» | Analogy. [`READING.md`](../../READING.md) offers this as a reasonable thing to try and expects it to yield a noun list. That illustration **suggested this design**; no observed result did. |
| A connected phrase down the spine would be a deliberate second text. | Analogy only. Collocation is not intent. |
| This repeats an existing series. | No. [`map.md`](../landscape/map.md) has letter acrostics (110–113), rhyme-letter studies (130–132), number-step readings, and refrain-order studies (143, 225). None reads the **variable whole word** of each line as a running phrase, scored by **attested adjacency** against matched reorderings. Nearest neighbours in method are the «attested join» counts (12, 39, 43) and the isolated-word controls (263); this differs in the selection rule and in using the words' own corpus as the null. |

Because only `READING.md`'s illustration and the general form motivated the design — not any
text — no catalogue family is implicated in advance. Split 4 is nonetheless **reserved**: the
whole decision is frozen on splits 0–3 and then re-run, unchanged, on split 4 alone.

## The rule (selection)

Units are paragraphs, in the order the files give them. A record is a **litany candidate**
when all of:

- it has at least `MIN_PARAS = 6` paragraphs;
- a single opening token-sequence (the refrain) begins at least `COVERAGE = 0.70` of its
  paragraphs; the refrain is grown one token at a time, keeping the most common next token
  while its share of all paragraphs stays `≥ COVERAGE`, and must end with length `≥ 1`;
- at least `MIN_SPINE = 6` of the paragraphs continue past the refrain, so that a variable
  word exists.

A paragraph **qualifies** if it begins with the full refrain and has a word after it. The
**spine** is the token immediately after the refrain in each qualifying paragraph, in order.

Matching is on the **normalized** word identity (the `forms-index` id), so marks do not split
a refrain; the **written** form (from `forms.tsv`, hamzas and all) is what readers are shown.
Everything is decided per record and per author; the Báb, Bahá'u'lláh and (for description
only) 'Abdu'l-Bahá are never pooled.

## Scoring (attested adjacency — the only machine evidence)

A word is **content** if its frequency in the whole corpus is at most
`FREQ_CAP = 0.001` of all tokens; this sets aside «و», «من», «الله» and the like, which
collocate with everything. For a stream of words `s`, consider each consecutive pair whose
**both** members are content and differ. Such a pair is **attested** if the two normalized
words occur adjacent, in that order, within a single paragraph somewhere in the corpus **in
a family other than the one being scored** (so a text cannot attest its own spine, and
copies of it cannot either). Adjacency is never counted across a paragraph break, where two
words are not truly side by side.

The statistic `ATT(s)` is the count of attested content pairs. It rises only when distinct,
specific words that the authors actually placed side by side turn up side by side in the
spine. Rhyme works against it: the authors rarely write «رحيم غفور» adjacent, so a column of
rhyme-words should score low. A genuine phrase should score high.

## Placebos (giving other readings an equal chance)

All share the scoring above and the same qualifying paragraphs.

- **Order.** For each spine, `PERMS = 1000` seeded reorderings of its own words
  (`SEED = 20241224`). The null p-value is `(1 + #{perm : ATT ≥ observed}) / (PERMS + 1)`.
  This holds language, genre, rhyme and vocabulary exactly fixed and asks only whether the
  **delivered order** connects better than other orders of the same words.
- **Slot.** The same selection and the same order-null are computed for four competing
  within-line choices: the **first** word of the paragraph, the **last** word (the rhyme
  margin), the **middle** word, and — where a closing refrain exists — the word **before**
  it. The primary slot (after the opening refrain) is one of five; a reader who prefers the
  margin is thereby given the same opportunity.
- **Across texts.** Per-text results for the primary slot are compared with the first-word
  slot across all candidates, paired, so ordinary composition in the same corpus is the
  backdrop, not an outside genre.

## Sensitivity (does the metric notice a phrase at all?)

On every run the script plants, as pseudo-spines, genuine adjacent content runs taken from
the corpus and, against each, a seeded scramble of the same words. A real run should be
scored attested throughout and its scramble much lower. If planting does not separate the
two, the metric is too weak and the run stops at `self_check_failed`. These planted cases
use any-family attestation and are a mechanics check, reported apart from the texts.

## Second stretch

1. **Reserved split.** The decision rule is settled on splits 0–3, frozen, then applied
   unchanged to split 4. A reading that lives only in the development texts is not confirmed.
2. **Continuation within a text.** For each candidate the spine is cut in half; both halves
   are scored and placed in the packets separately, so a reader can see whether a reading that
   begins in the first half carries into the second without any change of rule.

## Decision rules (frozen before running)

On the development texts (splits 0–3), with `n` candidates tested for the primary slot and
`k` of them reaching order-null `p ≤ 0.05`:

| Outcome | Condition |
|---|---|
| `NO_DATA` | `n < 20`. The packets can still be read case by case. |
| `NOT_SHOWN` | `k` is not above `0.05·n` at a one-sided binomial `p ≤ 0.01`; **or** the primary slot's `k` is not the strict maximum among the five slots. |
| `NEEDS_READING` | both binomial and slot-maximum conditions hold. Still not a finding — it means there are spines whose order connects more than reordering, and whose packets must be read blind. |

`NEEDS_READING` is confirmed only if the same binomial condition passes on split 4 alone;
`summary.json` reports `holdout_confirms` separately. Even full confirmation yields «a reading
for review», never meaning, intent or authority (`map.md`, passim).

## Reading the output

Check `summary.json` first: `outcome`, then `self_check` (planting and the built-in synthetic
tests), then `aligned` (written and normalized streams line up; this must be near-total,
because packets use written forms), then the development and holdout statistics. It carries
numbers only — no wording.

Then, and only to read Claim 2:

- `packets/reading.tsv` — every spine and every placebo stream in **written** forms, order
  preserved, shuffled together, each under an opaque id (`S000000`), with no source, slot,
  author, half or score shown. Each candidate contributes one stream per available slot;
  the primary slot also contributes its two halves, so continuation can be read after
  unmasking. Two readers should each give a literal reading, mark the joins and unresolved
  words, and say whether they recognize a quotation, **before** opening the key.
- `key.tsv` — for each stream, keyed by its opaque id: the descriptive label, slot, half, pin,
  family, author, language, split, and for every selected word its paragraph, its word-offset,
  its normalized form and abjad. Coordinates let any claim be checked against a manuscript.
- `candidates.tsv` — one row per candidate: structure (paragraphs, refrain length, spine
  length) and, per slot, the eligible-pair count, attested-pair count and order-null p. Numbers
  only.
- `planted.tsv` — the mechanics check.

## Limits

- Nearness in the corpus is not grammar. An attested pair may come from an unrelated clause;
  attestation supports Claim 1, not Claim 2.
- The refrain rule finds openings only. A litany whose variable word sits in the middle, or
  whose refrain changes across copies, is missed or mis-sliced. Alternate slots partly cover
  this but are declared, counted placebos, not new searches.
- A short corpus of content pairs attests little; the `FREQ_CAP` both protects against
  function-word inflation and discards real but common collocations. Both counts are reported.
- The holdout is sealed only by the reader's restraint, because one run writes everything.
- No reading is produced by the script. `NEEDS_READING` names work to do, not a result.
- The script has not been executed; its running time and memory are unmeasured.

## Running it

`python3 -B source.py RAW OUT`

It stops without writing if OUT already holds results. Inputs are read only from RAW; nothing
outside it is touched.

| File | Contents |
|---|---|
| `summary.json` | outcome, checks, alignment, settings, input digests, development and holdout statistics |
| `candidates.tsv` | per-candidate structure and per-slot scores |
| `packets/reading.tsv` | masked written streams for blind reading |
| `key.tsv` | labels, coordinates, normalized forms and abjad for every stream |
| `planted.tsv` | the planted-phrase sensitivity check |
