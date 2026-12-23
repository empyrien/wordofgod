# Commands

For the supervisor. Run each line from the repository root, in this order. `.work/collection` is the folder with the 17 pinned archives. If they are elsewhere, change that path only. Every destination is new, and a program refuses one that exists.

**Two kinds of run.** Without `--rules` a stage belongs to the **primary run**. Only that run decides anything, and only it can open the reserve. `--rules plan` and `--rules short` make **comparison runs**. Their folders begin with `plan-` or `short-`, and every seal, result and report names its run.

**Seals.** Each folder gets a `seal.json` with its run, the digests of its files and programs, and everything it rests on, back to the collection. A stage refuses changed files, folders of another run and folders with other forebears. `--changed "REASON"`, before the name of the stage, excuses a changed program and nothing else. The reason travels into every later seal and into the report, and it closes the reserve. If a fault forces a change after step 2, it is better to start again at step 2 and report both results.

## 0. Tests, then freeze

```sh
python3 -B research/opus-fourth/check.py
python3 -B research/opus-fourth/claims.py
python3 -B research/opus-fourth/trial.py
```

**Gate:** 49, 52 and 34 tests pass. The first two take seconds, the third about four minutes. `trial.py --timing 8 10` repeats the timing trial at the real size. Commit `research/opus-fourth/`.

## 1. Look at the cutting

```sh
python3 -B research/opus-fourth/study.py debug .work/collection .work/opus-fourth/00-debug
```

Only families set aside by the plan are printed. Read `pairs.csv`, then `tally.json` for the reasons why places of و were refused, then `gaps.csv` for the explicit gaps. If a list or rule is wrong, change it now, note it in `decisions.md`, commit, and repeat into `00-debug-2`.

**Gate:** nothing changes after this step.

## 2. Census

```sh
python3 -B research/opus-fourth/study.py census .work/collection .work/opus-fourth/01-census
```

No order is compared. The reserve is not decoded. `census.json` counts the gaps by sign, and `gaps.csv` lists them by record, paragraph and word.

## 3. Cutting check

```sh
python3 -B research/opus-fourth/packet.py cuts .work/collection .work/opus-fourth/01-census .work/opus-fourth/02-cut-prompts .work/opus-fourth/02-cut-key
```

Four readers: `cutter-1` and `cutter-2` judge the cutting, `kind-1` and `kind-2` the kinds of pair. Each has a folder, one sheet to a sitting. Save the first reply as it came, under the same name with `.json`: `02-cut-prompts/cutter-1/cuts-01.md` is answered in `02-cut-answers/cutter-1/cuts-01.json`. Do not repair a reply or ask again. Repeat a sitting only if it broke off before any reply, and log it.

```sh
python3 -B research/opus-fourth/packet.py cuts-score .work/opus-fourth/02-cut-prompts .work/opus-fourth/02-cut-key .work/opus-fourth/02-cut-answers .work/opus-fourth/03-cuts
```

`problems.csv` lists every answer that could not be used. `cuts.json` counts what each reader accepted, which decides, apart from what both accepted, which does not.

**Gate:** Persian is left out unless it passes. If Arabic does not pass, the count is inconclusive. Go on for the sorting.

## 4. Folded prose

```sh
python3 -B research/opus-fourth/study.py fold .work/collection .work/opus-fourth/01-census .work/opus-fourth/03-cuts .work/opus-fourth/04-fold
```

This fixes the cut-off, the votes to score and the distant pairs.

## 5. Planted habits and the sound count

```sh
python3 -B research/opus-fourth/study.py plant .work/collection .work/opus-fourth/01-census .work/opus-fourth/04-fold .work/opus-fourth/05-plant
```

**Gate:** log the digest of `05-plant/seal.json` before step 6. The denominator and every limit are now fixed. In `limits.json`, `detected` means p alone and `passing` means all conditions and safeguards. Only the second would be a pass.

## 6. The score, once

```sh
python3 -B research/opus-fourth/study.py score .work/collection .work/opus-fourth/01-census .work/opus-fourth/04-fold .work/opus-fourth/05-plant .work/opus-fourth/06-score
```

## 7. ‘Abdu’l-Bahá

```sh
python3 -B research/opus-fourth/study.py author .work/collection .work/opus-fourth/01-census .work/opus-fourth/04-fold .work/opus-fourth/06-score .work/opus-fourth/07-author
```

## 8. The reserve, only if step 6 unlocked it

```sh
python3 -B research/opus-fourth/study.py reserve .work/collection .work/opus-fourth/01-census .work/opus-fourth/04-fold .work/opus-fourth/05-plant .work/opus-fourth/06-score .work/opus-fourth/08-reserve
```

**Gate:** the program refuses unless step 6 says “passes in the searched part”. It works the score out again from steps 2 to 5 first and refuses if anything differs.

## 9. Sorting, whatever the score

```sh
python3 -B research/opus-fourth/packet.py sorting .work/collection .work/opus-fourth/01-census .work/opus-fourth/04-fold .work/opus-fourth/09-sort-prompts .work/opus-fourth/09-sort-key
```

**Gate:** do not send the sheets if the program says so. Then a mere sign, such as word length, sorts the folded sets, or too few places can be asked for memory.

Four new readers: `sorter-1`, `sorter-2`, `recaller-1`, `recaller-2`. None may have seen a sheet of step 3. Replies go to `.work/opus-fourth/09-sort-answers/`, as in step 3. Nobody sees `09-sort-key` before all replies are in. It also lists where a brace differs from the page, in `display.csv`.

```sh
python3 -B research/opus-fourth/packet.py sorting-score .work/collection .work/opus-fourth/01-census .work/opus-fourth/04-fold .work/opus-fourth/09-sort-prompts .work/opus-fourth/09-sort-key .work/opus-fourth/09-sort-answers .work/opus-fourth/10-sorted
```

## 10. Comparison runs

They decide nothing. They borrow the primary run's cutting check, and their seals say so.

```sh
python3 -B research/opus-fourth/study.py --rules plan census .work/collection .work/opus-fourth/plan-01-census
python3 -B research/opus-fourth/study.py --rules plan fold .work/collection .work/opus-fourth/plan-01-census .work/opus-fourth/03-cuts .work/opus-fourth/plan-04-fold
python3 -B research/opus-fourth/study.py --rules plan plant .work/collection .work/opus-fourth/plan-01-census .work/opus-fourth/plan-04-fold .work/opus-fourth/plan-05-plant
python3 -B research/opus-fourth/study.py --rules plan score .work/collection .work/opus-fourth/plan-01-census .work/opus-fourth/plan-04-fold .work/opus-fourth/plan-05-plant .work/opus-fourth/plan-06-score
python3 -B research/opus-fourth/study.py --rules short census .work/collection .work/opus-fourth/short-01-census
python3 -B research/opus-fourth/study.py --rules short fold .work/collection .work/opus-fourth/short-01-census .work/opus-fourth/03-cuts .work/opus-fourth/short-04-fold
python3 -B research/opus-fourth/study.py --rules short plant .work/collection .work/opus-fourth/short-01-census .work/opus-fourth/short-04-fold .work/opus-fourth/short-05-plant
python3 -B research/opus-fourth/study.py --rules short score .work/collection .work/opus-fourth/short-01-census .work/opus-fourth/short-04-fold .work/opus-fourth/short-05-plant .work/opus-fourth/short-06-score
```

## 11. Report

```sh
python3 -B research/opus-fourth/study.py report .work/opus-fourth/06-score .work/opus-fourth/11-report --author .work/opus-fourth/07-author --sorting .work/opus-fourth/10-sorted --beside .work/opus-fourth/plan-06-score .work/opus-fourth/short-06-score
```

Add `--reserve .work/opus-fourth/08-reserve` if step 8 ran.

**Gate:** the report says whether reading step 2 is due. Its program is still to be written, by the choices in [decisions.md](decisions.md).

## Independent repetition

Run steps 2 to 9 again with new destinations and the same readers' answers. Each new `seal.json` must equal the old one, byte for byte.
