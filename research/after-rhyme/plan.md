# End rhythm: do the onsets after rhyme stops carry a thread?

## Best insight first

In rhymed prose (*sajʿ*) the one boundary that is fixed by **sound** rather than
by sense or by a modern editor is the rhyme stop (the *fāṣila*). The rhyme word
sits at the end of each colon and its choice is constrained by the rhyme; the
word the author places **just after** a stop — the onset of the next colon — is
the nearest slot whose choice is *free* of that constraint. So if any deliberate
secondary thread exists in a rhymed passage, the onset position is where it could
live without disturbing the audible rhyme. Reading onsets **in stop order** is
therefore the natural "end-rhythm" alignment, and — this is the key — it can be
nulled fairly: rotate the stop positions by a random offset while keeping their
spacings (cadence) identical, and re-read. The rotation control, not the raw
reading, is the heart of the test. We reward neither the rhyme nor parallel
phrasing; we only ask whether rhyme-aligned onsets read as connected language
more than cadence-matched misaligned onsets do, judged blind.

This is distinct from the two prior experiments here: `ordering.md` used final
*letters* to order known sections (no new sentence); `refrain.md` took the two
words **before** a returning refrain. Here we take **one word after each rhyme
stop**, derive the stops from rhyme alone (not from paragraph marks), and ask
whether the sequence expresses anything, including a fragment that continues
across a boundary.

## Frozen procedure (one rule, fixed before any result)

1. **Corpus.** Main catalogue records only (`pin == family`). Metadata from
   `records.csv`; normalized token stream and paragraph boundaries from
   `records.tsv` (IDs → `forms-index.tsv`); original-script tokens for display
   from `forms.tsv`. A record is used only if its three sources align in length.
2. **Rhyme key.** For each token, strip combining marks, tatweel and ZWNJ; unify
   hamza carriers to bare forms, `ة→ه`, `ى→ي`, Persian `ک/ی→` Arabic `ك/ي`. The
   rhyme key is the **last two** skeleton letters.
3. **Stops from rhyme, not punctuation.** Within a record, for each rhyme key
   take its occurrences and keep the longest run of consecutive occurrences whose
   gaps all fall in **[3, 40]** tokens. The record's stop chain is the best such
   run (most stops; ties → smaller gap variance → lexicographic key). A record
   **qualifies** only if its chain has `>= 9` stops. This operationalizes "the
   stops reveal natural units"; it is validated by the rhyme, and deliberately
   ignores the edition's paragraph breaks.
4. **Onset selection (away from the rhyme).** After each stop, scan forward,
   skip a small fixed proclitic list (`و ف ثم یا/يا وا لا ولا` and bare `ب ل`),
   and take the first remaining token: the colon's onset. The ordered onsets are
   the reading. Jumps between successive onsets are the colon lengths (>= 3), so
   several nontrivial, uneven jumps are built in; the chain crosses paragraph and
   section boundaries freely, so the fragment may continue across a boundary.
5. **Lengths.** Primary reading = first **9** onsets (>= 8 words). Withheld
   continuation = the next **9** onsets of the same chain (recorded separately,
   never shown to the opening readers). Continuation length is recorded when
   short.
6. **Candidate selection is label-free.** Among qualifying discovery records we
   rank by *apparatus quality only* — chain length, then gap regularity — a
   property of unit detection, never of whether the onsets make sense. We keep
   24–40 candidates. We do **not** look at meaning, rhyme content, or any target.

## Controls (matched cadence, length, opportunity)

* **Rotation control (primary null).** Shift all stop positions by a random
  offset (spacings preserved), re-read onsets with the same scan rule. Same
  cadence and count; rhyme alignment destroyed. Different words from the
  candidate.
* **Order controls.** The candidate's own onset words, (a) shuffled and
  (b) reversed. These test whether *order* matters. Variants that share the same
  words as the candidate are placed in **different decks** from it and from each
  other, so no assessor sees two variants of one word set.
* **Prose positive (sensitivity).** A genuine contiguous 9-word run drawn from
  ordinary prose interior — connected language by construction — hidden among the
  rest. If blind readers miss these, the apparatus is too weak to trust. An
  artificial planted positive is held in reserve only if real positives are
  insufficient; no fabricated text is written into records.

## Blinding and outputs

Assessors receive only **shuffled, numbered, original-script cards** across
several decks, with no labels, sources, scores or coordinates, and work
separately before discussion (per `READING.md`). `study.py` performs no meaning
scoring. It writes, into a fresh `OUT`:

* `summary.json` — parameters, counts, per-item numeric stats (stops, gaps,
  jumps, abjad sums), insufficiency flags; **no text**.
* `coordinates.json` — numeric positions only, no text.
* `key.json` — the private key: every card → deck, kind (candidate / shuffle /
  reverse / rotation / prose-positive / continuation), `pin`, `lang`, `split`,
  stop positions and onset coordinates. Controls and their labels are fully
  recoverable here.
* `cards/` — the shuffled numbered original-script cards shown to readers.
* `continuation/` — the withheld next-passage cards, kept separate.

Determinism: a single fixed seed (`20261224`) governs all shuffling and rotation,
for offline audit.

## Reserved material for replication

`records.tsv` carries a pre-existing `split` (0–4). Candidates are drawn from
splits **1–4**. Split **0** is reserved: qualifying split-0 records are processed
identically, but their cards are written to `continuation/reserved/` and withheld
from the opening decks, so colleagues can re-run the frozen rule on unseen
records. The continuation decks for every candidate are likewise withheld.

## What would convince us

A positive result requires, on the blind packets: independent readers giving the
same literal reading of a candidate's >= 8 words, with the nontrivial joins
explained (not supplied from context), that **continues** into the withheld next
passage; and candidates out-reading both the rotation control and the order
controls while the prose positives are detected. Agreement on topic alone, a
list, a stock formula, or any reading that needs the rhyme word is negative.
Linguistic coherence would still leave encoding, origin, novelty and authority
open; we claim none here.

## Limitations recorded up front

Rhyme-key stop detection is approximate: a key may recur mid-colon, and the
two-letter skeleton can merge forms a reader would distinguish. Paragraph-free
stops may not match an editor's cola. These are stated so controls, not the raw
reading, bear the inference. If fewer than 24 records qualify, `study.py` records
the shortfall rather than lowering thresholds.

*This phase contains the plan and the runnable program only. No results are
included; the supervisor audits and runs `python3 -B study.py RAW OUT` offline.*
