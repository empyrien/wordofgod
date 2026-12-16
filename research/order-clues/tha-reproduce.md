# Reproducing the sermon comparison

Start with the [same pinned collection and private inputs](intact-reproduce.md). The following commands assume the named shell variables there. Run them in a copy of the study directory, with the same sibling folders. Keep the source images separate.

~~~sh
python3 tha.py "$collection" "$out/original.tsv" "$out/tha.json"
for program in tha_frames tha_windows added_pairs added_sites added_slots
do
  python3 "$program.py" "$out/original.tsv" "$out/commentary.tsv" "$out/comparison" "$out/$program.json"
done
python3 letter_parts.py "$collection" "$out/original.tsv" "$out/commentary.tsv" "$out/comparison" "$out/letter-parts.json"
python3 diagonal_reading.py "$out/original.tsv" "$out/commentary.tsv" "$out/comparison" "$out/diagonal" "$out/diagonal-reading.json"
python3 diagonal_reading.py --check "$out/diagonal" "$out/diagonal-reading.json" diagonal-judgments.json
~~~

Compare each result with its corresponding repository JSON, replacing underscores in filenames with hyphens. The final command checks the anonymous packet contents and grades against the saved decisions. It does not repeat the subjective judgments. [Manuscript manifest](letter-sources.json) · [Interpretation](tha.md)
