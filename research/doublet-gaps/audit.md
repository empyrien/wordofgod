# Audit of the doublet study

**Verdict.** The study's own conclusion is right: no support for a doublet key. The exact-word claim got too few
cases for a real test, and in the few it got the rule was never correct. The two tests with enough data (P5, P6)
found no advantage, but a labelling flaw makes that null softer than it looks. It is worth one check.

I read all of `study.py` and `summary.json`. RAW is not in this folder and I had no way to run code. The figures
below are hand arithmetic from `summary.json`. **`audit.py` is unrun.**

## What the results show

| Test | Evidence | Reading |
|---|---|---|
| P1 exact word | 0 of 6 sites, from 2 roots | Smallest p reachable with 2 roots is .25. It could not pass. |
| P2 doublet matters | 2 doublet units against 19 controls | Best reachable p is about .009, or .055 after a sixfold Holm correction. |
| P3 wording continues | 3 shared content words in all, over 31 sites and 4 roots | Best reachable p is .0625. |
| P4 order continues | Forward and reversed overlap identical | No root was informative. Single shared words have no order. |
| P5 one linking word | Stratified difference +0.6 points, p = .39 | Rough 95% interval −4 to +5 points |
| P6 two linking words | −0.06 points, p = .50 | Rough interval −1.5 to +1.4 points, on a control rate of 1.4% |

The P5 and P6 intervals treat pair types as independent, so they are probably too narrow.

- **The null is fair, and "insufficient" does not hide a near miss.** With all languages, the rule scored 0 of 474
  new same-root sites across every condition and gap. The plan says zero hits must be called a failure of the
  rule. That sentence belongs beside "insufficient".
- **It is not a general refutation.** Of those sites, 177 are doublets with a wide gap, and they come from only 4
  roots. With roots as the units, a success rate up to about 53% is still compatible with zero hits.
- **The rule rarely speaks.** Of 145 separated doublets outside the known roots, it abstains on 126 (87%).
- **The spelling variants add no evidence for P1 and P2.** All three give identical same-root results.

## Carrying over is not anticipating

- The rule's only successes are the 7 known triples. All stand at word 2 or 3 of a paragraph, in invocations. For
  the same known roots it scores 7 of 20 with one word between and **0 of 120** with 2–12. That is a repeated
  opening formula, not a rule that fills gaps.
- P3 measures reuse of the Báb's following words. Even a strong P3 would show carrying over, not prediction.
- P5 hits (116 of 743 sites) join two links the Báb already has, *x m* and *m y*. Common function words are
  allowed, and the summary does not say which words were hit. The control does at least as well before matching
  (999 of 5,331). This is ordinary phrasing.
- P6 is the nearest thing to recovering missing text: 9 of 694 sites, against 105 of 4,629 in the control.

## Were the exclusions respected?

**Reserve: yes for P1–P6.** Split 4 is set aside before scoring (`study.py:516`, `573`, `713`), and cards draw only
on unreserved sites. Two qualifications:

- `recovery()` (`study.py:829`) scores known roots in every split. The plan discloses this, but it includes the
  120 wide-gap sites. The reserve is therefore spent for علي, بهي and طهر.
- The split is read record by record. Nothing checks that a family, or an unrecognised second version, stays on
  one side.

**Known families: yes for P1–P4**, including the P3 source pool. P5 and P6 do not exclude them, as the plan implies.

**Copies: mostly.** The code does what the plan says, with these gaps:

- The main run compares only with Báb texts labelled Arabic. The other 16% of the Báb's words are never checked
  for P5 and P6, which have no all-language run.
- Paragraphs under seven words can never be flagged (`study.py:415`), and these include short invocations.
- Repeated versions within Bahá'u'lláh merge only if the nearby words are identical. Repeated versions of the Báb
  are not merged when counting frequencies and links.

The first two gaps could only let copies in and create false hits. They cannot explain a null.

## Flaws, by effect on the claim

1. **P5 and P6 controls can contain real cases.** "Never adjacent in the Báb" is tested on whole written words,
   including an attached و or preposition (`study.py:772`). If the Báb has *x y* and Bahá'u'lláh has *x m wa-y*,
   the case goes into the **control**. P1 and P2 ignore such particles. This pulls any true difference towards
   zero. The recall filter has the same hole (`study.py:732`), which can admit carried-over phrases as hits. The
   number affected is not recorded.
2. **P1–P4 could not succeed at this size.** This is a limit of the material and the rule, not a coding error.
3. **P3's control is slightly too easy to beat.** Control passages are drawn with replacement
   (`study.py:602`), so they can offer fewer distinct chances than the real sources. This favours the hypothesis,
   which still did not pass.
4. **Reporting errors, with no effect on p-values.**
   - P3 reports 44 works for 31 sites, because it counts sites it later drops (`study.py:653`).
   - Sites lost to the cap of 12 per pair are not tallied (`study.py:583`).
   - The promised largest share of hits from one work is missing for P5 and P6.
5. **The recovery test proves little.** It confirms one-word gaps in two known families. No positive control covers
   wide gaps, continuations or links.

## The check worth running

`python3 -B audit.py RAW OUT` keeps the study's own P5 and P6 pairs and first tries to reproduce its differences and
counts. If `reproduces_summary` is not all true, ignore the rest. It then compares:

| Version | Change |
|---|---|
| `control_clean` | Drops control pairs that are adjacent in the Báb apart from a particle |
| `particles_ignored` | Counts those pairs as adjacent instead |
| **`strict`** | Clean control, plus recall and copies checked against the whole Báb with particles ignored. Untestable short paragraphs are dropped. |
| `strict_content` | `strict`, without predictions made only of the Báb's 150 commonest words |

It also resamples whole works to give an interval, and counts families and long shared runs that cross the reserve
boundary. It never scores split 4.

**Decision rule, fixed now.** `strict` decides. The null is in doubt only if P5 or P6 has p < .025, its interval
excludes zero, and `strict_content` points the same way. That would justify one frozen test on the reserve. It would
still show a habit of phrasing, not a doublet key. Otherwise the null stands, and more firmly than before.

**Do not open the reserve for P1 or P2.** In the primary run it adds 2 eligible sites to 6, and the plan requires 20.

`python3 -B audit.py` alone rechecks the arithmetic above from `summary.json`.

## Wording the results support

> Outside the known invocations, the rule never produced the missing word. There were too few independent roots to
> judge the general claim. Pairs the Báb places side by side did not predict Bahá'u'lláh's linking words detectably
> better than matched pairs never found side by side there. No missing passage was recovered.
