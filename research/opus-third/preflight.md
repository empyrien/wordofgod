# Final checks before opening the texts

The [plan](plan.md) is unchanged since 8d5c0b4. The design author chose the question before any archive was placed in this checkout. The supervisor had prior exposure to these texts in other studies. Keep that distinction in mind for every interpretation. The design, initial program and corrections came from sequential Claude Code Opus 5.6 sessions with maximum effort requested, using project files only. No reader has seen a packet for this experiment yet.

## Changes after initial implementation

Tested the first implementation (0083be1) on examples. A lone wāw could be carried across a quotation break or lost at a paragraph boundary. The support summary could undercount texts with separate supports on each side of a gap. A text's first, near match could obscure a later, complete match. Two wrong continuations could be identical. Check the corrected program b165099, including the repeated-ID assertion, and [all implementation decisions](specification.md). These corrections preceded all real inputs. They do not change the membership test. The independent scoring diagnostic now checks every reported exact comparison span against a second lookup, including later matches. Agreement here means agreement **after** the predeclared folds, which may conflate distinct written words.

## Reproducing the artificial checks

Run in this directory with Python 3.9.6, without data files. These checks cover the known faults.

```sh
python3 -B check.py
python3 -B boundaries.py
python3 -B owners.py
python3 -B membership.py
python3 -B -c 'import membership, study; membership.comparison(study)'
python3 -B graphcheck.py
python3 -B verify.py
python3 -B robustness.py
python3 -B - <<'PY'
import check, robustness
d=check.pipeline()
x=robustness.audit(d["out"]/"k7",None,d["sources"].texts)
print(x["counts"],x["exact_counts"],x["paired"]["joint"])
PY
```

The 20 implementation tests give the combined prefix `48ae9ada0f3b02a8`. Independent checks covered 32,768 combinations of four symbols and paragraph boundaries, including 34,496 unattached words, 42,272 valid spans, 65,536 readings just outside a span and 2,784 rejected spans across breaks. The earlier partial then complete fixture found the second paragraph at positions 1 to 15. The ordered-match verification agreed on 1,740 queries and the graph walker on 196,872 steps and stops. The paired sensitivity calculation passed 225 sign distributions and the small contingency tables.

In the artificial set, the two lookups agree for all 634 assignments. There were 71, 79 and 0 tolerant successes and 44, 45 and 0 consecutive successes among the new, known and false examples, respectively. One synthetic proposal is excluded for prior exposure in the formal table. The example has 180 pairs, 44 discordances all in one direction. Linking shared sources and repeated seven-word sequences makes **one** comparison unit, probability 0.5 at this extreme under a single fair sign. A very low nominal p-value can therefore leave little evidence. These are deliberately constructed examples. No number in this paragraph describes the Writings.
