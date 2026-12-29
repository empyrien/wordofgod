# Contributing to Word of God

**Searching for new text?** [Extract a passage and judge what it says](READING.md#before-choosing-an-experiment). Keep the words and subject open. Predicting familiar wording is useful only as a separate calibration in this search.

We study how letters, numbers and visual arrangements work in the Arabic and Persian Writings of the Báb and Bahá’u’lláh. **Can a rule supported by the text recover a previously unknown, intelligible passage in its original order?** So far we have documented deliberate structures and recovered some attested readings. No result has established a hidden message.

[Ranked findings](research/landscape/README.md) · [One line per series](research/landscape/map.md) · [Plans](research/landscape/plans.md) · [Reading protocol](READING.md) · [What counts as a breakthrough](research/continuation/README.md#threshold-for-a-major-breakthrough)

Choose a procedure that could generate language even when the inputs look ordinary. A conspicuous pattern can suggest an idea, but you do not need one. [Try different mechanisms](READING.md#why-start-with-a-procedure) and keep any wording used to invent a method out of its confirmation test.

**From a readable edit to its numbers.** [Trace a choice of words into the Báb’s Writings](research/selection-patterns/README.md), compare [all five ways to move one cut](research/selection-patterns/placements.md), or [make the interactive guide and unscored reading sheets](research/selection-patterns/replay.md#read-it-yourself). The first question is whether the numbers distinguish a good reading. The next is whether they keep it going.

**Short Arabic and Persian readings.** [Follow the eight searches](research/short-readings/README.md) after five abjad values and three kinds of written mark. See why two promising openings lost their advantage on [the next four pieces](research/short-readings/README.md#four-more-pieces). [Prepare an independent reading](research/short-readings/replay.md#arrange-a-human-reading) of the short selections or the earlier Arabic prayers.

**Recent language studies · 28 December.** [What came from the numbers?](research/two-openings/README.md) Follow one prayer through three Tablets, [check the photographs behind a repeated reply](research/two-openings/arabic.md) or [read what changes in different copies](research/two-openings/witnesses.md). The [Persian comparison](research/two-openings/persian.md) tests how many alternative endings also make sense. [Reproduce the searches and check the ratings](research/two-openings/replay.md).

For the earlier study, start with [the two openings and the continuations](research/open-passages/README.md). Two Arabic selections sounded coherent at first. Neither carried the thought into the next stretch. [Replay all four tests](research/open-passages/replay.md) or read the [Persian example about justice](research/open-passages/README.md#persian-clauses).

For manuscript work, begin with [the two Arabic orders and the missing river](research/witness-additions/README.md). [Download the six comparisons](research/witness-additions/pages.html) and open them locally. Each includes its own sources. The [page ledger](research/witness-additions/physical.md) separates a reading in the body from a margin note or a digital interruption.

For the language tests, compare [reading after 19](research/after-nineteen/README.md) and [predicting a grammatical role](research/roles-and-values/README.md). For Tablet order, see [reassigning whole replies](research/notice-order/README.md) and [quotations within paragraphs](research/complete-quotations/README.md). Each study includes the controls, failures and replay instructions.

For a separate prediction calibration, see [a Tablet for each](research/notice-replies/README.md). A short list predicted the three headings in a longer record. One new group could be checked. [Why the blinded readers were often wrong](research/notice-replies/readings.md) explains the test with missing answers. Use the [offline diagrams](research/epistle-context/map.html#each) to compare the actual order with the predictions.

**Latest manuscript results, 26 December 2026.** [What we could recover](research/reading-followup/README.md) includes a letter and a separate reply, differences between the handwriting and typed files, the Báb’s numbered commentary, failed tests and an offline replay. [Open the diagrams locally](research/epistle-context/map.html). Review the [two-person reference](research/letter-packet/README.md#two-people-in-a-passage-with-three-addresses) before testing recipient order.

## Start in the working branch

Use `research/order-clues` for research and as your pull request base. The default branch `main` publishes a curated archive. The website download contains only part of the work. No chat history, private workspace or account is needed to read or run the examples.

```sh
git clone --branch research/order-clues https://github.com/empyrien/wordofgod.git
cd wordofgod
git switch -c codex/first-replication
python3 -B scripts/check_research.py
```

Already in a clone with `origin` pointing to this repository? Use a separate worktree to keep any existing changes intact. Choose a unique branch and directory for each investigator.

```sh
git fetch origin refs/heads/research/order-clues
git worktree add -b codex/first-replication ../wordofgod-replication FETCH_HEAD
cd ../wordofgod-replication
python3 -B scripts/check_research.py
```

The offline check uses Python 3.9+ and its standard library. It verifies the generated register, method ledger, map and plan index, then independently rechecks [the arithmetic of the nineteen figures](research/forty-and-eight/independent.md) against saved data. It leaves tracked files alone. This is a setup check, with no claim to have rerun every study.

## Find the closest previous work

```sh
python3 -B scripts/find_studies.py BB00063
python3 -B scripts/find_studies.py 320 --method stated-numbers
python3 -B scripts/find_studies.py --assessment fixed-miss --limit 5 --json
git grep -n -i 'BB00063' -- 'research/*/*plan*.md'
```

The search matches all terms across each register row and its series summary. Use the returned path to inspect the full evidence. For the original version, use the evidence URL in the JSON. Search [open pull requests](https://github.com/empyrien/wordofgod/pulls) and [issues](https://github.com/empyrien/wordofgod/issues) too. The [earlier PR review](research/review-december/README.md) covers #5–10. Check later contributions such as [#11](https://github.com/empyrien/wordofgod/pull/11) separately.

A register entry can be a control, an eligibility decision, or one of several questions about the same example. A miss rules out only the specified rule on its stated inputs. The [method definitions](research/method-families.json) say when a repeat would teach us something. A plan alone gives no assurance that a test ran or that a passage is still unseen.

## Reproduce a result from public sources

This optional step needs **curl**, internet access and about 110 MiB outside the checkout. It fetches any missing files among the 17 archives from the [pinned PI Browser revision](research/partial-inventory/snapshot.json), verifies each SHA-256 and leaves existing files intact. If you already have the matching collection, set `PI` to its absolute `data/collection` path and omit `--fetch`.

```sh
export PI="$PWD/../wordofgod-pi-c6ce6b98"
python3 -B scripts/check_research.py --collection "$PI" --fetch
# Repeat offline
python3 -B scripts/check_research.py --collection "$PI"
```

[BB00063, paragraphs 9 and 12](research/the-third-clause/README.md) is a worked example with a hit and a miss. Expect eight comparisons, one gap at **3 day**, and six regenerated outputs matching the saved files. The two words **يظهر من** match Browne’s 1892 printed extract. The other wording forecast failed. The program uses a manual reading of the print. It cannot verify the original handwriting.

For other studies, start in their own README. [Source guide](research/partial-inventory/README.md) · [Catalogue IDs and coverage](research/partial-inventory/coverage.csv) · [Other collections and software](research/points-and-direction/reproduction.md) · [Earlier reproductions](research/Reproduce.md). Some studies need a different revision, specialist packages, facsimiles or an independent reader. Keep third-party collections outside Git.

## Choose one contribution

For the main search, start with extraction. The other tasks below support replication and source verification. Keep them separate from evidence of a new reading.

| If you can… | Start here | What to deliver |
|---|---|---|
| Extract a new reading | [Reading protocol](READING.md#before-choosing-an-experiment) and [pitfalls](research/pitfalls.md) | Commit the procedure first. Supply the whole sequence, blind comparisons, source overlap and a fresh continuation. Explain the joins or record where the sense breaks. |
| Work entirely offline | [Four repeated totals](research/seven-meets-eight/README.md) and [the 320 proposal](research/forty-and-eight/README.md) | Reconstruct the runs directly from [the numerals](research/abjad-weights/table.json) and [the cells](research/seven-meets-eight/cells.csv). Compare numeral and name readings separately, including disagreements. Label this a replication. |
| Locate an original leaf | [Browne’s BBF. 3, item 18, f. 84b](research/the-third-clause/README.md) | Establish its identity and obtain a transcription from someone unaware of the two predicted words. Cite the leaf and line. Record illegibility or lack of access explicitly. |
| Check a different manuscript | [Niʿma prayer](research/verse-spans/witnesses.md#an-outstanding-prayer-comparison) or [chapter 101 of the commentary on Joseph](research/parallel-tablets/skips.md) | Check prior exposure and descent first. Reserve a distinct copy for an independent transcription before showing the reader the forecast. |

## Protect the evidence

1. **Coordinate before reading.** Check current branches, plans and PRs. Record the base commit, the closest previous test and what changes. Divide work by source family. Keep readers who need to be blind away from hypotheses, answer keys and these examples. If a passage was already seen, say so.
2. **Use the original script.** Keep written and normalized tokens aligned, with edition, catalogue ID, paragraph or folio and exact positions. Search all available originals via [`readings`](research/all-records/inclusion.py). Group related records when separating development and confirmation with `assert_separate`. [Selecting one per family discarded material](research/all-records/README.md). Check the author and speaker in context.
3. **Fix the procedure and leave the wording open.** Specify spelling, units, operation, ordering, start, stop, ties, exclusions, success criterion and comparisons. Count every tried variant. For unknown text, preserve fragments and test intelligibility in order with blinded readers, shuffled words, matched alternatives and genuine prose. Try continuation unchanged. Score exact predictions of known words separately.
4. **Preserve failures.** Keep the original score and all attested variants when a result nearly fits. Record chance controls, denominators, dependence, multiple testing, prior scholarship and uncertainty. Distinguish a readable fragment, an independently repeated effect and evidence of intent.

## Prepare a reviewable change

- Create `research/<slug>/plan.md` with the question, previous work, source revision, exposure, fixed rule, controls and stopping condition. Commit the plan separately. Record its hash in the report. For a retrospective observation, disclose when you first saw the result.
- Add `README.md`, runnable code and the smallest shareable inputs or manifests, commands, software versions, seeds and outputs needed to reproduce the result. Include what would change your conclusion and what remains untested.
- Follow [CONTRIBUTING.md](CONTRIBUTING.md). For completed tests and stopped screens, edit [test-register.json](public/wordofgod/test-register.json) and [series.json](research/landscape/series.json) together. Keep earlier rows. Use the exact series title and selected test wording, an updated `reviewed` count, a topic and a one-line takeaway. Link the evidence at a stable commit. The last entries in both files are examples.
- Rebuild from the repository root. Only `build_research.py` requires Node.js 20+ for the vendored renderer. The other commands use Python or Git.

```sh
python3 -B scripts/build_register.py
python3 -B research/landscape/build.py
python3 -B scripts/check_research.py
python3 -B scripts/build_research.py
python3 -B scripts/check_site.py
git diff --check
git status --short
```

Review generated changes and exclude raw archives, unrelated edits and private paths. Open a **draft pull request against `research/order-clues`** from your topic branch or fork. Give the base and plan commits, the commands actually run, observed results, limitations and the next unexposed material. Publication on the homepage is a separate editorial decision.
