# Six spaced vocative calls: completed assessment

**No intact card yielded a connected eight-word opening accepted by both AI
readers.** Two same-work control cards passed through the withheld continuation.
The frozen comparison is 0/24 intact versus 2/24 control (two-sided exact sign
test, p = 0.5). There is no supported lead for sustained language selected after
the addressee by this particular rule.

## Coverage and procedure

The [frozen plan](breath.md) takes six spaced vocative calls per work, reading the
two words after each addressed word versus the two words before each call. Each
arm presents the first four pairs and withholds the last two. The extraction
[script](breath.py) and [run metadata](results.json) record both streams' offsets
and input file hashes. The key identifies the Báb (BB) and Bahá'u'lláh (BH) by
inventory record and one-based paragraph.word call coordinate. The corpus is the
project's cached original-language inventory. Its source context is described in
the [Partial Inventory guide](../partial-inventory/README.md). The four actual
cache hashes are preserved; this assessment does not independently establish
manuscript provenance or the edition of every selected record.

The run counted 23,220 records, including eight malformed records; 6,691 works
were eligible after the family, split and exclusions. Of these, 318 had six
qualifying calls and aligned written forms. The digest-ranked packet took 24
works (7 BB, 17 BH), **all Arabic**. Persian was eligible in the plan and had
a normalized particle ID, but no Persian matched work entered the packet.
One of the six intact prose sensitivity examples was labelled Persian by the
inventory. Neither Persian sensitivity nor Persian candidate performance can
be estimated from this small sample. The median span between first and fourth
calls was 338 words and the median gap was 95.5 words. This is a test of the
selected early calls in call-dense works. Split 4 (1,734 otherwise relevant
works) remained reserved; Aqdas was excluded.

## Ratings and primary outcome

The two [opening-reader instructions](first.txt) required clear joins at 2→3,
4→5 and 6→7 and one connected statement. The [continuation instructions](later.txt)
required clear joins at 8→9 and 10→11 and continuation of the earlier thought.
Each stage has two ratings per card. An uncertain or broken vote fails the
corresponding stage. The plan requires all these votes to be clear at both
stages for a pass, excluding a recognized existing passage. The separate prompt
for a non-neighbouring grammatical relation is descriptive under the frozen
pass definition. The scorer records whether each reader supplied one.
Conservatively any reader's nonempty recognition flag excludes that card;
recognized echoes and references are retained in the record. This convention
does not alter either matched arm's endpoint count.

| Arm | Cards | Both readers accept opening | Both readers accept later stage | Both stages accepted | Strict pass after recognition exclusion |
| --- | ---: | ---: | ---: | ---: | ---: |
| After addressee | 24 | 0 | 4 | 0 | 0 |
| Before call | 24 | 2 | 9 | 2 | 2 |
| Unbroken prose | 6 | 5 | 5 | 5 | 4 |

The later-stage column is a marginal count including cards that failed the
opening. The frozen endpoint needs both. The minimum 12 paired works was met.
There were 0 intact-only, 2 control-only, 0 both and 22 neither pairs. There are
two discordant pairs and the exact two-sided sign p is 0.5; the 22 ties do not
enter its denominator. Opening and continuation counts are descriptive. Five
prose examples passed both stages before excluding a recognized reference,
leaving four strict passes. The plan specifies a qualitative sensitivity gate
without a numerical cutoff. Most genuine excerpts were read, giving partial
positive calibration; perfect sensitivity was not demonstrated. Even with
complete sensitivity this is a small experiment. The frozen extraction report
illustrates a 12.3% chance of detecting an intact advantage at assumed independent
pass rates 20% versus 6.25%, increasing to 71.3% at 40% versus 6.25%.

## What did the words say?

The intact cards never met the opening criterion. Their ratings include
stranded vocatives, detached particles, changes of grammatical person and
unresolved clause boundaries. Four later stages read to both readers in
isolation from that opening criterion. None supplied the sustained opening and
continuation required by the plan.

The two strict passes both came from words *before* the calls:

- **V026 / BH03110.** The opening was read as a divine invocation, praise and
  petition (glory, praise, asking, protection). The continuation offered further
  petitions for protection and purification and a further request. Both opening
  readers describe a common addressee; that alone is weak evidence for a
  separated grammatical connection. The ordinary prayer language suffices to
  explain the apparent sense.
- **V054 / BH03315.** Both readers give a parallel series of praise addressed
  to God, followed by thanks and glory. The first and fourth units repeat
  the same praise. This is intelligible parallel devotional language.

The readers' literal glosses and failures remain in the preserved rating files.
They identify three cards with existing-language associations: V004 (an echoed
Islamic profession of faith), V003 (a Qur'anic formula), and V012 (a prose
sensitivity item referencing the Hadith of Reality). Only V012 met the
two-stage criterion before recognition exclusion. These recognitions are AI
observations without independent quotation or edition verification. The two
control passages were not flagged; their wording and ideas have not been
established as novel. No evidence from this study establishes deliberate
encoding or religious authority.

## Masking, limits and reproduction

The preserved [dealer](deal.py) distributes opposing arms across different
packets and independently digest-orders each stage/deck under anonymous
numbers. The [opening maps](open/ids.csv) and [later maps](later/ids.csv)
preserve card IDs and passage hashes; paired reviewer outputs are the four
PSV files in each folder. These are separate AI readings under masked
presentation. The artifact sequence and labels document separate stages, but
do not by themselves prove that readers could not access the key or other
readings, or that continuation readers knew nothing of the opening results.
Model familiarity and correlated errors remain possible. No independent human
review is recorded. No same-word permutation check was part of this frozen
plan, so the comparison is specific to the same-anchor alternative. Formulae,
related texts, the particular genre and one family representative per work
limit how the sign test can be interpreted.

To reproduce adjudication offline with Python 3.9 or newer, from this directory:

```sh
python3 -B score.py > /tmp/calls-scored.json
diff scored.json /tmp/calls-scored.json
```

The [scorer](score.py) validates card and rating coverage, then joins deck IDs
to the extraction key and computes the exact endpoint. The [scored JSON](scored.json)
retains per-card decisions and recognition flags. To reproduce the original
written-script streams and coordinates, supply the four cached inventory
inputs with the exact SHA-256 hashes in [results.json](results.json) and run
`python3 -B breath.py RAW OUT` into a new directory. The raw streams are
not duplicated here. At scoring time the original extraction was not rerun and the
stored passage hashes were not verified against the corpus. Full-register
novelty, source/edition checks, human assessment and reserved replication
remain unperformed. There was no positive intact lead to escalate to split 4.

This assessment uses the writings attributed in the inventory to the Báb and
Bahá'u'lláh, the catalogue and original-language source infrastructure credited
in the Partial Inventory guide, and AI reader outputs preserved with this
experiment. The post-run arithmetic is fully reproducible from the preserved
ratings.
