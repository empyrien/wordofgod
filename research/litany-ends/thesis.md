# The rhyme-spine: do the end-words of a litany read as a sentence?

An independent proposal, skeptical of the project's own framing. It is grounded in
one attested device, states a single prediction, says how it can be wrong, gives a
matched placebo, and explains why — unlike every numerical method in the register —
it could yield connected language rather than numbers. Read with
[READING.md](../../READING.md). The pilot is [pilot.py](pilot.py).

## The claim in one sentence

In a rhymed litany, read only the **last word of each successive paragraph**, in the
paragraph's own order, delivered in its written form. The hypothesis is that in at
least one such litany these end-words form a connected Arabic or Persian clause whose
sense continues across six or more paragraphs — a telestich hidden in the rhyme
positions.

## Why this direction, and not another

The register is a graveyard of selection rules. Numerical jumps (`word-steps.md`),
whole-word abjad distances (`whole-words.md`) and most of series 274–286 produce
**isolated words that never join**: "The complete continuations never cleared both
readers." The diagnosis in `word-steps.md` is explicit — a value "often ran out of
text," and the apparent wins "rewarded a feature of the scoring procedure." A whole
word "rarely" carries a controllable value, so arithmetic cannot steer whole words
into grammar.

Three properties decide whether a selection rule can make a sentence:

1. **Whole words**, not letters or values, so the output is lexical from the start.
2. **Original order preserved**, so grammatical dependencies survive selection.
3. A slot that is **marked by the text itself**, not by an imposed number, so there
   is no parameter to sweep and nothing to tune post hoc.

Numerical methods fail 2 and 3. The rhyme position satisfies all three. These writings
are overwhelmingly *sajʿ* — cadenced, rhymed prose — and the author marks the
paragraph end by making it rhyme. The register already treats paragraph endings as a
real compositional unit: the Báb's doctrine of **modes** is partly defined by ending
rhyme (series 130, "the most repeated endings on eleven of twelve complete days";
series 131, 132, 136; series 38 "cadence," where two rhyme cues predicted 34 of 39
endings). That is **evidence** that the end slot is structured and author-controlled.

What is **analogy**, and I mark it as such: the broader Arabic–Persian tradition of
the *tawshīḥ* / telestich, in which the terminal elements of successive lines are
themselves composed to be read down the margin. I do not assert the authors used it.

The one piece of **direct evidence that a selection rule can emit a whole connected
phrase** is in `names.md`: in the Asrár IV recension the initial letters of nineteen
successive invocations spell `بسم الله الرحمن الرحيم`, 19/19 — a complete Arabic
formula. That is an acrostic at the **letter** level on an invocation series. My rule
is its untested cousin one level up: whole words at the **rhyme** slot. I did not find
this specific reading — end-*words* read as connected prose — anywhere in `map.md`.
Series 110–113 scanned initial and final *letters* and failed ("Repeated formulas
explained the strongest results"); series 225 tested what follows a refrain, not the
end-words themselves. So the slot is principled and the reading is new.

## The frozen procedure

Units are paragraphs, in the order the record stores them. The rhyme key of a
paragraph is the last two base letters of its final word after stripping diacritics
and tatweel and folding alef/yā’/tā’-marbūṭa variants (the exact code points are in
`pilot.py` and echoed in the run summary; this stripping touches only the key, never
the text shown to readers).

- **Qualify a litany.** Find the longest run of *consecutive* paragraphs that share
  one rhyme key. If that run has length ≥ 6, the record qualifies and the run is the
  candidate. Six is READING.md's unit ("Does the relation continue into the next
  six?"); runs of length ≥ 12 are the strongest, because they let the same rule
  continue into a second six without change.
- **The spine.** The candidate reading is the ordered sequence of the **written**
  final words of the run — hamzas and marks preserved, as READING.md requires.
- **Direction and boundaries.** Forward, paragraph order, no insertion, no
  rearrangement, no look-ahead. The run's first and last paragraph numbers are its
  source coordinates.

There is **one** design number, P = 6, and **one** definitional choice, a two-letter
rhyme key. I register both here and do not vary them. No threshold is swept; "longest
consecutive equal-rhyme run" is a definition, not a tuned cut.

Worked illustration (schematic, invented — not from the data). If four paragraphs end
`… الرحيمُ` / `… العليمُ` / `… القديمُ` / `… الحكيمُ`, the spine is
`الرحيم العليم القديم الحكيم`. Here the spine is a mere *list* of rhyming epithets;
that is the null the test must beat, and most spines will look like this.

## The single strongest prediction

> Among qualifying litanies, the forward rhyme-spine of at least one text will be
> judged by independent readers of the register as a **connected clause or passage**,
> not a list, with its sense continuing across six or more successive paragraphs; and
> such a spine will rank above the matched placebo below.

The text and the topic are left open: the procedure scans every qualifying litany in
all three panels and emits whatever spines exist. Discovery is separated from any
later reading.

## The matched placebo, and how to be wrong

The headline placebo is the **reversed spine**: the identical end-words, same slot,
same litany, same count — read in reverse order. It is the perfect match because it
changes exactly one thing, order, and so answers READING.md directly: "ask whether the
selected words still seem as coherent out of order." A genuine telestich reads forward
and breaks backward. A rhyme-list reads the same either way.

Three further controls, all emitted blind in the same packet:

- **Initial-slot spine** — first word of each paragraph in the same run. Isolates
  whether the *final* slot is special. (Caveat: litany openers are often a fixed
  `يا`/`سبحان`, so this control is weak on its own and can flatter the hypothesis.)
- **Interior-slot spine** — the middle word of each paragraph. A fair "any single slot
  per paragraph" null.
- **The pool itself** — every other qualifying spine is comparable material by the
  same authors in the same genre, so a real reading must stand out against the mass of
  ordinary rhyme-lists (READING.md: "Apply the whole method to comparable material").

**The thesis is wrong if**, across all qualifying litanies, forward spines are not
read as more connected than their reversed twins and are indistinguishable from the
interior-slot and pooled controls. It is also wrong if any apparent coherence
disappears once rhyme-matched controls are included — that would mean the rhyme merely
forces part-of-speech uniformity, exactly the trap READING.md names ("Six related
nouns could result simply because the refrain calls for nouns"). Readers must report
the grammatical joins *inside* a spine and whether the sense survives into the next
six, not agreement on a topic.

## Why this makes language, not numbers

The output is whole written words, in their original order, taken from the one slot
the author rhymes and therefore controls. Nothing is counted; no value is computed;
no number is ever emitted. If a telestich is present, the spine is a sentence by
construction. If it is absent, the spine is a transparent list of same-rhymed words,
and the reversed placebo reads just as well — a clean, interpretable null. Either way
the result is linguistic evidence, read on its own terms, with the arithmetic that
sank the earlier methods removed entirely.

## Priors and limits

My prior, from the register's base rate, is that most spines are rhyme-lists and the
test will largely null. Its worth is that it is cheap, fully reproducible offline,
uses no tunable parameter, preserves order, works on whole words, and carries a
same-words placebo — so if anything telestich-like exists in this letter-obsessed
corpus, this is where it should surface, and if nothing does, the null is honest and
informative. A positive would be evidence about **composition** only: it could not by
itself establish deliberate encoding, novelty, interpretation or authority (see
READING.md's decipherment caveats, series 4, 157). Related copies count once (`map.md`
series 21, 51); a spine recovered in two witnesses of one litany is one observation.

## The pilot

[pilot.py](pilot.py) is Python 3.9, standard library only, offline, no subprocess, no
network. The supplied runner calls `python3 -B pilot.py RAW OUT`. It reads
`RAW/forms.tsv` for the written tokens (the form READING.md insists on delivering) and
`RAW/records.csv` for panel and language; it does not need the abjad values in
`RAW/forms-index.tsv` or the counts in `RAW/records.tsv`, because the procedure uses
no arithmetic. It writes into `OUT`:

- `packet.tsv` — every forward spine and its three controls, shuffled with a fixed
  seed, **unlabelled**, for blind reading.
- `key.tsv` — the hidden key: item type, family, pin, panel, language, paragraph range
  and rhyme, kept separate from the packet (READING.md: present "without showing their
  sources, keys, expected subjects or scores").
- `candidates.tsv` — every qualifying spine with full source coordinates, to reproduce
  and relocate each reading in the source.
- `summary.json` / `summary.txt` — denominators: records scanned, how many reach six
  paragraphs, how many qualify, counts by panel and language, run-length spread, how
  many runs are pure refrains (identical end-word), how many reach length twelve, the
  packet size, and the frozen parameters. The register convention is to count every
  attempt; the denominator is the number of qualifying litanies, and readers must
  adjust for it.

The packet may be large; readers should draw a blind sample from it, judge each item
cold, and only then open `key.tsv` and `candidates.tsv` to see which were forward
spines and where they sit in the text.
