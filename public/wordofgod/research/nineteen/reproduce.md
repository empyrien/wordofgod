# Reproducing the prayer studies

Use the [pinned PI Browser snapshot](../partial-inventory/snapshot.json) and [repository instructions](../Reproduce.md) for the Arabic and Persian originals. The run used Python 3.9.6 and NumPy 1.26.4. The [separate word-choice study](../choice/README.md) also uses SciPy 1.13.1. Run from the repository root. Our JSON and SVG checks compare with the recorded bytes. Different numerical libraries may change final floating-point digits. Use a clean copy for a new run and preserve the original measurements.

## Additional inputs

- Put the two OpenITI volumes at the first two addresses in [comparisons.py](comparisons.py) in a directory called `controls`, keeping their original filenames. The code pins the revision, verifies both SHA-256 values and specifies line ranges, headings and markers removed.
- In the same directory place the HTML of [the Arabic Wikisource Ṣaḥīfa Sajjādiyya](https://ar.wikisource.org/wiki/الصحيفة_السجادية) as `sahifa.html`. The [version used](https://ar.wikisource.org/w/index.php?oldid=591900) was contributed by Wikisource editors. Site markup can change. The extractor expects 54 sections, each with a paragraph after its heading. Check the normalized text hash `8055e58e4a449102d78aaf3f698327c06fead6b6456e49bd83bd3a1fcdcd43ae` before comparing the results. The three texts are illustrative Arabic comparisons.
- Save the [Reference Library XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml) as `official.xhtml`. The archived [counts](healing.json) contain both the file hash and the hash of the normalized prayer paragraphs. The section includes anchor 281762148. If a later file differs, check the normalized text and paragraph boundaries before interpreting changes.

## Replay

```sh
set -e
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
collection=../PI_browser/data/collection
controls=./controls
dir=research/nineteen
python3 -B "$dir/comparisons.py" "$controls"
python3 -B research/prayer-witness/check.py "$collection"
python3 -B research/prayer-witness/constraint.py "$collection" "$controls"
for script in prayers challenge diagnostics colors affirmation attributes mirror alignment
do
  python3 -B "$dir/$script.py" "$collection"
done
for script in lag square double anchor
do
  python3 -B "$dir/$script.py" "$collection" "$controls"
done
python3 -B "$dir/healing.py" "$collection" ./official.xhtml
python3 -B "$dir/figures.py"
```

For the exact three-distance count in BB00116 ¶6, call `lag.measure([normalize(paragraphs(raw)[5])])` on its raw record, converting the paragraphs to a list if needed. The three rows give distances 18, 19 and 20. Column one gives the identical-word count and column two the number of starts. Coordinates in the saved results are one-based. A paragraph value of zero in the width search means the whole record with paragraph breaks ignored.

## Which choices preceded which tests?

- [Prayer and distance plan](protocol.md) → [labels](prayers.json) and [distances](lag.json) → [follow-up plan](challenge.md) → [additional checks](challenge.json) and [diagnostics](diagnostics.json).
- [Width rule](square-plan.md) → [all widths 5 to 40](square.json) → [edition plan after discovery](healing-plan.md) → [counts](healing.json). [Princeton](witness.md), [printed editions](healing-editions.md) and [handwritten copies](healing-witness.md) give manual checks.
- [Two positions](double-plan.md) → [window counts](double.json) → [two opening predictions](colors-plan.md) → [results](colors.json) → [repeated markers](anchor-plan.md) → [letter streams](anchor.json).
- [Five predictions](affirmation-plan.md) → [explicit names](affirmation.json) → [attribute test](attributes-plan.md) → [attempts and misses](attributes.json) → [companion prayer predictions](mirror-plan.md) → [word comparisons](mirror.json) → [retrospective recount](alignment.json).

Source code shares the [project normalizer](../blind/predict.py), the [letter names](../order/lists.py) and the existing abjad values. All scripts here use previously studied texts. The distinction between an advance rule and a previously unseen source matters. The [Git history](https://github.com/empyrien/wordofgod/commits/main/research/nineteen) records the order of the plans.

[Main study](README.md) · [The four lights](lights.md) · [Paired prayers](friday.md)
