# Which natural whole-word sequences can reach inside a short passage?

This plan studies the **supply of source sequences**, not any reading. It opens no
reader judgment, chooses no destination to make a passage say anything, and writes no
source words. It asks one question about the number-reading method's instruction side:

> When the first twelve advances have to fit inside a short paragraph, is the set of
> source sequences that qualify made of *natural whole words*, or only of *very short
> words* (lone letters and short particles)?

## Where and why

In the earlier tests an *instruction* text supplies advances — one advance per word,
each advance equal to that word's **cached written value** in `forms-index.tsv` — and the
first twelve selected positions must lie inside the destination's first paragraph
([`twelve.md`](../number-readings/twelve.md), [`library.md`](../number-readings/library.md), register series 284, 278, 279).
Because the twelfth cumulative position is just the sum of the twelve advances, a sequence
qualifies for a paragraph of `S` words exactly when that sum is `≤ S`. Short-valued words
keep the sum small, so [`twelve.md`](../number-readings/twelve.md) records that "Short written values are at a
large advantage" (the written یک advances 30 regardless of the number it names) and
[`diversity-plan.md`](../step-diversity/diversity-plan.md) records that "Small values are favored… The first
twelve letters in abjad order total 105" against 724 for twelve common whole words.

[`diversity-plan.md`](../step-diversity/diversity-plan.md) already asked *how many* of the 9,257 frozen paths
come from ordinary prose, using a frozen `sites.csv.gz`. This plan does not use that table.
It measures the opportunity directly from the inventory, for **every** twelve-word window in
the Báb and Bahá'u'lláh panels, so the result does not depend on the earlier search's
choices or exclusions.

## The rule

* **Unit.** One *source window* is twelve consecutive tokens of a source record (`BH` or
  `BB` panel), taken as a stream across source-paragraph breaks, exactly as the method
  reads consecutive instruction words. A window is *usable* only if none of its twelve
  cached values is zero (a zero stops the run, as in the frozen replay).
* **Reach.** A usable window's `reach` is the sum of its twelve cached values. This is the
  twelfth cumulative position — the shortest destination paragraph it can move inside. A
  window "gives the opportunity to move inside a passage of `T` words" exactly when
  `reach ≤ T`. **No value is ever altered** to change a reach; cached values are used as
  given and never recomputed.
* **Very short words (the control).** Measured from the folded base-letter length of the
  normalized form (`forms-index.tsv`), reduced to a count only — the words themselves are
  not emitted. A *lone letter* has folded length 1; a *very short word* has folded length
  `≤ 2` (lone letters plus short particles such as فی، من، لا، و+letter); a *natural word*
  has folded length `≥ 3`. Length is a transparent, data-derived axis, reported as a curve
  over the cutoff rather than fixed at one threshold.
* **Length is not value.** Shortness in letters is a proxy, not the same thing as a small
  value: a lone letter can carry a large value (ق=100, ر=200, غ=1000). So the study also
  reports, by evidence, the **share of each reach contributed by very short words**, so a
  reader can see how far shortness and the value advantage actually coincide rather than
  assuming they do.
* **Destinations.** The empirical distribution of paragraph sizes in the `BH`/`BB` panels
  gives what counts as "short." A realized move also needs a paragraph of size `≥ reach` in
  a *different* family; the study reports the source-reach supply and the destination-size
  supply as two marginal curves and notes (Limits) that the family exclusion is a minor,
  conservative correction because short paragraphs are abundant.

All cutoffs are choices, so every one is reported as a full curve, never a single number.

## The selection, and what would make it informative

The proposed selection, fixable before any reading: **usable source windows with at least
`M` natural words (length `≥ 3`) and `reach ≤ T`.** The very-short-word control is the knob
`M`: `M = 0` is uncontrolled; raising `M` removes windows that reach a short passage only
because they are built from lone letters and particles. `reach-by-size.csv` bands the same
windows by their count of very short words.

This selection is *independent of the output*: it uses only composition and reach, never the
identity of the selected words or whether they read. It would be **informative** if, after
the control (`M` well above zero), a substantial and family-diverse set of windows still
reaches short passages — then natural prose genuinely supplies instructions and this
selection could be frozen before a search. It would be an **artifact of very short words** if
raising `M` collapses the yield toward zero and/or concentrates it in one or two families —
then "fits a short passage" is only a proxy for "contains very short words," and selecting
source sequences this way tells us nothing about natural instructions. `study.py` computes
which; this plan does not predict the direction.

## Equal chances and controls

* Order never affects a reach (a sum is order-free), so the relevant control is
  **compositional**, not a word shuffle: the `M` knob and the very-short bands give
  lone-letter/particle windows and natural-word windows the same reach test.
* Every threshold `T` and every control level `M` is reported across a grid, with the
  denominator (usable windows, windows stopped by a zero value) recorded.
* Concentration is reported (distinct records and families, largest-family share, inverse
  Simpson) so that a yield carried by one repetitive work is not mistaken for diversity —
  the dependence [`diversity-plan.md`](../step-diversity/diversity-plan.md) and [`leaves.md`](../paired-leaves/README.md) warn about.

## Outputs (`OUT`, all free of source text)

| File | Contents |
|---|---|
| `results.json` | Structural checks, corpus and panel totals, usable/stopped windows, destination-size summary, reach percentiles, the very-short-word share of reach (overall and among short-reaching windows), and the selection yield with concentration at reference `(M,T)` |
| `reach-by-size.csv` | For each panel and very-short band, the number of windows with `reach ≤ T` across the `T` grid — the control table |
| `selection-curve.csv` | Windows with `reach ≤ T` and at least `M` natural words, over the full `M`×`T` grid, by panel |
| `passage-supply.csv` | Destination paragraphs (and distinct families) with size `≥ T` across the grid — how much "short passage" room exists |
| `families.csv` | At reference `(M,T)` settings, the distinct records and families supplying the selection and their concentration |

## What this cannot show

* It measures *opportunity*, not reading. A window that reaches a short passage may still
  produce nothing intelligible; `READING.md`'s continuation tests remain separate.
* Paragraph breaks, word divisions and lone letters are editorial; another edition could
  move a window across a cutoff. The length axis is a proxy for "natural word" and will
  miscount rare short content words and long symbols.
* The destination supply does not apply the earlier test's family or Aqdas exclusions, which
  only removes passages and so can only *raise* the apparent opportunity; a thin natural
  supply under this count would be thinner under the stricter one.
* A diverse, controlled supply here would show only that the earlier failures were not
  forced by the instruction side. It would not make any failed reading more plausible.

## Reproduce

```sh
python3 -B study.py "$RAW" "$OUT"
```

`RAW` holds `records.csv`, `records.tsv`, `forms-index.tsv` (the written `forms.tsv` is not
opened). `OUT` must be fresh; existing result files are never overwritten. The run is Python
3.9 standard library only, with no network, subprocess, or outside import, and prints the
checks and headline counts.
