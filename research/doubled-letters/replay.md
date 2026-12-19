# Reproducing the two searches

The original searches decide whether a paragraph was already known by
looking for its PI link in other files. That set grows with each study.
Even a link in the output of the first run can disqualify its own input
on a second run. The scripts and original scores are preserved here.

A rerun in [the submitted tree](https://github.com/empyrien/wordofgod/tree/1bad006)
changed which votes counted as seen. Among other changes, the original
five first-stage main rows became one. This also changed the numbering of
the reader kit. **Do not attach earlier judgments to a regenerated kit
without comparing the keys.** The final scoring script uses the recorded
judgments, so matching its summary alone would miss this problem.

## Stable replay

From this directory run `python3 -B replay.py COLLECTION` with the
[pinned PI collection](../partial-inventory/README.md). The
[replay](replay.py) uses the [fixed PI paragraph index](prior.json),
writes into a temporary folder and compares eleven files byte for byte.
It stops before using previous judgments if their identifiers change.
This repeats the computations. It does not repeat the blind readings.

The index is a **reconstruction**, made after seeing the discrepancy.
It is one set compatible with the surviving outputs, not an independent
record of what the researchers knew. The source is the
[research directory at 504107f](https://github.com/empyrien/wordofgod/tree/504107f/research).
The ordinary link pattern in the original script is applied to Markdown
and CSV files. We excluded this study, the later day-letter, print,
alphabet and rhyme studies, and the separate two-names work. Including
that last directory moved two BB windows and one BH window between
the samples. We excluded it after checking those discrepancies. Two
previously named paragraphs and the links in the article study enter
the second stage as in the original programs. The two lists contain
16,008 and 16,017 paragraph addresses. The separate table exclusions
are still applied by the original code.

To check the source of the list, run
`python3 -B replay.py --check-prior PATH_TO_RESEARCH_AT_504107F`.
Using the fixed list reproduced both searches, the two vote files,
the lexicon, the named places, the first reader kit and key, the
census and the final result. All eleven files agreed exactly under
Python 3.12.14. The numerical threshold of five new stated readings
per author still failed. The historical census of 25 of 26 remains
descriptive.
