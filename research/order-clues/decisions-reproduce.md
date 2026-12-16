# Verifying deletion decisions

Use the [shared setup](intact-reproduce.md). Work in a temporary checkout to preserve the checked-in outputs. The later programs consult the earlier files in the script directory.

~~~sh
python3 leave_alone.py "$out/original.tsv" "$out/commentary.tsv" "$out/comparison" leave-details.json.gz leave-alone.json
python3 whole_order.py "$out/original.tsv" "$out/commentary.tsv" "$out/comparison" whole-details.json.gz whole-order.json
python3 keep_seven.py "$out/original.tsv" "$out/commentary.tsv" "$out/comparison" keep-details.json.gz keep-seven.json
python3 keep_packets.py "$out/original.tsv" "$out/keep" keep-packets.json
python3 keep_packets.py --check "$out/keep" keep-packets.json keep-votes.json
~~~

Keep the selections private. Compare the resulting ordinary JSON or decompressed JSON with the checked-in versions. Decisions are fixed observations. The final command verifies their provenance against the rebuilt packet and recomputes the summary.
