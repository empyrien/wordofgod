# Repeat the position studies

Run from the repository root using CPython 3.12 or 3.14 with assertions enabled. The calculations and packet checks use the standard library. They make no model calls and require no credentials. The [Partial Inventory](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection) is the pinned revision `c6ce6b98de1e26023a5470980303ed132289d5c9`. To use an existing copy, point `P` to its collection and omit `--fetch`. Keep both earlier studies and their checked-in tables in place. This study uses [their exclusions](sample_texts.py) and [the existing paragraph index reader](../two-openings/across.py).

## Complete replay

```sh
set -eu
umask 077
D=research/selection-patterns
OUT=$(mktemp -d)
P="$OUT/collection"
python3 -B scripts/check_research.py --collection "$P" --fetch
python3 -B research/number-readings/prepare.py "$P" "$OUT/indexed"
python3 -B "$D/test_readings.py"
python3 -B "$D/reproduce.py" "$OUT/indexed" "$OUT/run"
diff -rq "$D/data" "$OUT/run/data"
printf '%s\n' "$OUT"
```

Expect 30 small tests and 324 matching tables. A fresh output directory is required. [Reproduce](reproduce.py) copies 94 observation tables before regenerating the rest. It compares both the names and the exact bytes. [Verify](verify.py) checks displayed words, addresses, separate packet assignments, duplicate observations, recorded scores and reconstructed prompt digests. A saved assessment is an input. The script cannot reproduce a judgment from the passage or read a photograph. The manuscript observations are documented separately in [copies](copies.md), [the date](prefix.md), [the prayer](seven.md), [two copies of Gems](anchored.md) and [the address to Moses](rearranged.md).

[The pair audit](pair-audit.md) and [the comparison of all assignments of skip distances](distances.md) use the saved judgments and the same 1,555,484 word windows as the first comparison. They add no model calls.

## Read it yourself

```sh
python3 -B "$D/explore.py" "$OUT/indexed" "$OUT/guide.html"
python3 -B "$D/readers.py" "$OUT/run/packets" "$OUT/independent"
```

Open the guide locally. It lets you inspect 345 exercises, 740 displays of positions and 1,080 source choices including repeated addresses. Start at the seven-letter run. Change the length, inspect the Arabic amounts and compare all orders of the added gaps. The name Jacob opens the two editions. Birds of Paradise includes all 32 placements of the third cut. The section on folding uses the same six words in different orders. The optional check below uses Node and a small DOM stand-in. It exercises the choices without making network requests.

```sh
node "$D/test_guide.cjs" "$OUT/guide.html"
```

**Keep the guide, the organizer key, the numbered prompts and all text packets local.** The public repository carries generation code, positions, short excerpts, digests and numerical observations. It does not redistribute a reading corpus. Use only the public research tables in a contribution. For an independent review, see the organizer instructions inside `$OUT/independent`. Assign one packet and its reading instructions per reader, in a neutral folder. Keep the conditions, existing scores, titles, author and stage names out of the reader’s view. Avoid giving two versions of one passage to one person. There are separate sheets for reading on its own, comparing two versions and examining the difficult Arabic in detail. The two panels come with empty scoring columns. Record omissions, doubts, recognition and disagreement.

## From an identifier to a reading

* `-choices.csv` lists a proposed edit and the order fixed for comparison. For example, T23-1 uses three gap and length pairs. `sources.csv` gives the source of each matching pattern. `starts.csv` records the one drawn before continuation. `next.csv` includes exhausted sources. A prefixed file such as `rearranged-next.csv` belongs to a separate experiment.
* In a file ending in `-key.csv`, positions are one-based within the named inventory work. Positions in the interactive guide start at 1 in the target paragraph or, for the song, in the address. A target table’s offset is the number of earlier words. A displayed index is the within-work position minus the offset. Never join positions across works by their number alone.
* Find an ID in the generated `*-local.csv` files. For instance `grep '^d2ad3c186,' "$OUT/run/packets/"*-local.csv` recovers the 24-word reading. Compare the stored hash against the space-joined, uncorrected text. Language labels are script-based estimates and can be wrong within a mixed paragraph.
* [Outcomes](data/outcomes.csv) has 2,459 displays and 4,918 original ratings across 38 sets. The 2,421 distinct word strings are not independent. [Repeated displays](data/repeat.csv), [overlap with other texts](data/overlap.csv) and [words spanning a gap](data/joins.csv) let you check where familiarity could help. [Paired](data/paired.csv) compares short and longer readings within the same arm. A pass requires 3 twice, never an average.
* Supplementary reviews are separate. The [context comparison](data/meaning-review.csv) has 21 pairs including eight invented checks. The [single-cut comparison](data/placements.csv) adds 32 pairs to the standalone assessments. Both use categories rather than a fluency scale. The [stricter readings](data/collation-review.csv) cover twelve presentations. The [neutral repeat](data/neutral-review.csv) reuses 208 original cards. None replaces an earlier observation.

## What Claude contributed

There were 1,009 CLI calls, including 32 editor calls and three requests for design advice. Across the tables there are 439 proposal rows and 5,464 graded or classified responses. The totals include repetitions and controls. Two design replies suggested directions used in [folding](routes.md) and [Persian pairs](persian.md). One optional statistical design request ended in a refusal and supplies no evidence. It is included in [the design record](data/design-sessions.csv). Calls used Claude Code with the requested model `claude-opus-5-6`, maximum effort, no tools and no session persistence. The CLI issued an unrecognized-model warning. Successful replies reported the requested name. This does not verify the model independently.

Each file ending in `-sessions.csv` records the label, stop condition and hashes of the exact prompt and the trimmed answer. Lines used for proposals and judgments have their own hashes. Two additional [reader comments](data/reviewer-notes.csv) about a directory name have been kept separate. The first runs concealed row assignments, but directory labels could suggest a task. [Repeat protocol](neutral-plan.md)

If the organizer's private packet archive is available, [check the receipts](check_replies.py) with `python3 -B "$D/check_replies.py" /path/to/Sessions`. Each packet directory has `question.txt` and `answer.txt`. The script checks both hashes, associates the recorded line with each identifier and score or proposal, and requires every nonblank assessment line to be accounted for. The public replay alone cannot authenticate the private replies. A new reader panel is a separate replication.

## Before advancing any candidate

1. Write the extraction and stopping rules down before reading the continuation. Keep the topic and exact words open.
2. Compare readings with the same opportunity to pass. Include ordinary prose from the very passage under study. Check each objection against the unbroken original. If the objection is already present, it cannot by itself diagnose a bad join.
3. Show what survives other witnesses, spellings, divisions and repeated readings. State who chose any repair. Never hide an awkward final word or move the starting point without recording a new test.
4. Ask whether another reader finds the same specific sense and whether it persists beyond the selected example. A newly joined grammatical relationship alone is insufficient.
