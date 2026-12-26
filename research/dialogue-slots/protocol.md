# Reading a connected thought across separated response slots

A frozen protocol for one test. Written before any reading of the output.
The verdict on whether anything is a connected thought is **not** made here or
by the script; it is left to blind readers, as in every prior study.

## Where and why

**The question.** Can words taken from several *separated* locations in one
text be read as a single connected thought, using a structure the author
actually composed, and without appeal to word values (abjad)?

**The attested pattern (evidence).** The authors compose *responsorial frames*:
a fixed run of words recurs, and one position inside it varies. Reading the
varying word across the recurrences is the paradigm operation named in
[READING.md](../../READING.md): "the word that varies inside each occurrence of a
refrain." The authors also demonstrably encode a connected string across
separated, explicitly marked positions — but the clean attested cases spell a
**name out of letters or initials** (map series 11, 96, 139), not a sentence
out of words.

**The analogy, marked as such.** Extending (a) letter-level dispersed encoding
and (b) list-slot reading to a *word-level connected sentence across clauses* is
an **analogy, not an attested fact**. The corpus record is negative for it:
dispersed word readings have failed or been inconclusive wherever the author did
not mark the step (map series 40, 43, 53, 278, 280, 282, 283), and varying slots
have given co-ordinate lists rather than sentences (series 143: 74/79 lists keep
order). This test therefore runs with a **negative prior** and is built so that
a null result is the expected, informative outcome.

**Best textual precedent.** The refrain-with-one-varying-slot, as described in
READING.md and instantiated by the corpus's responsorial litanies. The only
reading we can *confirm* to be connected from the data alone is one whose
dispersed words also occur as a **contiguous run elsewhere**. Those cases are
the internal "already answered" set used for validation (see below).

**Material already examined.** The response-slot idea is old; this specific
within-text, value-independent, continuation-controlled design is fresh and has
not been run. No passage is reserved by hand; eligibility is mechanical.

## The rule (frozen)

Units are written tokens as indexed in `RAW/records.tsv`; identity is by the
`forms-index.tsv` integer id (the normalized word), never by abjad value.
Direction is textual (paragraph order within a record).

1. **Frame.** For context length `L = 3`, a position *i* in a record defines a
   frame key `(ids[i-L..i-1], ids[i+1..i+L])`: the three words before and the
   three words after the slot at *i*.
2. **Response pattern.** A frame key that recurs at `K >= 3` positions whose
   windows are pairwise disjoint (`>= 2L+1` apart) is a responsorial pattern.
   The varying token at each slot is a *response*.
3. **Candidate reading.** Take the first `m = min(occurrences, 8)` responses in
   textual order (`m >= 3`). Their ordered slot words are the candidate
   connected reading.
4. **Fresh continuation.** If at least `2m` occurrences exist, responses
   `m+1 .. 2m` form the continuation, read with the identical rule. It is unseen
   when the candidate is judged. If fewer than `2m` exist, the continuation is
   **unavailable** and is counted as such (a negative in the denominator).
5. **No value, no overlap.** Selection uses token identity and position only.
   Nothing is chosen by abjad. Nothing is scored by cross-text lexical overlap.

Any change to `L`, `K`, the length cap, the seed, or the disjointness rule must
be recorded before re-running. The script is frozen pending a parse dry-run on
`RAW`; if the documented formats require a parsing adjustment, record it here and
re-freeze.

## Controls (strictly matched)

For each candidate the script emits, with identical coordinates:

- **Order.** Up to five distinct re-orderings of the candidate's *same* words
  (repeats preserved). Tests whether the delivered order carries a thought at
  all. Denominator recorded.
- **Genre and structure.** Up to three other candidates drawn from the same
  panel and language with the same length `m`. These are ordinary responsorial
  slots from comparable material. Requested, provided and shortfall recorded.
- **Continuation.** The reserved later block of the same frame (item 4).

## Validation: already answered cases

A candidate whose ordered slot words also occur as a **contiguous run in another
record** is connected by attestation — it is already a readable phrase
somewhere. These are the answered cases. The test must recover them: blind
readers should accept the contiguous-attested candidates as connected thoughts
at least as readily as they accept genuine prose, and more readily than matched
controls. If they do not, the reading channel is too weak for the proposed text
and no candidate without attestation should be believed (the sensitivity logic
of READING.md).

The historical answered sets named in the write-ups — the Báb's 26 and
Bahá'u'lláh's 39 explained sentences, and the two known place dialogues
(series 102, 271) — are **not present in this folder as coordinate keys**. If a
key `RAW/answered.csv` (columns `pin,paragraph,word`) is supplied, the script
notes its presence and it can be folded in later; absent, this is recorded as a
gap, not filled by guesswork.

## What would convince us

A blind panel of readers familiar with the register receives
`OUT/packet.jsonl`: candidates, order-shuffles, matched controls and
continuations in random order, **with the type withheld** (`OUT/key.jsonl`
unblinds afterward). Each reader fetches the written words through the
coordinates, gives a literal reading, marks the joins between separated slots,
flags unresolved words, and says whether they recognize a quotation. Translation
is left blank in this file.

- **For the method:** readers judge the as-delivered candidates connected more
  often than their own shuffles and than matched controls; the advantage holds
  for the contiguous-attestation positives (validation); and the fresh
  continuation sustains the reading under the same rule.
- **Against the method:** no advantage over shuffles or matched controls; or the
  positives are not recovered (too weak to trust any candidate); or continuations
  break. Any of these is a clean negative, which the negative prior expects.

Linguistic coherence alone would still leave deliberate encoding, novelty,
interpretation and authority open (../../READING.md).

## Output (text-free, full denominators)

The script writes only coordinates and structural metrics — never a written or
normalized word, never an abjad value used for selection.

- `summary.json` — parameters, seed, and denominators: records total / parsed /
  skipped, tokens total, candidates total and by panel and language, length
  distribution, continuations available vs unavailable, order controls total,
  matched controls requested / provided / shortfall, contiguous-attestation
  positives and the complementary discovery count (zero attestation), and any
  parsing skips.
- `candidates.jsonl` — per candidate: id, pin, panel, language, `L`, `m`, slot
  coordinates `[paragraph, word]`, frame span, contiguous-attestation counts
  (other-record and same-record), continuation availability.
- `controls.jsonl` — per control: id, parent candidate, type, coordinates,
  source candidate for matched controls.
- `packet.jsonl` — blinded items: item id and coordinates only.
- `key.jsonl` — item id to type and parent candidate, for unblinding after the
  read.

## Follow-up

Apply the frozen rule to the continuations and to a reserved panel or language
without revision. Preserve any score; check close parallels and ordinary
prayers; count related copies as one. Record readability, control results,
attestation and replication separately.

## Limits

- **No verdict in the script.** Connectedness is semantic; the script only
  generates the blinded, controlled, text-free packet. A blind read is required
  and has not been run here.
- **Strict detector, low recall.** Requiring both three-word contexts identical
  catches clean single-slot refrains and misses multi-word responses and looser
  frames. `L` and `K` are frozen; their sensitivity is a separate variant.
- **Negative prior.** The corpus has repeatedly failed to show dispersed word
  sentences. A null result is expected and is the main anticipated finding.
- **Validation is internal.** Contiguous attestation substitutes for the
  historical answered-case keys, which are absent from this folder (see above).
- **Not verified on data.** The script is written to the documented formats but
  has not been run on `RAW` in this session; the first run is a parse check.
- **One model.** Any readers and the writer are the same model. No person has
  checked coordinates or judgments.

## Rerun

Python 3.9, standard library only, offline.

```sh
python3 -B study.py RAW OUT
```
