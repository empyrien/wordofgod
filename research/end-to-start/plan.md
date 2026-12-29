# Does an ending-to-beginning letter chain hide a reading in short texts?

## The gap this addresses

Long cumulative jumps rarely fit short paragraphs. Here a word's ending determines which later word can follow it. The project has studied [word chains](../word-chains/README.md), [fixed initials](../letter-streams/README.md) and [jumps by value](../word-steps/README.md). These writings have been examined before. This is a fresh procedure on familiar material, not a claim of first discovery.

I propose one fixed rule that is deliberately **non-numerical** and **fine
grained**, so it can produce a word-level reading inside a text too short for any
whole-word step. It does not reuse the abjad axis, the modulus axis, the
one-text-feeds-another axis, or the fixed-slot acrostic axis.

## Source and motivation (evidence vs. analogy)

* **Evidence.** The most durable positive results in the register concern
  *word endings*: rhyme and final letters carry real structure (38, 130, 131,
  132, 136, 190), and the authors repeatedly foreground the *first letter* of a
  word or group (7, 139, 11). These are the two letter positions the corpus has
  shown to matter.
* **Analogy (not evidence).** From this I take, purely by analogy, a classical
  ornament in which the *end* of one unit seeds the *start* of the next
  (the family of radd al-ʿajuz / word-chaining). I ask whether a chain that
  hops from a word's final letter to a later word's initial letter picks out a
  connected clause. There is no prior claim that it does. The expected outcome
  is a null, and an informative null is the goal; I am not hunting for a phrase.

No phrase, subject, author pairing, or score shaped the rule. The rule was fixed
before any Arabic or Persian output was produced. (I cannot execute code here, so
I could not see outputs while designing it; candidate selection below is
text-blind by construction.)

## The frozen rule

Units are **whole written words** as tokenised in `forms.tsv`; the reading is a
subsequence of words, read left-to-right in source order, displayed in the
original script with all marks preserved.

Matching uses a fixed, documented **normalisation** of each token, applied
identically to candidates and every control:

1. Drop every combining mark (Unicode `combining() != 0`), the tatweel
   `U+0640`, and the zero-width joiners `U+200C`/`U+200D`.
2. Keep only letters (category `Lo`).
3. Fold orthographic variants to one base: `آأإٱٵ → ا`; `ى` and farsi `ی → ي`;
   farsi `ک → ك`; `ة`, `ۀ`, `ہ`, `ۂ → ه`. Persian `پ چ ژ گ` are kept distinct.

A word's **initial letter** is the first character of its normalised form; its
**final letter** is the last. A word whose normalised form is empty cannot be a
seed or a link and is passed over.

**Walk.** One chain per paragraph, always starting at **word 1** (this bounds the
search to a single trial per paragraph and fixes the denominator):

* Emit word 1. Set `target` = its final letter.
* Repeatedly: scan forward from **two or more words ahead** (index ≥ current + 2,
  so at least one word is skipped and the reading is never just consecutive
  prose) for the **nearest** word whose initial letter equals `target`. If found,
  emit it, set `target` to its final letter, and continue from it. If none
  remains, stop.

Boundaries: the walk stays **inside one paragraph**; it does not wrap, reset, or
cross a paragraph break. Ties cannot arise (the *nearest* qualifier is unique).
Indices strictly increase, so no word repeats.

### Worked example on unrelated material

Schematic Latin words, written as (initial … final):

```
 1 (a … r)   2 (k … e)   3 (r … m)   4 (z … o)   5 (m … t)   6 (b … s)   7 (t … n)
```

Seed word 1 ends in `r`. From index ≥ 3 the nearest initial `r` is word 3 (word 2
is skipped). Word 3 ends in `m`; from index ≥ 5 the nearest initial `m` is word 5.
Word 5 ends in `t`; the nearest initial `t` at index ≥ 7 is word 7. Chain =
words **1, 3, 5, 7**. The reading is those four words in order; the skipped words
are not read.

## Candidate selection (text-blind)

The script scans every paragraph, computes the single chain, and keeps, for each
catalogue **family**, only its longest chain (one record per family, so repeated
copies cannot be counted as independent trials). Families are then ranked by
chain length, longest first, ties broken by a digest of `pin+paragraph`. The top
families supply the candidates. Nothing about the Arabic or Persian text enters
this ranking — only the chain length, a structural integer.

* Panels **BB** and **BH**, splits 0–3, supply the originals.
* Split **4** of BB/BH is held out untouched; only its chain-length distribution
  is reported, as a blind preview of what the frozen rule does on unseen data.
* Panel **AB** (ʿAbdu'l-Bahá) supplies a matched-mechanism control: the *same*
  rule on comparable ordinary prose by a different author.

Each displayed card is exactly the first **6** emitted words (uniform length, so
blinding cannot leak through length). For an original whose chain is longer than
six, words 7..end are the **withheld continuation**, written to a separate file
and never shown with the opening.

## Controls (all cards are 6 tokens, original script, shuffled together)

* **Reorder (same words).** Each original's six words in a reproducible scrambled
  order. If readers do as well here, the ordering carries nothing.
* **Matched mechanism (AB).** First six words of the longest AB chains — the rule
  applied to ordinary comparable prose.
* **Intact positives.** Six *consecutive* words from genuine BB/BH prose
  (different families from the originals), to show readers can read real text.
* **Shuffled negatives.** Those consecutive spans scrambled, to show readers
  reject non-readings.

Cards are collapsed by identical string, assigned opaque numbers, and shuffled by
digest with no role, source, length-of-chain, or score attached. Coordinates,
the role key, and the continuations are written to separate files.

## What would convince us, and what would not

* **Screen (recall).** A reader marks any run of ≥ 6 connected words reaching the
  end of the opening. This is deliberately high-recall; silence is not rejection.
* **A lead** requires: two independent readers give the same literal reading of
  the opening *and* agree on the joins across the skipped words; the reading then
  extends into the withheld continuation under the unchanged rule; and the
  originals beat both the same-word reorder and the AB mechanism control at the
  same length. A newly juxtaposed phrase is not a new idea, and none of this
  would bear on authorship or authority.
* **Against the method:** if intact positives are missed or shuffles are
  accepted, the screen is too weak to trust here; report it plainly.
* **Expected result:** most chains are short, and the long ones read as
  disconnected words no better than their reorders — a clean null that maps the
  boundary of where selection-based readings stop, consistent with 274–283 and 13.
  That negative is the intended, reportable finding; it will not be patched by
  retuning the rule.

## Limits

The chain is orthographic, not syntactic; it stays within one paragraph; the
normalisation is one fixed documented choice, not a claim of correctness; and the
digest-based shuffles are reproducible but arbitrary. Shared offsets, families,
paragraphs, and readers mean the thousands of paragraphs are not thousands of
independent trials. Coherence, if any appeared, would still leave encoding,
intent, novelty, and meaning open.

## Reproduction and outputs

`python3 -B test.py RAW OUT` reads `RAW/records.csv` (metadata) and
`RAW/forms.tsv` (written tokens); it uses no abjad values and needs no other
file. It writes to a fresh `OUT`:

* `cards.json` — the blind packet: `{card, text}` only, shuffled.
* `coordinates.json` — per card: `pin`, `paragraph`, shown `word_indices`; no text.
* `key.json` — the private unblinding: role, source, split, family, links.
* `continuations.json` — withheld endings for the originals, kept apart.
* `summary.json` — frozen config, corpus counts, chain-length histograms
  (BB, BH, AB, held-out split 4), role counts, and input fingerprints. No card
  text and no number→role map.
