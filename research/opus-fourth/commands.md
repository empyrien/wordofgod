# Commands

For the supervisor. Run each line from the repository root, in this order. `.work/collection` is the folder with the 17 pinned archives. If they are elsewhere, change that path only. Every destination is new, and a program refuses one that exists.

Each folder gets a `seal.json` with the digests of its files, of the programs and of the folders it rests on. A changed file or program stops the next step. If a fault forces a change after step 2, put `--changed "REASON"` before the name of the stage and report both results.

## 0. Tests, then freeze

```sh
python3 -B research/opus-fourth/check.py
python3 -B research/opus-fourth/trial.py
```

**Gate:** 47 and 24 tests pass (seconds, and three minutes). `trial.py --timing 8` repeats the timing trial in ten minutes. Commit `research/opus-fourth/`.

## 1. Look at the cutting

```sh
python3 -B research/opus-fourth/study.py debug .work/collection .work/opus-fourth/00-debug
```

Only families set aside by the plan are printed, in `pairs.csv` and `tally.json`. If a list or rule is wrong, change it now, note it in `decisions.md`, commit, and repeat into `00-debug-2`.

**Gate:** nothing changes after this step.

## 2. Census

```sh
python3 -B research/opus-fourth/study.py census .work/collection .work/opus-fourth/01-census
```

No order is compared. The reserve is not decoded.

## 3. Cutting check

```sh
python3 -B research/opus-fourth/packet.py cuts .work/collection .work/opus-fourth/01-census .work/opus-fourth/02-cut-prompts .work/opus-fourth/02-cut-key
```

Give `cutter-1` and `cutter-2` their own folders, one file to a sitting. Save each reply as it came, under the same name with `.json`: `02-cut-prompts/cutter-1/cuts-01.md` is answered in `02-cut-answers/cutter-1/cuts-01.json`. Do not repair a reply. Repeat a sitting only if it broke off before any reply, and log it.

```sh
python3 -B research/opus-fourth/packet.py cuts-score .work/opus-fourth/02-cut-key .work/opus-fourth/02-cut-answers .work/opus-fourth/03-cuts
```

**Gate:** Persian is left out if it fails. If Arabic fails, the count is inconclusive. Go on for the sorting.

## 4. Folded prose

```sh
python3 -B research/opus-fourth/study.py fold .work/collection .work/opus-fourth/01-census .work/opus-fourth/03-cuts .work/opus-fourth/04-fold
```

This fixes the cut-off, the votes to score and the distant pairs.

## 5. Planted habits and the sound count

```sh
python3 -B research/opus-fourth/study.py plant .work/collection .work/opus-fourth/01-census .work/opus-fourth/04-fold .work/opus-fourth/05-plant
```

**Gate:** log the digest of `05-plant/seal.json` before step 6. The denominator and every limit are now fixed.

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
python3 -B research/opus-fourth/study.py reserve .work/collection .work/opus-fourth/01-census .work/opus-fourth/04-fold .work/opus-fourth/06-score .work/opus-fourth/08-reserve
```

**Gate:** the program refuses unless step 6 says “passes in the searched part”.

## 9. Sorting, whatever the score

```sh
python3 -B research/opus-fourth/packet.py sorting .work/collection .work/opus-fourth/01-census .work/opus-fourth/04-fold .work/opus-fourth/09-sort-prompts .work/opus-fourth/09-sort-key
```

Four new readers: `sorter-1`, `sorter-2`, `recaller-1`, `recaller-2`. None may have cut. Replies go to `.work/opus-fourth/09-sort-answers/`, as in step 3. Nobody sees `09-sort-key` before all replies are in.

```sh
python3 -B research/opus-fourth/packet.py sorting-score .work/collection .work/opus-fourth/01-census .work/opus-fourth/04-fold .work/opus-fourth/09-sort-key .work/opus-fourth/09-sort-answers .work/opus-fourth/10-sorted
```

## 10. Side runs, for comparison only

They decide nothing and use the cutters' answers from step 3.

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
