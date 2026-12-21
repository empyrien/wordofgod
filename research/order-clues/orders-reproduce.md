# Replaying the title and word-order comparisons

Start with the [input instructions](intact-reproduce.md). Use the [pinned PI Browser collection](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection), the two TSVs and the ten earlier comparison books from those instructions. The required additional texts are the two checked XHTML files brl.xhtml and bab-sel.xhtml. Python 3.9.6, NumPy 1.26.4 and SciPy 1.13.1 were used. Run with assertions enabled, with no custom PYTHONPATH, in this directory.

~~~sh
python3 reading_inputs.py "$out"
python3 orders_verify.py "$out/original.tsv" "$out/commentary.tsv" "$out/comparison" "$out/texts"
~~~

For the image test, add the following two arguments to the last command. Save the original [H-Bahai JPEG](https://www.h-net.org/~bahai/areprint/bab/M-R/qismati/as12.jpg) under the indicated name without converting it. The image interpreter needs Pillow as well as the imported dependencies. The script verifies the image hash and dimensions.

~~~sh
--plate "$out/as12.jpg" --image-python /absolute/path/to/python
~~~

[The verifier](orders_verify.py) works in a disposable copy. It removes each target before rebuilding it. It compares ordinary and compressed JSON, checks packet IDs and hashes, and recomputes decisions from the saved judgments. It uses a single OpenBLAS thread. A second run with the machine’s default thread count differed on two individual control edge weights by at most 8.7 × 10⁻¹⁹. Every total, ordering, score comparison and selected reading remained identical. The checked-in final ledger uses one thread. Performance variations on other CPUs may affect the least significant bits. For an audit, compare every changed field before attributing a mismatch to rounding.

The [predecessor packet](keep-packets.json) is rebuilt from the score files. [Separate commands](decisions-reproduce.md) regenerate those older scores. Image transcriptions, glosses, historical relationships and the independence of manuscripts cannot be verified by replaying code. Original images remain with their custodians. See the manifests for [the Book of Names](araf-sources.json), [the quotation](araf-quote-sources.json), [source alerts](unbroken-sources.json), [the praise counts](praise-sources.json) and [the alternating columns](two-streams-sources.json).

## Inspect the eight-word outputs

To obtain the unmasked strings and controls privately, run the packet builder after setting up the inputs.

~~~sh
python3 two_stream_read.py "$out/original.tsv" "$out/commentary.tsv" "$out/comparison" "$out/sheets" "$out/packet.json"
python3 two_stream_read.py --check "$out/sheets" "$out/packet.json" two-streams-votes.json
~~~

The UID in the packet identifies the rows of the sheets and the judgment records. The metadata give the paragraph, role and ordered source positions. The compressed [ledger](two-streams-ledger.json.gz) includes every candidate and its continuation, even when the stream was never routed for review. Indices are one-based after the project’s normalization and conjunction joining. The sheets mix genuine, assembled and permuted text. Never present them as an edition of the Writings.
