# Do the words a work addresses to its hearers connect across its calls?

Many works of the Báb and Bahá'u'lláh are built from repeated calls: *O* so-and-so,
then a short clause. This plan fixes one measurement defined by the calls alone and
asks whether the clauses that open after each addressee read, in their own order, as a
connected statement — more often than matched prose drawn from the same calls.

This plan was written without seeing the corpus. `breath.py` has not been run. Any
number below is arithmetic or the name of a file written beside it.

## Why not the earlier rule

The earlier cue walk ([proposal.md](proposal.md), `study.py`) took the first six words
of a Báb work, looked each up in a Bahá'u'lláh work, and read the two words after it.
That cross-work lookup yielded **only 2 paired cases**. The cue (a work's opening words)
was arbitrary, and the lookup crossed works, so almost nothing qualified.

Here the anchor is **intrinsic to one work** and needs no punctuation. A phrase is
located by a feature the corpus itself marks: a vocative call. This should produce many
items, because invocatory texts are dense with calls, and it isolates one grammatical
object rather than an opening chosen for convenience.

## The frozen rule

**Unit of inference.** One main record (`pin` equals `family`) in the Báb (BB) or
Bahá'u'lláh (BH) panel, language `ar` or `fa`. Each family supplies at most one work.
Split `4` is reserved for a later repetition. The Aqdas family `BH00001` is excluded as
heavily studied.

**A call.** A token whose normalized form is the vocative particle — `يا` in an Arabic
record, `ای` in a Persian record — immediately followed by an **addressed word** (the
next token), with at least two further tokens after it and at least two tokens before the
particle, **all inside one paragraph**. The particle is found from the corpus alone, by
matching the `forms-index.tsv` normalized spelling; no list of vocatives is supplied.

**The phrase.** The two tokens following the addressed word, in their written order.
This is the "two words following an addressed word." The particle and the addressed word
are **not shown**: they are plainly real prose and would reveal the arm.

**Selecting a work's calls.** Read the work forward. Take calls greedily left to right,
requiring each accepted particle to stand at least six tokens after the previous accepted
particle, so no two phrases — and no control phrase (below) — can overlap. A work
qualifies only if it yields **six** such calls.

**Opening and continuation.** Phrases of calls one to four are the opening (**four
units**). Phrases of calls five and six are held back (**two units**).

**No abjad.** The measurement is linguistic, not numeric. The only magnitudes are the
fixed offsets (two words after the addressed word; two words before the particle in the
control) and the actual token positions, both taken exactly as written.

**Invented example.** In *... dawn broke **O** friend keep the lamp then **O** seeker open
the gate ...*, the first call addresses *friend*; its phrase is *keep the*. The second
addresses *seeker*; its phrase is *open the*. The particle and the addressee are dropped.
`breath.py` reproduces this before any run.

## The control

The control keeps **the same work, the same six call anchors, the same two-word local
grammar and the same spacing**. For each call it reads the two tokens **before the
particle** instead of the two tokens after the addressed word. The anchor points are
identical, so the spacing between the four opening phrases is identical; only the side of
the call differs.

| Feature | How it is held equal |
|---|---|
| Material | The same work supplies both arms |
| Spacing | The same six particle positions anchor both arms |
| Local grammar | Each unit is two consecutive tokens inside one paragraph |
| Order | Phrases are read in work order in both arms; local order within a phrase is kept |
| What differs | The clause opened *to the addressee* versus ordinary prose *before the call* |

The control is a realistic negative comparison, not a scramble: both arms are genuine
two-word pieces of the same text at the same places. If the words after the addressee
carry a connected opening where the words before the call do not, that is the effect the
test can see. The control also serves as a sensitivity check: if neither arm reads, the
packet is too weak for the proposed reading.

## What would count as success

Readers see the four opening phrases first, masked and unlabelled, and mark the three
joins (after words two, four and six), give a literal rendering, and say whether the eight
words make **one statement**. They also name any grammatical relation between
**non-neighbouring** phrases, as evidence of connection beyond the joins. Only after all
opening votes are recorded are the two withheld phrases revealed to fresh readers, who say
whether the statement **continues** into them.

An arm **passes** only if two readers accept all three opening joins and the single
statement, **and** two fresh readers accept both later joins and the continuation. Success
therefore requires readable connection across **four units and into two independently
withheld units**, exactly as asked. Recognized existing passages are reported apart and
not counted as passes.

## The test

Each qualifying work gives one intact arm and one control arm — a matched pair. Compare
passes within pairs with an exact two-sided sign test; pairs where both arms pass or both
fail do not count. With fewer than **12** paired works, describe the cards and make no
comparison. At most **24** works enter the packet, chosen in a fixed SHA-256 digest order
so the choice sees no reading.

A few unbroken twelve-word excerpts of ordinary prose from works not used as items are
mixed in to check that the readers can read. They are not items and do not enter the test.

| Result | Meaning |
|---|---|
| Intact passes more often, and continues | A lead. Repeat unchanged on split 4 before saying more |
| Intact passes more often, does not continue | The opening stands alone |
| Both arms pass at similar rates | Prose next to calls reads either way; the call adds nothing visible |
| Neither passes, excerpts do | No support at the effect size this packet can detect |
| Excerpts fail | The readings cannot be interpreted; the packet is uninformative |

## Evidence and analogy

**Evidence** is the funnel counts, the exact phrases and controls, and the blind readings.
**Analogy only:** the idea that a call opens an utterance whose first words might connect,
across the calls of one work, into a single address. The vocative is a natural, unchosen
anchor — a breath before speech — but nothing here shows either author meant a work to be
read by stitching these phrases together. A positive result would not establish design,
deliberate encoding, novelty, interpretation or religious authority; these stay open.

## Novelty

[map.md](map.md) lists studies where letters, numbers or distances select words. The
nearest entries address calls or direct address — series 91 (the recipient's name in an
opening call), 197 and 218 (address predicting a pronoun or an initial), 250 (content
words across adjacent calls) and 280 (reading the word that encloses an addressed letter).
None reads the two words after an addressed word, gathered across a work's calls, as one
cross-call statement, against a same-anchor control. The novelty still needs checking
against the full register; the map has one line per series.

## Limits

* The particle is matched on the inventory's normalized spelling. Another edition could
  add or drop a call, or a different normalization could merge forms. Persian records that
  use `يا`, and Arabic vocatives without an explicit particle, are not counted. This is the
  conservative choice, stated in advance.
* The rule favours long, call-dense works, because six spaced calls are needed. The items
  describe that group; the funnel makes the concentration visible.
* Two consecutive words are not always a grammatical phrase. Some phrases will begin
  mid-construction or end on a particle, in both arms.
* Related works, copies and shared formulae remain dependent. One record per family is the
  cautious count; near-identical openings are not independent.
* Marks kept in the written forms could hint at a boundary. They are left in place in both
  arms, which are matched for it.
* The readers are machines and may share errors or know the works. A lead would need
  independent human judgement to confirm.

## Files

Run `python3 -B breath.py RAW OUT` with a new or empty `OUT`. Existing files are never
overwritten. CPU time is printed at the end; it has not been measured.

| File | Contents |
|---|---|
| `results.json` | Settings, input hashes, the coverage funnel and counts. No source words |
| `private/openings.tsv` | The eight opening words of each card, with blank reviewer columns |
| `private/continuations.tsv` | The four withheld words of each card. Open after the first votes |
| `private/key.tsv` | Card, arm, work, language, panel and call positions. No source words |

Nothing outside `private/` contains source words. The arm of each card is recorded only in
`private/key.tsv`; reviewers fill the other two files before it is opened.
