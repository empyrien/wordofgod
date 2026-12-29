# Does a turn of address mark where one invocation ends and the next begins?

**`stream.py` has not been run. There are no numbers in this file, and no constant
in the rule was chosen from the corpus.** The rule, its matched control and its
held‑out confirmation are fixed below before any token is read.

## The question, narrowed

Many litanies are built from a short unit that recurs: a fixed opening (a call, a
blessing, a glorification) followed by a varying body, the opening recurring to begin
the next unit. Call these **separated invocations** — invocations separated by the
recurrence of one opening formula within a single record.

A litany of this shape can carry two grammatical **addresses**. One turns to God in the
second person (*O Thou*, *unto Thee*, *Thine*). One speaks of the person or thing prayed
for in the third person (*upon him*, *his*, *to them*). The brief asks whether a switch
between these — specifically from the one prayed for to direct divine address — can act
as a **boundary indicator**, and whether the convention supports a **sustained secondary
reading**: one address read by itself, across the litany, as a continuous strand.

## The idea being tested (mine, stated so it can fail)

> In an antiphonal repeated‑opening litany, each invocation unit is internally
> consistent in grammatical address‑person, and consecutive units alternate person.
> The person of address therefore changes **at** unit boundaries more often than it
> changes **inside** units. When that holds, the units of one person, read in order,
> are a secondary reading interleaved with the other.

This is a claim about a *grammatical* feature, not a repeated word. It is easy to
refute: if address is mixed uniformly inside units (the usual *O God, bless Thy servant
who did such‑and‑such* — second person for God, third for the servant, **within one
unit**), then switches are as common inside units as across them and the statistic is
zero. The idea predicts something stronger and rarer: units that are each of one voice
and that alternate.

Prior work in this project found address weak as a cue: *"The address of the speaker
does not supply a reliable switch"* (series 188); address predicting a pronoun held only
*"in a familiar formula"* (series 197). The present test is more specific — segmentation,
not next‑word prediction — and is built so the refrain cannot produce the result.

## What counts as a separated invocation

Reproducible, from `records.tsv` alone (identical normalized forms share one id in
`forms-index.tsv`, so an opening is compared by id, not by re‑spelling):

1. Split a record into paragraphs at its cumulative word‑count endings.
2. The **opening bigram** of a paragraph is its first two token ids. The litany's
   opening is the most frequent opening bigram in the record.
3. A record is a **litany** when that opening recurs in at least **K = 4** paragraphs.
   The qualifying paragraphs, in order, are its **units**. (Four is the project's
   standing minimum for "a sequence of calls"; see `names.md`.)
4. **Strip the formula.** Remove from every unit the longest leading run of ids shared
   by all units (capped at 6 tokens). Only what remains — the **content** — is labelled
   and scored. The recurring opening never enters the statistic.

Paragraphs are the given separation; the opening recurrence is the selection; the
scored material is everything the opening is *not*. This is where "do not rely on
repeated words as the result" is enforced: the repeated words are deleted first.

## Reading the address of a content word

Address‑person is read only from **high‑precision closed‑class markers**, never from a
word's final letter (final ك or ه are as often root letters as suffixes). The exact
lists are in `stream.py` and echoed into `boundaries.json`; the categories:

| Person | Arabic markers (illustrative) | Persian markers (illustrative) |
|---|---|---|
| 2 — direct address | vocative *yā*, *Allāhumma*, *anta*, preposition + *‑ka/‑kum* (*laka, ʿalayka, ilayka*) | *tu*, *shumā*, vocative *ay* |
| 3 — the one spoken of | *huwa/hiya/hum*, preposition + *‑hu/‑hā/‑hum* (*lahu, ʿalayhi, ilayhā*) | *ū*, *vay*, *īshān* |
| 1 — the supplicant | *anā/naḥnu*, *lanā, binā, maʿī* (ambiguous *ʿalī/ilā* excluded) | *man*, *mā*, *marā* |

Both the corpus form and each marker pass through one explicit normalization (strip
ḥarakāt, unify alif/hamza seats, *ة→ه*, *ى→ي*, Persian *ی→ي ک→ك*, drop ZWNJ and
tatwīl) so matching does not depend on the corpus's own scheme. A content word whose
normalized form is not a marker is **unlabelled** and is skipped. Recall is low by
design; precision is what the test needs. Markers are read per the record's `lang`, so
Arabic *min* ("from") and Persian *man* ("I") never collide.

Deliberately, this under‑labels. Noise that is *not* aligned to boundaries only raises
the within‑unit baseline and makes the hypothesis **harder** to confirm. The error is in
the conservative direction.

## The statistic and its matched control

For one litany, over the ordered sequence of *labelled* content words:

* **Within‑unit baseline** `d = S_in / W_in`: among adjacent labelled words in the same
  unit, the fraction whose person differs from the previous one.
* **Boundary rate** `a / m`: over consecutive unit pairs that both have a labelled word,
  the fraction where the first labelled word of a unit differs in person from the last
  labelled word of the unit before.
* **Signed difference** `a/m − d`. Positive means address switches concentrate at unit
  boundaries beyond the record's own rate of switching inside units.

The baseline is the **matched control**: it is the same record — hence the same opening
formula and the same language — scored on its own interior joins. Because the formula is
already stripped and the comparison is within one record, neither a familiar opening, nor
the language, nor the record's overall talkativeness about God can move the sign. The
comparison isolates one thing: whether the turn of address lands on the seams.

## The one pre‑specified test

One value per **family** (copies collapse: the representative record is the one with the
most boundaries `m`, ties by smallest `pin`). Sign of `a/m − d`.

> **Exact two‑sided sign test**, Arabic (`lang = ar`), on the **withheld splits {1, 3}**,
> families with `m > 0` and `W_in > 0`, ties excluded. If address is unrelated to the
> seams each sign is equally likely.

Everything else is descriptive and carries no p‑value: development splits {0, 2, 4},
Persian (expected too small — `continuation.md` and `proposal.md` note how few Persian
works the splits hold), and the per‑panel and pooled rates. A statement about a language
rests on that language's own rows. Rows from fewer than 20 families are marked. Splits
{0, 2, 4} are described only; **the confirmatory sign is read on {1, 3}**, the same frozen
rule extended to a section held back.

| Concern | Treatment |
|---|---|
| The refrain producing the result | The shared opening is removed before any word is labelled |
| Copies under two numbers | One value per family; the representative is chosen by a fixed rule |
| Language identity | Markers and the control are per `lang`; the baseline is the same record |
| Spelling / edition | One declared normalization on both sides; marks are not used to label |
| Over‑labelling by final letter | Only closed‑class markers count; unlabelled words are skipped |
| Mislabelling noise | Not boundary‑aligned, so it inflates `d` and works against the hypothesis |

## The secondary reading, kept separate

`stream.py` also writes, for every litany, the **coordinates** of each unit
(`pin`, paragraph, within‑paragraph word range) with its majority person. It writes **no
words** — a reader recovers them from `forms.tsv` at those coordinates and in that order.
Filtering one litany's units to a single person gives the candidate secondary strand.

Whether such a strand *reads* as continuous language is a **separate** question from
whether the sign test passes, and this file claims nothing about it. Per `READING.md`,
coherence would be judged by independent readers of the delivered forms, or by a
neighbor‑form score of the kind `continuation.md` describes, each kept apart from the
boundary statistic, with novelty of idea and of wording recorded separately. A strand
can be a familiar litany read antiphonally and still be real; that would be a finding
about composition, not about new guidance.

## What would convince us, and what would not

* **Convincing of the convention:** the sign test passes on {1, 3}; the pooled
  boundary rate exceeds the within‑unit baseline by a margin that does not vanish on the
  development splits; and the effect is not carried by one family.
* **Against it:** the signs split evenly, or `a/m ≈ d` (address mixes inside units as
  much as across them), or the few positives are one work and its copies.
* **Evidence** here is only: how often the turn of address falls on a unit seam versus
  inside a unit, counted under a frozen rule on a withheld split. **Analogy** begins the
  moment anyone calls a one‑person strand *a prayer*. Two units can share a voice without
  sharing a thought, and an alternation can be mere grammar. Coherence, intent, novelty
  and authority all stay open even if the test passes.

## Limits

* Closed‑class markers miss most address; the test sees only litanies whose alternation
  surfaces through these forms. A genuine convention carried by verb morphology alone
  would be invisible here.
* The normalization may lose a written hamza or merge forms; it is applied to both sides
  to keep matching fair, not to recover distinctions.
* Persian suffixed address is largely unreadable by this rule; the Persian rows are
  expected to be underpowered and are descriptive only.
* The unit definition is paragraph‑based. A litany the corpus paragraphs as one block,
  or splits across records, will be missed or distorted; this is a reason the output
  census matters in its own right.
* After this run, splits {1, 3} are no longer withheld. Any later revision of the
  marker lists, `K`, or the prefix cap must be decided inside {0, 2, 4}.

## Running it, and the fallback

`python3 -B stream.py RAW OUT`

It reads `records.csv` (for `panel`), `records.tsv` and `forms-index.tsv`; it does **not**
read `forms.tsv`. It checks a few hand‑worked examples before touching the data and
stops, writing nothing, if it passes 300 seconds of CPU time. It writes:

* `OUT/boundaries.json` — the frozen rule and marker lists, the **census** (litanies,
  units and labelled words by panel, language and split), the descriptive rates, and the
  one sign test on {1, 3}.
* `OUT/units.tsv` — one row per litany unit: `pin`, `family`, `panel`, `lang`, `split`,
  `splitgroup`, `unit_index`, `paragraph`, `content_start_word`, `content_end_word`,
  `n_labeled`, `person_mode`, and the per‑person counts. Coordinates only; no text.

If the main test proves infeasible — too few qualifying Arabic litanies in {1, 3} to
sign‑test — then the **census** in `boundaries.json` is itself the deliverable: a plain
count of how many separated‑invocation litanies exist in each panel and language and how
many show any unit‑to‑unit address alternation at all, which is the smallest decisive
record of whether the convention is common enough to study.
