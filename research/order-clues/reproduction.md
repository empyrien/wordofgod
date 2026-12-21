# Repeating the order-clues study

Use the [PI Browser public collection at c6ce6b9](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection). See the [source guide](../partial-inventory/README.md) and [SHA-256 manifest](../partial-inventory/snapshot.json). The live browser can change. No translated text enters the scoring. Tested with Python 3.9.6 and NumPy 1.26.4. The scripts use local imports from this checkout. Run them in this directory without a custom PYTHONPATH.

~~~sh
collection=/path/to/PI_browser/data/collection
python3 checks.py
python3 reproduce.py "$collection"
~~~

The [driver](reproduce.py) checks the public archive hashes, generates two private text caches in a temporary directory, reconstructs **30 result and prediction files**, and verifies each byte for byte. It stops on any changed forecast digest. Unicode tables in another Python build and random generators in another NumPy version can matter. To keep local text caches for the separate recount use a new path outside the checkout.

~~~sh
out=$(mktemp -d)
python3 reproduce.py "$collection" --keep "$out/run"
python3 checks.py "$out/run/original.tsv" "$out/run/commentary.tsv"
~~~

[checks.py](checks.py) tests positional choices, normalization of differences, the two-name dictionary, blocked predictions, article values and the exact assignment distribution. A small fixture contains same-document changes, repeats, a one-letter alternative and a would-be match crossing a paragraph boundary. The optional second command also repeats the four-word context search from literal eight-token keys, verifies all equal pairs and their frequencies using a separately written table, and reproduces the 70 relevant rhyme positions by regular expression. No raw scans, full text caches, proof dumps or large temporary call lists belong in a pull request.

## Units and editorial decisions

* [stage.py](stage.py) uses the project [inventory reader](../partial-inventory/inventory.py). Public originals with a manuscript or publication citation, after the withheld-ID exclusions, give **651 BB and 11,658 BH** catalogue records. There are 1,639,670 and 4,516,307 normalized words respectively. [commentary.py](commentary.py) applies corresponding checks to 10,902 AB records, 2,104,133 words, kept separate. Catalogue assignments can include quotations, compilations, extracts and secretarial material. Inclusion does not authenticate an individual reading. The work label used by the scripts means a catalogue identifier.
* All paragraphs including openings are retained here. The [older equal-names study](../equal-names/reproduce.md) had other filters. We want all parallel contexts including variants, and disclose repeated evidence. PI paragraph numbers are one-based in the original language. Word positions refer to the normalized paragraph unless explicitly stated. For a source location consult the original, especially for numbers, honorifics, headings and punctuation.
* [predict.normalize](../blind/predict.py) uses Unicode NFKC and folds common alifs, Persian yāʾ and kāf, final ى and ۀ. It strips combining marks, tatwīl and join controls and splits on non-Arabic letters and nonletters. Digits are lost from this stream. [controls.py](controls.py) separately consults unnormalized readings. Attached pronouns and articles remain unless a rule explicitly says otherwise. The preposition على and the name علي can coincide after normalization.
* [Letter weights](../equal-names/partners.py) use the conventional 28-letter order. Standalone hamza counts one, ة five, پ two, چ three, ژ seven, گ twenty, ؤ six and ئ ten. A word with an unassigned letter gets a negative sentinel. A shadda never introduces another written consonant. Reported equalities are conditional on these choices. The [361 rows](../two-names/names.csv) are from the earlier [source extraction](../two-names/README.md), including its treatment of closing alif.
* Two-sided flanks never cross a paragraph. A context with more than two possible alternatives can have several word pairs. Distinct signed differences have the same weight in the random-key test. The [overlap diagnostic](dependence.py) instead drops paragraph boundaries to measure repeated language. Its 60% and 80% cutoffs were chosen after seeing the name pair. The calculation flags possible dependence. It does not establish documentary lineage or an effective sample size.

## What was known, and when

All initial texts were available to the project. None of the experiments can guarantee an unseen manuscript or a completely independent corpus. The commitments concern the specific positions withheld from an algorithm or the continuation a reader had not opened for that test. A cryptographic digest records the calls, not the absence of prior exposure.

| Evidence | Prospective or discovery status |
| --- | --- |
| [First plan](start.md) and [middle reading](middle-plan.md) | Princeton seen before second witness. The guessed word after the letters failed. |
| [Transfer](transfer-plan.md), [longer reach](follow-through.md) and [gloss](name-gloss-plan.md) | Both positional outputs already known. The nearby phrase was seen before the length comparison. The word explanation was called from a fragment. |
| [Shapes](geometric-plan.md), [calls](shape-calls.md), [second readings](independent-plan.md), [anchors](anchors-plan.md) | Prior weekday and reversed clues seen. Other workers had read some of the same material. The labels of six directional hits were masked in this trial. |
| [Testimony](testimony-plan.md), [digit step](promote-plan.md), [centre](center-plan.md), [rivals](rivals-plan.md), [ordinal](ordinal-plan.md), [gate](gate-transfer.md), [three clips](parallel-plan.md) | Different levels of exposure. Read each short plan for the actual text known before the call. |
| [Choice plan](choice-plan.md) → [11 predictions](https://github.com/empyrien/wordofgod/commit/0a2a8a1) | Aggregate outcomes and eight examples known. Eleven exact per-work labels withheld. |
| [Exchange screen](exchange-plan.md) → [paired-row test](twin-plan.md) → [commitment](https://github.com/empyrien/wordofgod/commit/59105ed) | The motivating two pairs were excluded from the new dictionary. The 60 primary calls are visible in full. The unabridged call file in the reproduction directory is unopened.tmp. Its SHA-256 includes all diagnostic calls. |
| [First rhyme plan](rhyme-plan.md) → [predictions](https://github.com/empyrien/wordofgod/commit/756626f) → [new tests](rhyme-transfer.md) → [second predictions](https://github.com/empyrien/wordofgod/commit/74048a8) | The first two prompts and their relatives were removed. The first scores were known before choosing the third-person transfer and the second pair. The two primary comparisons and three transfer comparisons are distinct analysis families. No global correction over project history. |

## Reading the forecasts

* [choices.json](choices.json) records the exact work, paragraph, position, training neighbours, fallback and prediction. The score never chooses a second label on an error.
* [twin-calls.json](twin-calls.json) stores each primary location with a short context digest. Both training and prediction scripts must compute the same [context](twins.py). [seal.py](seal.py) hashes the entire unabridged file. The compressed [score file](twin-scores.json) retains all primary answers and any successful diagnostic answers, plus the counts.
* Rows in [cadence-calls.json](cadence-calls.json) under “fixed” give ID, paragraph, target position, earlier word, address spelling, two lead words, test and predicted word. [cadence-scores.json](cadence-scores.json) appends the actual token under “locations”. The complete file cadence.tmp includes the 2,401 unrestricted triple calls. For those rows the position is the **first** of the three predicted words.
* [other-calls.json](other-calls.json) rows give ID, paragraph, position, cue, address spelling, person and sum, previous twin exposure, BH and BB frequency controls and forecast. The [scored file](other-scores.json) appends the outcome. The frequency controls are retrospective leave-one-work-out comparisons and are kept separate from the fixed forecasts. All forecasts on the two main name forms were independently re-counted.
* The human source checks are linked where the interpretations are discussed. Code reproducibility does not independently settle a manuscript reading. Please attach precise shelfmarks or page references to proposed corrections.
